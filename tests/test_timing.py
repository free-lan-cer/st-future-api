import unittest

from basis import GROUPS
from practice import CASES, CASE_QUESTIONS
from reading import read
from timing import timing

BASE = {"chart": ["壬申", "甲辰", "丁巳", "庚子"], "decade": "庚戌", "year": 2027}


class TimingTests(unittest.TestCase):
    def test_background_does_not_override_selected_month(self):
        rows = [read(BASE | {"month": month}) for month in range(2, 13)]
        for ix in (0, 1, 3):
            self.assertGreaterEqual(len({r["topics"][ix]["action"] for r in rows}), 3)
        self.assertEqual(set(CASES), set(CASE_QUESTIONS))
        for row in rows:
            for topic in row["topics"]:
                self.assertTrue(topic["question"].endswith("?"))
                self.assertEqual(topic["evidence"][0], "월운 " + row["period"]["월운"])
                self.assertFalse(any("대운" in v and "월운" not in v for v in topic["evidence"]))
            self.assertEqual(row["timing"]["scope"], "월운")
            self.assertEqual(rows[0]["timeline"][:-1], row["timeline"][:-1])

    def test_partial_recovery_and_climate(self):
        plan = read(BASE)["timing"]
        self.assertEqual(plan["mode"], "분량 조절")
        self.assertIn("조금", plan["check"])
        other = read(BASE | {"year": 2028})["timing"]
        self.assertEqual(other["mode"], "작게 시작")
        self.assertTrue(other["caution"])
        self.assertTrue(any("육합" in item for item in other["evidence"]))

    def test_mixed_requires_same_position_and_layer(self):
        timeline = read(BASE)["timeline"]
        join = {"kind":"천간합", "positions":["일주","세운"], "scope":"세운", "label":"합"}
        tension = dict(join, kind="충", chars="子午", label="충")
        self.assertFalse(timing(timeline, [join, tension])["caution"])
        self.assertFalse(timing(timeline, [dict(join, kind="육합"), dict(tension, positions=["월주","세운"])])["caution"])
        self.assertTrue(timing(timeline, [dict(join, kind="육합"), tension])["caution"])
        self.assertIn("미뤄",timing(timeline,[dict(tension,chars="辰戌")])["caution"])

    def test_tied_root_and_missing_decade(self):
        row = read({"year": 2027, "chart": BASE["chart"][:3]})
        phases = row["timeline"]
        phases[0]["state"]["groups"] = dict.fromkeys(GROUPS, 20)
        plan = timing(phases, [])
        self.assertIn("한 가지 방향", plan["explanation"])
        self.assertIn("원국 → 세운", plan["evidence"][1])
        self.assertNotIn("대운", " ".join(plan["evidence"]))
