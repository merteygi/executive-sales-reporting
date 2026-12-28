"""Read the example inputs, validate the records and export the decisions."""

import csv
from pathlib import Path
import tomllib
from .analysis import analyse
from .summary import aligned_weeks
from .preview import render
from .validation import validate

ROOT = Path(__file__).resolve().parents[1]


def load():
    with (ROOT / "data/input.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    config = tomllib.loads((ROOT / "config.example.toml").read_text("utf8"))
    validate(rows, config)
    return rows, config


def main():
    products, c = load()
    results = analyse(products, c)
    with (ROOT / "data/daily.csv").open(encoding="utf8") as f:
        weeks = aligned_weeks(list(csv.DictReader(f)), products)
    (ROOT / "examples/executive-summary.svg").write_text(
        render(weeks, products, results), encoding="utf8"
    )
    if not results:
        raise ValueError("No decisions generated")
    with (ROOT / "examples/results.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print(f"{len(results)} records written")


if __name__ == "__main__":
    main()
