import json
import unittest

from api import handle
from vision import AREAS, MOTIFS, plan

URL = "/v1/vision/plan"
EXAMPLE = {
    "area": "create",
    "state": "plan",
    "saju": {"upper": "상관", "lower": "정인", "period": "편인"},
    "tarot": "wait",
    "mbti": {"type": "INXP", "frame": "now"},
}


class Vision(unittest.TestCase):
    def test_plan_is_optional_and_specific(self):
        for area in AREAS:
            basic = plan({"area": area, "state": "plan"})
            self.assertEqual(basic["lenses"], [])
            self.assertEqual(basic["action"], AREAS[area][0])
            for motif in MOTIFS:
                result = plan(dict(EXAMPLE, area=area, tarot=motif))
                self.assertEqual(len(result["lenses"]), 3)
                self.assertEqual(result["review"], AREAS[area][3])
        self.assertIn("혼자", plan(EXAMPLE)["lenses"][1]["text"])
        self.assertIn("다른 예", plan(EXAMPLE)["lenses"][0]["text"])
        self.assertIn("어릴 때", plan(dict(EXAMPLE, mbti={"type": "INXP", "frame": "past"}))["lenses"][1]["text"])

    def test_explicit_status_wins(self):
        for state in ("pause", "done"):
            self.assertEqual(
                plan(dict(EXAMPLE, state=state))["action"],
                plan(dict(EXAMPLE, state=state, tarot="begin"))["action"],
            )
        self.assertNotEqual(plan(EXAMPLE)["action"], plan(dict(EXAMPLE, tarot="begin"))["action"])

    def test_combining_selected_signals(self):
        mixed = dict(EXAMPLE, tarot="connect")
        self.assertIn("혼자 초안", plan(mixed)["combination"])
        self.assertEqual(plan(dict(mixed, mbti={"type": "INXP", "frame": "past"}))["combination"], "")
        self.assertEqual(plan(dict(mixed, state="pause"))["lenses"], [])
        self.assertEqual(plan(dict(mixed, state="done"))["combination"], "")
        self.assertNotIn("물어봐요", plan(dict(mixed, tarot="protect"))["combination"])

    def test_contract(self):
        status, headers, raw = handle("POST", URL, json.dumps(EXAMPLE))
        self.assertEqual(status, 200)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertTrue(json.loads(raw)["review"])
        self.assertEqual(handle("OPTIONS", URL)[0], 204)
        self.assertEqual(handle("GET", URL)[0], 405)
        self.assertEqual(handle("POST", URL, "bad")[0], 400)
        for bad in [None, [], {}, *(
            dict(EXAMPLE, **v) for v in [
                {"title": "private"}, {"area": []}, {"state": "invalid"}, {"saju": {}},
                {"saju": {"lower": "비견", "upper": []}}, {"tarot": {}},
                {"mbti": {"type": "ABCD", "frame": "now"}}, {"mbti": None},
            ]
        )]:
            self.assertEqual(handle("POST", URL, json.dumps(bad))[0], 422)
