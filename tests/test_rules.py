import csv
import unittest
from src.run import ROOT, load, analyse, validate


class Rules(unittest.TestCase):
    def setUp(self):
        self.rows, self.c = load()
        self.out = analyse(self.rows, self.c)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate(self.rows + self.rows[:1], self.c)

    def test_reference_output(self):
        with (ROOT / "examples/results.csv").open(encoding="utf8", newline="") as f:
            self.assertEqual(
                list(csv.DictReader(f)),
                [{k: str(v) for k, v in x.items()} for x in self.out],
            )

    def test_unique(self):
        picks = [x["driver"] for x in self.out if x["decision"] == "highlight"]
        self.assertEqual(len(set(picks)), 3)

    def test_small_base(self):
        self.assertEqual(
            next(x for x in self.out if x["entity"] == "Laces")["decision"],
            "below threshold",
        )

    def test_no_prior(self):
        self.assertEqual(
            next(x for x in self.out if x["entity"] == "Carry Bag")["growth_pct"],
            "no baseline",
        )

    def test_event(self):
        self.assertTrue(
            next(x for x in self.out if x["driver"] == "Dutch Home Shirt")["timing"]
        )

    def test_cap(self):
        self.assertEqual(
            sum(
                x["decision"] == "highlight"
                for x in analyse(self.rows, dict(self.c, max_stories=1))
            ),
            1,
        )
