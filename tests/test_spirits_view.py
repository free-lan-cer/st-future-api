import unittest

from reading import read


class SpiritsViewTests(unittest.TestCase):
    def query(self, **changes):
        return read({"chart": ["乙亥", "丁卯", "丙午"], "year": 2026, **changes})["spirits"]

    def test_unknown_hour_and_period_matches(self):
        birth = self.query()
        current = self.query(decade="甲子", month=12)
        self.assertEqual(len(current["rows"]), 7)
        for row, original in zip(current["rows"], birth["rows"]):
            self.assertEqual(row["basis"], original["basis"])
            self.assertNotIn("시주", [m["position"] for m in row["matches"]])
            self.assertEqual([m for m in row["matches"] if m["scope"]=="원국"],
                             [m for m in original["matches"] if m["scope"]=="원국"])
        noble = next(r for r in current["rows"] if r["name"]=="천을귀인")
        self.assertIn({"position":"연주","pillar":"乙亥","scope":"원국"},noble["matches"])
        virtue = next(r for r in current["rows"] if r["name"]=="월덕")
        self.assertIn({"position":"대운","pillar":"甲子","scope":"대운"},virtue["matches"])

    def test_hour_and_variant_basis_are_explicit(self):
        r=self.query(chart=["甲子","丙寅","辛丑","戊戌"])
        literary=next(row for row in r["rows"] if row["name"]=="문창")
        self.assertEqual(literary["basis"],"일간 辛")
        self.assertIn({"position":"시주","pillar":"戊戌","scope":"원국"},literary["matches"])
        self.assertIn("辛의 문창은 戌",r["rules"])
