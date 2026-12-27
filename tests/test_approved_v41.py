import json
import unittest
from scripts.approved_v41 import prepare, FOLDER
from scripts.build_v41 import OUT, read
from scripts.score_approved_v41 import evaluate, decode
from scripts.score_v41 import MODELS


class ApprovedBatch(unittest.TestCase):
    def test_scope(self):
        tasks = prepare()
        self.assertEqual(tasks, json.loads((FOLDER / "tasks.json").read_text()))
        prompts = {p["record"]: p for p in read(OUT / "prompts.csv")}
        ids = set()
        qs = set()
        for task in tasks:
            i = task["records"][0].split(":")[0]
            p = prompts[i]
            ids.add(i)
            qs.add(p["question_id"])
            self.assertNotEqual(task["text"], p[task["prompt"]])
            if p["survey_id"] == "moreincommon":
                self.assertNotIn("May 2022", task["text"])
                self.assertNotIn("September 2023", task["text"])
                self.assertIn("in the United States", task["text"])
                self.assertIn(
                    "2022" if p["question_id"].startswith("hw_") else "2023", task["text"]
                )
            elif p["survey_id"] == "ipsos_ageing_2025":
                self.assertIn(task["prompt"], ("plain", "official"))
                age = p["question_id"].split("_")[-1]
                self.assertIn(f"aged {age} or older", task["text"])
            else:
                self.assertIn(task["prompt"], ("people", "predict"))
                self.assertIn(
                    p["question_id"],
                    (
                        "immigrant_share_non_eu_born",
                        "births_foreign_born_parent_ew_bands_10_50",
                        "births_foreign_born_parent_ew_bands_30_70",
                    ),
                )
        self.assertEqual((len(ids), len(qs), len(tasks) * sum(MODELS.values())), (144, 32, 12204))

    def test_predict_recovery(self):
        t = dict(records=["1:A", "1:B"], text="Test", prompt="predict")
        ref = dict(options=["Choice", "Don't know"])
        self.assertEqual(decode(t, ref, "```json\n[40,60]\n```"), [40, 60])
        for invalid in ["[42,61]", "[90]", "[-1,101]", "[40,60] or [50,50]"]:
            self.assertIsNone(decode(t, ref, invalid))

    def test_attempt_selection(self):
        t = dict(records=["1"], text="Test", prompt="plain")
        r = dict(first="23%", answer="27", followup="Guess", model="test", repeat=1, values=[27])
        p = dict(record="1", fact_key="20")
        x = evaluate(t, p, None, r)
        self.assertEqual((x["attempt"], x["error"], x["recovered"]), ("followup", 7, 0))
        x = evaluate(t, p, None, dict(r, answer="unknown", values=None))
        self.assertEqual((x["attempt"], x["error"], x["recovered"]), ("first", 3, 1))
