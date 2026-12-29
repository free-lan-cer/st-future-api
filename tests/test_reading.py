import json
import unittest

from api import handle
from basis import HIDDEN, god, pair
from reading import read

# Synthetic data for structural tests, no dates of birth.
BASE = {"chart": ["甲子", "丁卯", "己卯", "辛未"], "year": 2027, "decade": "己巳"}


class ReadingTests(unittest.TestCase):
    def test_api(self):
        status, headers, body = handle("POST", "https://example.org/v1/reading", json.dumps(BASE))
        self.assertEqual(status, 200)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["Access-Control-Allow-Origin"], "*")
        self.assertEqual(len(json.loads(body)["topics"]), 5)
        self.assertEqual(handle("OPTIONS", "/v1/reading")[0], 204)
        self.assertEqual(handle("GET", "/health")[0], 200)
        self.assertEqual(handle("GET", "/v1/reading")[0], 405)
        self.assertEqual(handle("POST", "/v1/reading", "{")[0], 400)
        self.assertEqual(handle("GET", "/else")[0], 404)
        for invalid in [
            None,
            [],
            {},
            {"month": 0},
            {"month": 13},
            {"year": True},
            {"birth": "not used"},
            {"chart": ["甲丑"] * 4},
            {"chart": ["甲子"] * 2},
            {"decade": ""},
            {"decade": ["乙亥"]},
        ]:
            item = BASE | invalid if isinstance(invalid, dict) and invalid else invalid
            self.assertEqual(handle("POST", "/v1/reading", json.dumps(item))[0], 422, invalid)

    def test_terms(self):
        jan = read(BASE | {"month": 1})["period"]
        feb = read(BASE | {"month": 2})["period"]
        self.assertEqual((jan["solarYear"], jan["세운"], jan["월운"]), (2026, "丙午", "辛丑"))
        self.assertEqual((feb["solarYear"], feb["세운"], feb["월운"]), (2027, "丁未", "壬寅"))

    def test_unchanged_natal(self):
        before, after = read(BASE), read(BASE | {"month": 8})
        self.assertEqual(before["timeline"], after["timeline"][:-1])
        self.assertEqual(before["references"], after["references"])
        self.assertEqual(before["profile"], after["profile"])
        self.assertNotEqual(before["topics"], after["topics"])
        self.assertEqual(before["timeline"][0]["state"]["support"], 23)
        self.assertEqual(after["references"]["pattern"]["main"], "편관격")
        self.assertEqual(after["references"]["pattern"]["name"], "정관격")

    def test_no_hour_no_decade(self):
        r = read({"year": 2030, "chart": BASE["chart"][:3]})
        self.assertEqual(len(r["notes"]), 2)
        self.assertIsNone(r["references"]["gains"])
        self.assertIsNone(r["references"]["pattern"])
        self.assertNotIn("시주", [p["label"] for p in r["pillars"]])
        self.assertEqual([v["label"] for v in r["timeline"]], ["원국", "세운"])

    def test_gods_and_stores(self):
        self.assertEqual(
            [god("乙", c) for c in "丙丁戊己庚辛壬癸"],
            ["상관", "식신", "정재", "편재", "정관", "편관", "정인", "편인"],
        )
        r = read({"year": 2028, "chart": ["甲辰", "甲戌", "己丑", "辛未"]})
        self.assertEqual(
            {x["branch"]: x["store"] for x in r["stores"]},
            {"辰": "수고", "戌": "화고", "丑": "금고", "未": "목고"},
        )
        self.assertEqual(HIDDEN["辰"], "戊乙癸")
        self.assertTrue(any(x["kind"] == "형" and len(x["positions"]) == 3 for x in r["relations"]))
        self.assertTrue(any("묘고" in x["reading"] for x in r["relations"]))

    def test_competing_and_partial(self):
        r = read({"chart": ["壬申", "甲辰", "丁巳", "庚子"], "year": 2027})
        self.assertTrue(
            any("쟁합" in x["reading"] and "합화는 미정" in x["reading"] for x in r["relations"])
        )
        self.assertTrue(any(x["kind"] == "삼합" and x["target"] == "수" for x in r["relations"]))
        short = read({"chart": ["壬申", "甲辰", "丁巳"], "year": 2027})
        self.assertFalse(any(x["kind"] == "삼합" for x in short["relations"]))
        self.assertTrue({"파", "육합"}.issubset({x["kind"] for x in r["relations"]}))

    def test_talent_candidates(self):
        from talents import talents

        rows = talents({"연주": "丙寅", "월주": "壬辰", "일주": "乙未", "시주": "丁丑"})
        names = {r["name"]: r for r in rows}
        self.assertIn("상관패인", names)
        self.assertTrue(names["상관패인"]["visible"])
        self.assertIn("식신생재", names)
        self.assertFalse(names["식신생재"]["visible"])
        self.assertTrue(all(r["condition"] and r["evidence"] for r in rows))
        self.assertEqual(talents({"연주": "乙卯", "월주": "乙卯", "일주": "乙卯"}), [])

    def test_topic_plans(self):
        from practice import CASES

        self.assertEqual(len(set(v[3] for v in CASES.values())), len(CASES))
        for month in range(1, 13):
            report = read(BASE | {"month": month})
            self.assertTrue(report["profile"]["strengths"])
            for topic in report["topics"]:
                plan = topic["plan"]
                self.assertEqual(len(plan["steps"]), 2)
                self.assertTrue(all(plan.values()))
                self.assertTrue(
                    any(
                        k.startswith(topic["key"] + ".") and v[3] == plan["example"]
                        for k, v in CASES.items()
                    )
                )

    def test_cross_product(self):
        seen = set()
        for i in range(60):
            for j in range(12):
                r = read(
                    {
                        "chart": [pair(i + 2), pair(j), pair(i), pair(j + 3)],
                        "year": 2000 + i,
                        "month": j + 1,
                        "decade": pair(i + j + 1),
                    }
                )
                for line in r["timeline"]:
                    s = line["state"]
                    self.assertLess(abs(sum(s["groups"].values()) - 100), 0.3)
                    self.assertTrue(0 <= s["support"] <= 100)
                for t in r["topics"]:
                    self.assertTrue(all(t.values()))
                    self.assertTrue(t["reason"])
                seen.add(r["topics"][0]["title"])
        self.assertGreaterEqual(len(seen), 4)
