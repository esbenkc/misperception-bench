"""Check the published pilot against the observation selection and cumulative inputs."""
import csv
import unittest
from collections import Counter
from math import isclose
from pathlib import Path

from scripts.verify_baseline import rows

RESULTS = Path(__file__).resolve().parents[1] / "results/v4"
CONDITIONS = ("plain", "official", "public_guess", "memory_check",
              "imagine_dated", "imagine_undated", "group_prediction")


def read_csv(name):
    with (RESULTS / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class UnifiedPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = read_csv("pilot.csv")
        cls.selection = read_csv("raw_runs/perspective/pilot.csv")

    def test_model_question_grid(self):
        groups = {(p["source_version"], p["question_group"])
                  for p in rows(RESULTS / "dataset/pairs.jsonl.gz")}
        self.assertEqual(len(groups), 311)
        models = {p["model"] for p in self.pilot}
        self.assertEqual(len(models), 8)
        expected = {(version, group, model) for version, group in groups for model in models}
        actual = [(p["version"], p["question_id"], p["model"]) for p in self.pilot]
        self.assertCountEqual(actual, expected)

    def test_conditions_and_followups(self):
        missing = Counter()
        retries = Counter()
        for row in self.pilot:
            used = row["followup_used"].split("|") if row["followup_used"] else []
            retried = row["retry_used"].split("|") if row["retry_used"] else []
            self.assertTrue(set(used) <= set(retried) <= set(CONDITIONS))
            self.assertEqual(retried, [mode for mode in CONDITIONS if mode in retried])
            retries.update(retried)
            for condition in CONDITIONS:
                self.assertTrue(row[condition + "_prompt"].strip())
                if not row[condition + "_response"].strip():
                    self.assertNotIn(condition, retried)
                    missing[condition] += 1
        self.assertEqual(retries, dict(plain=83, official=109, public_guess=14, memory_check=248,
                                       imagine_dated=9, imagine_undated=14, group_prediction=26))
        self.assertEqual(missing, dict(plain=28, official=40, public_guess=5, memory_check=12,
                                       imagine_dated=2, imagine_undated=1, group_prediction=6))

    def test_human_results(self):
        selected = {p["question"]: p for p in self.selection}
        self.assertEqual(len(selected), 311)
        for row in self.pilot:
            original = selected[row["question_id"]]
            self.assertEqual(original["version"], row["version"])
            value = float(row["human_result_pct"])
            target = float(original["human_value"])
            if row["question_id"] == "perceived_inflation_12m":
                # The pilot exports a mean. The ECB recall question asks for the median.
                self.assertEqual((original["unit"], original["wave"]), ("FRA", "ecb_ces_2025-12"))
                self.assertEqual((row["human_statistic"], value), ("Winsorized mean (%)", 3.8))
                self.assertEqual((original["human_stat"], target), ("median", 2.1))
                self.assertIn("median", row["memory_check_prompt"].lower())
            else:
                self.assertTrue(isclose(value, target, abs_tol=1e-7), row["question_id"])
