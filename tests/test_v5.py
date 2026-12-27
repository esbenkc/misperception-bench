import csv
import unittest
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class TestV5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_rows("v5.csv")

    def test_coverage(self):
        self.assertEqual(len(self.rows), 9878)
        self.assertEqual(len({r["question_id"] for r in self.rows}), 687)
        self.assertEqual(len({r["study"] for r in self.rows}), 41)
        missing = []
        for r in self.rows:
            self.assertTrue(r["human_response_pct"] and r["source_url"])
            if r["question_type"] in ("Factual knowledge", "Statistical belief"):
                self.assertTrue(
                    (r["fieldwork_pct"] or r["fieldwork_answer"])
                    and r["fieldwork_source"]
                )
            elif r["question_type"] == "Second-order belief":
                if not r["survey_answer"]:
                    missing.append(r["survey_id"])
                    self.assertTrue(r["survey_source_detail"])
                else:
                    self.assertTrue(r["survey_source"])
        self.assertEqual(Counter(missing), {"v5_atp": 5, "v5_i26": 1})

    def test_study_values_unchanged(self):
        baseline = read_rows("v4.1.csv")

        def original(r):
            return {k: v for k, v in r.items() if not k.startswith("latest_")}

        refreshed = 0
        for old, new in zip(baseline, self.rows[: len(baseline)], strict=True):
            self.assertEqual(original(old), original(new))
            if old != new:
                self.assertFalse(old["latest_pct"] or old["latest_answer"])
                self.assertTrue(
                    (new["latest_pct"] or new["latest_answer"])
                    and new["latest_year"]
                    and new["latest_source"]
                )
                refreshed += 1
        self.assertEqual(refreshed, 91)
        for r in self.rows:
            if r["question_id"] == "eb104_sd20a1_euro_area_20_members":
                self.assertEqual(
                    (r["fieldwork_answer"], r["latest_answer"]), ("True", "False")
                )

    def test_target_pairs(self):
        new = [r for r in self.rows if r["survey_id"] in ("v5_lees", "v5_swim")]
        self.assertEqual(len(new), 57)
        self.assertEqual(len({(r["question_id"], r["target_group"]) for r in new}), 57)
        self.assertEqual(set(Counter(r["question_id"] for r in new).values()), {3})
        for r in new:
            self.assertEqual(r["ground_truth_data_type"], "N/A")
            self.assertNotEqual(r["source_url"], r["survey_source"])
        pairs = {
            (r["source_item_id"], r["target_group"]): (
                r["human_response_pct"],
                r["survey_answer"],
            )
            for r in new
        }
        self.assertEqual(pairs["P11", "All registered voters"], ("46", "59% support"))
        self.assertEqual(pairs["P12", "All registered voters"], ("45", "55% support"))
        self.assertEqual(
            pairs["Climate change", "Americans"], ("46.3", "41% very big problem")
        )
