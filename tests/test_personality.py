import itertools
import json
import unittest
from collections import Counter

from api import handle
from personality import assess
from personality_items import AXES, ITEMS, REVISION


def responses(code="ESTJ"):
    return {k: sign * (3 if axis[0] in code else -3) for k, axis, facet, sign, text in ITEMS}


def result(answers):
    return assess({"revision": REVISION, "answers": answers})


class PersonalityTests(unittest.TestCase):
    def test_balanced_public_items(self):
        status, _, body = handle("GET", "/v1/mbti/questions?revision=" + REVISION)
        data = json.loads(body)
        self.assertEqual(200, status)
        self.assertEqual(REVISION, data["revision"])
        self.assertEqual(len({i["text"] for i in data["items"]}), 96)
        self.assertEqual(len({i["id"] for i in data["items"]}), 96)
        self.assertTrue(all(set(r) == {"id", "text"} for r in data["items"]))
        counts = Counter((axis, facet, sign) for _, axis, facet, sign, _ in ITEMS)
        self.assertEqual(len(counts), 32)
        self.assertEqual(set(counts.values()), {3})

    def test_all_types(self):
        for letters in itertools.product(*AXES):
            code = "".join(letters)
            report = result(responses(code))
            self.assertEqual(report["type"], code)
            self.assertTrue(all(report["portrait"].values()))
            self.assertEqual(report["portrait"]["type"], code)
            self.assertTrue(all(a["score"] in (0, 100) for a in report["axes"]))

    def test_ties_and_facets(self):
        self.assertEqual(result(dict.fromkeys(responses(), 3))["type"], "XXXX")
        answers = dict.fromkeys(responses(), 0)
        self.assertIsNone(result(answers)["portrait"])
        answers = responses()
        for k, axis, facet, sign, _ in ITEMS:
            if axis == "EI" and facet < 2:
                answers[k] *= -1
        r = result(answers)
        self.assertEqual(r["type"], "XSTJ")
        self.assertEqual(len(r["alternatives"]), 2)
        self.assertIn("상황", r["axes"][0]["note"])
        answers["q01"] += 1
        r = result(answers)
        self.assertEqual(r["type"], "ESTJ")
        self.assertEqual(r["alternatives"][0]["type"], "ISTJ")
        self.assertAlmostEqual(r["axes"][0]["score"], 50.7)

    def test_api_validation(self):
        url = "/v1/mbti/score"
        data = {"revision":REVISION, "answers":responses()}
        self.assertEqual(200, handle("POST", url, json.dumps(data))[0])
        for bad in [None, {}, data | {"revision":"old"}, data | {"name":"a"},
                    *[data | {"answers":a} for a in [[], {}, responses() | {"extra":0},
                    *[responses() | {"q01":x} for x in [True, -4, 1.5, 4, "3", None]]]]]:
            self.assertEqual(422, handle("POST",url,json.dumps(bad))[0])
        self.assertEqual(405, handle("GET", url)[0])
        self.assertEqual(204, handle("OPTIONS", url)[0])


class SymbolTests(unittest.TestCase):
    def model(self, **kwargs):
        status, _, body = handle("POST", "/v1/reading", json.dumps({
            "chart": ["乙亥", "丁卯", "丙午", "甲午"], "year": 2026, **kwargs
        }))
        self.assertEqual(status, 200)
        return json.loads(body)["personality"]

    def test_weighted_stages(self):
        m = self.model(decade="甲子")
        stages = m["stages"]
        self.assertEqual([s["key"] for s in stages], ["base", "decade", "year"])
        self.assertEqual([s["weights"]["원국"] for s in stages], [100, 75, 65])
        for s in stages:
            w = s["weights"]
            self.assertEqual(sum(w.values()), 100)
            for i, score in enumerate(s["scores"]):
                expected = sum(c["scores"][i]*w.get(c["label"], 0) for c in m["sources"])/100
                self.assertAlmostEqual(score, expected, delta=0.11)
        self.assertEqual(stages[:2], self.model(decade="甲子", year=2027)["stages"][:2])
        self.assertNotEqual(stages[-1], self.model(decade="甲子", year=2027)["stages"][-1])

    def test_unknown_hour_no_decade_and_solar_year(self):
        m = self.model(chart=["壬子", "壬寅", "戊午"])
        self.assertEqual(m["stages"][-1]["weights"], {"원국": 90, "세운": 10})
        self.assertEqual(len(m["stages"]), 2)
        self.assertEqual(self.model(), self.model(year=2027, month=1))
        self.assertEqual(self.model(), self.model(month=6))
        self.assertNotEqual(self.model(), self.model(year=2027, month=2))

    def test_hidden_weights_and_relation_scope(self):
        model = self.model(decade="甲子",month=8)
        from basis import HIDDEN, god
        from star_estimate import SYMBOLS
        for s in model["sources"]:
            self.assertEqual(s["total"], sum(row["stemWeight"]+row["branchWeight"] for row in s["rows"]))
            for row in s["rows"]:
                self.assertEqual(sum(i["percent"] for i in row["hidden"]), 100)
                self.assertAlmostEqual(sum(i["weight"] for i in row["hidden"]),row["branchWeight"])
                self.assertEqual("".join(i["stem"] for i in row["hidden"]),HIDDEN[row["pillar"][1]])
                for i in row["hidden"]:
                    self.assertEqual(i["god"],god("丙",i["stem"]))
                    self.assertIn(i["god"],SYMBOLS)
        base,decade,year=model["stages"]
        self.assertNotEqual(base["mainOnly"],base["scores"])
        self.assertEqual(base,self.model()["stages"][0])
        self.assertEqual(decade,self.model(decade="甲子",year=2032)["stages"][1])
        for step in (base,decade,year):
            self.assertTrue(all(r["scope"] in step["weights"] and "월운" not in r["label"] for r in step["relations"]))
        self.assertTrue(year["relations"])

    def test_axis_context_is_general_and_auditable(self):
        from star_estimate import estimate
        from basis import parse
        charts = [
            ["乙亥","丁卯","丙午","甲午"],
            ["甲子","丙寅","戊辰","庚申"],
            ["壬子","壬子","丙午"],
            ["戊辰","戊辰","甲子"],
        ]
        for chart in charts:
            natal, periods, _ = parse({"chart":chart,"year":2026,"decade":"甲子"})
            m = estimate(natal, periods)
            self.assertEqual(m["method"],"axis-context-v2")
            for src in m["sources"]:
                for i, axis in enumerate(src["axisEvidence"]):
                    self.assertAlmostEqual(sum(g["percent"] for g in axis["gods"]),100,delta=.3)
                    reconstructed=sum(g["percent"]*g["coordinate"] for g in axis["gods"])/100
                    self.assertAlmostEqual(reconstructed,src["scores"][i],delta=.3)
                for row in src["rows"]:
                    self.assertAlmostEqual(sum(h["percent"] for h in row["hidden"]),100,delta=.2)
            for s in m["stages"]:
                self.assertTrue(all(0<=v<=100 for v in s["scores"]))
        # Equal totals across axes are no longer assumed.
        source=m["sources"][0]
        self.assertNotEqual(source["axisEvidence"][0]["gods"],source["axisEvidence"][1]["gods"])
