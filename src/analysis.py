from collections import defaultdict


def growth(current, prior):
    return (current - prior) / prior if prior else None


def candidates(rows, c):
    groups = defaultdict(list)
    for r in rows:
        for dimension in ("category", "collection", "item"):
            groups[dimension, r[dimension]].append(r)
    overall = growth(
        sum(int(r["current"]) for r in rows), sum(int(r["prior"]) for r in rows)
    )
    for (level, name), members in groups.items():
        older, prior, current, before, after = [
            sum(int(r[k]) for r in members)
            for k in ("older", "prior", "current", "prior_margin", "current_margin")
        ]
        delta = current - prior
        pct = growth(current, prior)
        standout = current > max(older, prior) or current < min(older, prior)
        distance = abs(pct - overall) if pct is not None and overall is not None else 0
        material = abs(delta) >= c["minimum_change"] and (
            pct is None
            or abs(pct) >= c["minimum_growth"]
            or distance >= c["minimum_growth"]
        )
        direction = 1 if delta >= 0 else -1
        driver = max(
            members, key=lambda r: direction * (int(r["current"]) - int(r["prior"]))
        )
        shift = (
            int(driver["current_launch_day"]) - int(driver["prior_launch_day"])
            if driver["current_launch_day"]
            else None
        )
        score = (
            min(abs(delta) / c["minimum_change"], 8)
            + min(abs(pct or 0), 2)
            + min(distance, 1)
            + int(standout)
        )
        yield dict(
            level=level,
            entity=name,
            change=delta,
            growth_pct=round(100 * pct, 1) if pct is not None else "no baseline",
            margin_change=after - before,
            driver=driver["item"],
            timing=(
                "Check launch timing"
                if shift is not None and abs(shift) >= c["launch_shift_days"]
                else ""
            ),
            score=round(score, 3),
            decision="candidate" if material else "below threshold",
        )


def analyse(rows, c):
    ranked = sorted(candidates(rows, c), key=lambda x: -x["score"])
    seen = set()
    for x in ranked:
        if x["decision"] != "candidate":
            continue
        if x["driver"] in seen:
            x["decision"] = "repeated driver"
        elif len(seen) >= c["max_stories"]:
            x["decision"] = "outside shortlist"
        else:
            seen.add(x["driver"])
            x["decision"] = "highlight"
    return ranked
