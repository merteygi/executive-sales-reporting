import csv
import unittest
from src.run import ROOT, load, analyse
from src.summary import aligned_weeks, rolling, release, cards
from src.preview import render


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.products, self.cfg = load()
        with (ROOT / "data/daily.csv").open() as f:
            self.daily = list(csv.DictReader(f))
        self.weeks = aligned_weeks(self.daily, self.products)

    def test_cards(self):
        self.assertEqual(len(list(cards(self.weeks))), 12)
        week = self.weeks[-1]
        self.assertEqual(week["profit"], 88000)
        self.assertEqual(week["average"], 56000)
        self.assertEqual(week["aov"], 61.25)
        self.assertAlmostEqual(week["cvr"], 3.15)

    def test_windows(self):
        self.assertEqual(rolling([1, 2, 3, 4, 5, 6, 7, 8]), [4, 5])
        self.assertEqual(rolling([1] * 6), [])

    def test_release(self):
        self.assertEqual(
            release(self.products, self.weeks), [(7, 56000, 15000), (2, 18000, 18000)]
        )

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            aligned_weeks(self.daily[1:], self.products)

    def test_displaced_date(self):
        self.daily[-1]["date"] = "2026-12-28"
        with self.assertRaises(ValueError):
            aligned_weeks(self.daily, self.products)

    def test_reconciliation(self):
        self.daily[-1]["turnover"] = "0"
        with self.assertRaises(ValueError):
            aligned_weeks(self.daily, self.products)

    def test_preview(self):
        self.assertEqual(
            render(self.weeks, self.products, analyse(self.products, self.cfg)),
            (ROOT / "examples/executive-summary.svg").read_text("utf8"),
        )
