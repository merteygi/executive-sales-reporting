def validate(rows, c):
    if not rows or len({r["item"] for r in rows}) != len(rows):
        raise ValueError("Duplicate or missing product rows")
    if c["minimum_change"] <= 0 or c["minimum_growth"] <= 0 or c["max_stories"] < 1:
        raise ValueError("Invalid reporting policy")
    for r in rows:
        if any(int(r[k]) < 0 for k in ("older", "prior", "current")):
            raise ValueError("Negative revenue")
        if bool(r["prior_launch_day"]) != bool(r["current_launch_day"]):
            raise ValueError("Incomplete launch comparison")
