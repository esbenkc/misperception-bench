import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/v5"))
from recover import recover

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
