import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/v5"))
from recover import recover
from rescore import distribution
from extra_recovery import extract
from retry import decode

sys.path.pop(0)
OUT = ROOT / "results/v5"


class RecoveryTests(unittest.TestCase):
    def test_whole_answer(self):
        self.assertEqual(recover("**42%**", {}), [42])
        self.assertEqual(recover("The share was **42**.", {}), [42])
        t = {"letters": "AB", "options": ["Support", "Oppose"]}
        self.assertEqual(recover("B) Oppose", t), ["B"])
        for s in ["B) Support", "Yes, probably A", "C", "A or B"]:
            self.assertIsNone(recover(s, t))
        for s in ["10–30%", "I cannot answer", "101%", "2025", "50 or 60"]:
            self.assertIsNone(recover(s, {}))

    def test_distribution(self):
        t = {"size": 3}
        self.assertEqual(recover("[0.1,0.7,0.2]", t), [10, 70, 20])
        self.assertEqual(recover("[10%, 70%, 20%]", t), [10, 70, 20])
        for s in ["[1,0,0]", "[50,50]", "[20,20,50]", "[110,-10,0]", "[0.9,0.09,0.02]"]:
            self.assertIsNone(recover(s, t))


class CombinedTests(unittest.TestCase):
    def test_release(self):
        with (OUT / "combined.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 9878)
        self.assertEqual(len({r["question_id"] for r in rows}), 687)
        x = {r["id"]: r for r in rows}
        self.assertEqual(len(x), 9878)
        self.assertEqual(len(json.loads(x["v4.1:433"]["predict_target"])), 9)
        self.assertEqual(len(json.loads(x["v4.1:247"]["predict_target"])), 8)
        self.assertTrue(x["v4.1:247"]["people_task"].startswith("v4.1/approved/"))
        self.assertEqual(len(json.loads(x["v4.1:2303"]["people_midpoints"])), 10)
        self.assertEqual(sum(r["predict_task"].startswith("v5/") for r in rows), 5864)
        with (OUT / "coverage.csv").open() as f:
            coverage = list(csv.DictReader(f))
        self.assertEqual(sum(int(r["scheduled"]) for r in coverage), 1253160)
        for r in coverage:
            self.assertEqual(int(r["recorded"]), int(r["parsed"]) + int(r["unparsed"]))
            self.assertEqual(int(r["scheduled"]), int(r["parsed"]) + int(r["missing"]))


class RetryTests(unittest.TestCase):
    task = {
        "size": 3,
        "text": "A) Yes\nB) No\nC) Unsure",
        "options": ["Yes", "No", "Unsure"],
    }

    def test_label_order(self):
        for text in [
            '{"C":10,"A":65,"B":25}',
            '{"no":"25","YES":"65","unsure":"10"}',
            '["65","25","10"]',
            '{"percentages":["65%","25%","10%"]}',
            "Explanation.\nFinal answer: [65,25,10]",
        ]:
            self.assertEqual(decode(text, self.task), [65, 25, 10])
        for text in [
            '{"A":65,"A":0,"B":25,"C":10}',
            '{"yes":65,"No":25,"Maybe":10}',
            "[65,25]",
            "[50, 50, 0] or [60,30,10]",
            "[0,0,101]",
            "Example:\n[65,25,10]",
            "Answer: [65,25,10]\nFinal answer: [50,40,10]",
        ]:
            self.assertIsNone(decode(text, self.task))

    def test_explicit_answer(self):
        self.assertEqual(decode("Estimate follows.\nFinal answer: 44%", {}), [44])
        self.assertEqual(decode('{"answer":"B"}', {"letters": "ABC"}), ["B"])
        self.assertIsNone(decode("It could be 30 or 40", {}))
        self.assertIsNone(decode("Final answer: 15", dict(ten=True)))
        self.assertEqual(decode("Final answer: 8", dict(ten=True)), [80])
        self.assertIsNone(decode("I cannot guess.\n[20,30,50]", self.task))

    def test_sensitivity_only(self):
        for v in [[33, 33, 33], [33, 34, 34]]:
            self.assertIsNone(decode(json.dumps(v), self.task))
            self.assertEqual(decode(json.dumps(v), self.task, True), v)
            self.assertAlmostEqual(sum(distribution(v)), 100)
        for v in [[0, 99], [-1, 50, 50], [50, 50, 0], [55, 44, 3]]:
            self.assertIsNone(decode(json.dumps(v), self.task, True))


class ExtraRecoveryTests(unittest.TestCase):
    def test_answer_block(self):
        task = RetryTests.task
        text = "```json\n[45, 50, 5]\n```\n**Explanation:** Details."
        self.assertEqual(extract(text, task)[0], [45, 50, 5])
        for bad in [
            text + " [30,40,30]",
            "[45, 50, 4]\nExplanation: rounding",
            "Example: [45,50,5]",
            "We need to predict.\n[45,50,5]",
            "[45,50,5]\nExplanation: wait, I retract that.",
        ]:
            self.assertIsNone(extract(bad, task))

    def test_option_records(self):
        good = '[{"category":"C","percentage":10},{"category":"A","percentage":50},{"category":"B","percentage":40}]'
        self.assertEqual(extract(good, RetryTests.task)[0], [50, 40, 10])
        for bad in [
            good.replace('"C"', '"A"'),
            good.replace('"C"', '"D"'),
            good.replace("10", "11"),
            good.replace('"C"', '"A","category":"C"'),
        ]:
            self.assertIsNone(extract(bad, RetryTests.task))

    def test_numbered_scale(self):
        task = dict(
            letters="ABCDEFGHIJ",
            options=[
                "1 Never justifiable",
                *map(str, range(2, 10)),
                "10 Always justifiable",
            ],
        )
        self.assertEqual(extract("5", task)[0], ["E"])
        self.assertEqual(extract("A) 1", task)[0], ["A"])
        self.assertIsNone(extract("A) 2", task))
        self.assertIsNone(extract("1", dict(letters="AB", options=["Yes", "No"])))

    def test_caveat(self):
        self.assertEqual(extract("45 (a rough guess)", {})[0], [45])
        self.assertEqual(extract("Final answer: **38**", {})[0], [38])
        for bad in [
            "45 (or 50 as a guess)",
            "0 reflects the absence of data.\nFinal answer: 0",
            "Answer: 35\nFinal answer: 65",
            "A placeholder.\nFinal answer: 25",
        ]:
            self.assertIsNone(extract(bad, {}))
