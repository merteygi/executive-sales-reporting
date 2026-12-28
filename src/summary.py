"""Reconcile weekday-aligned financial and traffic data with the product file."""

from datetime import date, timedelta
from statistics import mean


def rolling(values):
    return [mean(values[i - 6 : i + 1]) for i in range(6, len(values))]


def aligned_weeks(daily, products):
    rows = sorted(daily, key=lambda r: r["date"])
    if len(rows) != 21:
        raise ValueError("Three complete weeks required")
    start = date.fromisoformat(rows[0]["date"])
    weeks = []
    for i, period in enumerate(("older", "prior", "current")):
        block = rows[7 * i : 7 * i + 7]
        dates = [date.fromisoformat(r["date"]) for r in block]
        if dates != [start + timedelta(days=i * 364 + k) for k in range(7)]:
            raise ValueError("Dates must be consecutive and aligned")
        totals = {k: sum(int(r[k]) for r in block) for k in block[0] if k != "date"}
        for key, select in [
            ("turnover", lambda r: True),
            ("boots", lambda r: r["category"] == "Football boots"),
            ("shirt", lambda r: r["item"] == "Dutch Home Shirt"),
        ]:
            if totals[key] != sum(int(p[period]) for p in products if select(p)):
                raise ValueError("Revenue mismatch")
        if i and totals["margin"] != sum(int(p[period + "_margin"]) for p in products):
            raise ValueError("Margin mismatch")
        if min(totals[k] for k in ["orders", "turnover", "sessions"]) <= 0:
            raise ValueError("Missing KPI denominator")
        totals.update(
            profit=totals["margin"] - totals["ads"],
            rate=100 * totals["margin"] / totals["turnover"],
            aov=totals["turnover"] / totals["orders"],
            cvr=100 * totals["transactions"] / totals["sessions"],
            average=rolling([int(r["turnover"]) for r in block])[-1],
            boots_avg=rolling([int(r["boots"]) for r in block])[-1],
            yesterday=int(block[-1]["boots"]),
            end=dates[-1],
            shirt_days=[int(r["shirt"]) for r in block],
        )
        weeks.append(totals)
    return weeks


def release(products, weeks):
    shirt = next(r for r in products if r["item"] == "Dutch Home Shirt")
    series = []
    for period, w in zip(("prior", "current"), weeks[1:]):
        offset = max(0, int(shirt[period + "_launch_day"]))
        if offset >= 7 or any(w["shirt_days"][:offset]):
            raise ValueError("Check launch offset")
        series.append(w["shirt_days"][offset:])
    length = min(map(len, series))
    return [(len(s), sum(s), sum(s[:length])) for s in series]


def cards(weeks):
    for key, label, kind in [
        ("turnover", "Net turnover", "money"),
        ("margin", "Net margin", "money"),
        ("ads", "Advertising cost", "money"),
        ("profit", "Net profit¹", "money"),
        ("orders", "Orders", "count"),
        ("rate", "Margin rate", "rate"),
        ("aov", "AOV excl. VAT", "average"),
        ("returns", "Return orders", "count"),
        ("sessions", "GA sessions", "count"),
        ("transactions", "GA transactions", "count"),
        ("cvr", "GA conversion", "rate"),
        ("average", "Daily turnover · 7D", "money"),
    ]:
        older, prior, now = [w[key] for w in weeks]

        def fmt(x):
            if kind == "rate":
                return f"{x:.2f}%"
            if kind == "average":
                return f"€{x:.2f}"
            return ("€" if kind == "money" else "") + f"{x:,.0f}"

        change = now - prior
        delta = (
            f"{change:+.2f} pp"
            if kind == "rate"
            else (f"{100*change/prior:+.1f}%" if prior else "n/a")
        )
        yield label, fmt(now), delta, fmt(prior), fmt(older), change * (
            -1 if key in ["ads", "returns"] else 1
        )
