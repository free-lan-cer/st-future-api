import itertools
import json
import unittest
from collections import Counter

from api import handle
from scenarios import AXES, ITEMS, REVISION
from star_estimate import stage


def responses(code):
    return {key: sign * (3 if axis[0] in code else -3)
            for key, axis, _, sign, *_ in ITEMS}


def post(answers, status=200):
    data = json.dumps({"revision": REVISION, "answers": answers})
    actual, _, body = handle("POST", "/v1/mbti/score", data)
    assert status == actual
    return json.loads(body)


class ScenarioTests(unittest.TestCase):
    def test_public_format_and_balance(self):
        status, _, body = handle("GET", "/v1/mbti/questions")
        self.assertEqual(status, 200)
        quiz = json.loads(body)
        self.assertEqual(quiz["revision"], REVISION)
        self.assertEqual([q["id"] for q in quiz["items"]], [f"q{i:02}" for i in range(1,101)])
        self.assertEqual(len(set(q["text"] for q in quiz["items"])), 100)
        for q in quiz["items"]:
            self.assertEqual(set(q), {"id", "text", "a", "b"})
            self.assertNotEqual(q["a"], q["b"])
        counts = Counter((p, f, s) for _, p, f, s, *_ in ITEMS)
        for pair in AXES:
            for facet in range(5):
                self.assertEqual(sorted(counts[pair, facet, s] for s in (1,-1)), [2,3])
        self.assertEqual(handle("GET", "/v1/mbti/questions?revision=unknown")[0], 422)

    def test_all_profiles_and_neutrality(self):
        for letters in itertools.product(*AXES):
            code = "".join(letters)
            r = post(responses(code))
            self.assertEqual(code, r["type"])
            self.assertEqual(code, r["portrait"]["type"])
            self.assertTrue(all(len(a["facets"]) == 5 and a["score"] in (0,100) for a in r["axes"]))
        for value in range(-3,4):
            r = post(dict.fromkeys(responses("INTJ"), value))
            self.assertEqual(r["type"], "XXXX")
            self.assertTrue(r["flags"])
            self.assertTrue(all(a["score"] == 50 for a in r["axes"]))

    def test_situational_mix_and_version_isolation(self):
        answers = responses("INTJ")
        for key, pair, facet, sign, *_ in ITEMS:
            if pair == "SN" and facet == 4:
                answers[key] = sign * 3
        r = post(answers)
        self.assertEqual(r["axes"][1]["score"], 20)
        self.assertIn("전체 그림", r["axes"][1]["note"])
        answers.pop("q100")
        post(answers, 422)
        post(answers | {"q100": True}, 422)

    def test_only_display_ties_are_unresolved(self):
        scores = [50.4,49.5,50,51.9]
        s = stage("base", "원국", [{"label":"원국","scores":scores}], {"원국":100})
        self.assertEqual(s["type"],"ENXJ")
        self.assertEqual(s["scores"],scores)
