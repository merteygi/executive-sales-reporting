"""Static, GitHub-compatible report for the fictional sports retail example."""

from html import escape
from datetime import timedelta
from .summary import cards, release


def render(weeks, products, results):
    old, prior, now = weeks
    end = now["end"]
    ink = "#112e42"
    muted = "#516679"
    green = "#00745f"
    red = "#ae3f25"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1260" viewBox="0 0 1200 1260" font-family="Arial, sans-serif" role="img" aria-label="Synthetic weekly retail executive summary">'
    ]

    def box(x, y, w, h, fill="#ffffff", radius=12):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>'
        )

    def text(x, y, value, size=18, color=ink, bold=0, right=False):
        anchor = "end" if right else "start"
        out.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{escape(str(value))}</text>'
        )

    box(0, 0, 1200, 1260, "#eef3f6", 0)
    box(0, 0, 1200, 132, ink, 0)
    text(32, 35, "COMMERCIAL ANALYTICS     /     WEEKLY SALES", 16, "#92ead3", 1)
    text(32, 91, "Executive summary", 44, "white", 1)
    text(1168, 48, (end + timedelta(days=1)).strftime("%d %b %Y"), 24, "white", 1, True)
    text(1168, 87, "FICTIONAL DATA     •     EUR", 16, "#92ead3", 1, True)
    text(32, 172, "Last 7 days", 24, ink, 1)
    text(
        1168,
        172,
        f"{end-timedelta(days=6):%d %b} – {end:%d %b %Y}    /    YoY vs aligned weekdays",
        18,
        muted,
        0,
        True,
    )
    for i, (label, v, change, last, older, signal) in enumerate(cards(weeks)):
        x = 32 + 287 * (i % 4)
        y = 194 + 130 * (i // 4)
        box(x, y, 275, 118)
        text(x + 15, y + 27, label, 17, muted, 1)
        text(x + 15, y + 67, v, 29, ink, 1)
        text(x + 260, y + 65, change, 18, green if signal >= 0 else red, 1, True)
        text(
            x + 15,
            y + 99,
            f"{prior['end'].year}  {last}    ·    {old['end'].year}  {older}",
            15,
            muted,
        )
    box(32, 591, 1136, 91, "#d7eee8")
    text(
        52,
        626,
        f"Margin rate {now['rate']-prior['rate']:+.1f} pp    /    Profit after advertising €{now['profit']-prior['profit']:+,}.",
        23,
        green,
        1,
    )
    text(
        52,
        658,
        f"Orders {now['orders']-prior['orders']:+,} YoY    •    AOV €{now['aov']-prior['aov']:+.2f}    •    Daily turnover €{now['average']:,.0f} vs €{prior['average']:,.0f} last year.",
        18,
    )
    box(32, 699, 1136, 306)
    selected = {r["driver"]: r for r in results if r["decision"] == "highlight"}
    text(54, 732, "LAUNCH REVIEW     /     NETHERLANDS", 16, green, 1)
    text(54, 772, "Dutch Home Shirt", 30, ink, 1)
    series = release(products, weeks)
    (n1, t1, f1), (n2, t2, f2) = series
    matched = f"({100*(f2/f1-1):+.1f}%)" if f1 else ""
    pct = f"{100*(t2/t1-1):+.1f}%" if t1 else "No baseline"
    text(1142, 771, f"{pct} YoY", 26, red if t2 < t1 else green, 1, True)
    text(
        54,
        804,
        "The two reporting weeks captured different portions of the launch. Compare equal selling windows before judging demand.",
        18,
        muted,
    )
    for x, label in [
        (54, "Period"),
        (204, "Weekly turnover"),
        (660, "Days on sale"),
        (840, "Per selling day"),
        (1020, f"First {min(n1,n2)} days"),
    ]:
        text(x, 845, label, 16, muted, 1)
    for i, (n, total, first) in enumerate(reversed(series)):
        y = 885 + i * 43
        text(54, y, end.year - i, 20, ink, 1)
        box(204, y - 16, 284, 15, "#edf2f6", 4)
        box(
            204,
            y - 16,
            284 * total / max(1, t1, t2),
            15,
            green if i == 0 else "#6283ae",
            4,
        )
        for x, v in [
            (508, f"€{total:,}"),
            (660, n),
            (840, f"€{total/n:,.0f}"),
            (1020, f"€{first:,}"),
        ]:
            text(x, y, v, 19, ink, 1)
    text(
        54,
        976,
        f"First {min(n1,n2)} days    /    €{f2:,} vs €{f1:,} last year {matched}. Check weekday mix and availability before judging demand.",
        17,
        green,
        1,
    )
    box(32, 1021, 1136, 175)
    for j, (label, line) in enumerate(
        [
            (
                "Yesterday · Boots",
                f"€{now['yesterday']:,} vs €{prior['yesterday']:,} last year. Seven-day daily average €{now['boots_avg']:,.0f} vs €{prior['boots_avg']:,.0f}.",
            ),
            (
                "Product type",
                (
                    f"Football boots   €{now['boots']-prior['boots']:+,} YoY    /    Sprint Pro   €{selected['Sprint Pro']['change']:+,}."
                    if "Sprint Pro" in selected
                    else "Sprint Pro was outside the weekly shortlist."
                ),
            ),
            (
                "Product group",
                (
                    f"Teamwear    €{selected['Club Jacket']['change']:+,} YoY    /    Largest contributor · Club Jacket."
                    if "Club Jacket" in selected
                    else "Club Jacket was outside the weekly shortlist."
                ),
            ),
        ]
    ):
        y = 1061 + j * 50
        text(54, y, label, 18, green, 1)
        text(284, y, line, 18)
    text(
        32,
        1235,
        "¹ Net profit here means net margin less advertising cost. Rate movements use percentage points (pp).",
        17,
        muted,
    )
    return "\n".join(out + ["</svg>"]) + "\n"
