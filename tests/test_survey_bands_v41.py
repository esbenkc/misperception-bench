import json
import unittest
from unittest.mock import patch

from scripts.run_v41 import infer, parse_task
from scripts.survey_bands_v41 import batch, score
from scripts.approved_v41 import FOLDER


class SurveyBands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.targets = batch()

    def test_published_batch(self):
        self.assertEqual(self.tasks, json.loads((FOLDER / "tasks.json").read_text())[-58:])
        self.assertEqual(self.targets, json.loads((FOLDER / "band_targets.json").read_text()))
        self.assertEqual(len(self.targets), 29)
        for people, predict in zip(self.tasks[::2], self.tasks[1::2], strict=True):
            i = people["records"][0]
            n = 8 if i in ("247", "248") else 11
            self.assertEqual(len(predict["records"]), n)
            self.assertEqual(len(people["letters"]), n - 1)
            self.assertNotIn("Don't know", people["text"])
            self.assertIn("Don't know", predict["text"])
            self.assertIsNone(parse_task(predict["records"][-1][-1], people))
            self.assertIsNone(parse_task("30", people))
            self.assertIsNone(parse_task("A or B", people))
            self.assertIsNone(parse_task(json.dumps([0] * n), predict))
            self.assertIsNone(parse_task(json.dumps([100] + [0] * (n - 2)), predict))
            if n == 11:
                for t in (people, predict):
                    self.assertIn("legally residing", t["text"])
                    self.assertIn(self.targets[i]["country"], t["text"])

    def test_metrics(self):
        for t in self.tasks:
            i = t["records"][0].split(":")[0]
            ref = self.targets[i]
            if t["prompt"] == "predict":
                v = [100] + [0] * (len(ref["shares"]) - 1)
                result = score(t, ref, json.dumps(v))
                self.assertAlmostEqual(
                    result["mean_absolute_error_pp"],
                    (100 + sum(ref["shares"]) - 2 * ref["shares"][0]) / len(v),
                )
            elif i in ("247", "248"):
                letter = "B" if i == "247" else "C"
                self.assertEqual(score(t, ref, letter)["distance_in_options"], 0)
                self.assertGreater(score(t, ref, "G")["distance_in_options"], 0)
            else:
                self.assertEqual(score(t, ref, "J")["midpoint_pct"], 75)
                self.assertEqual(score(t, ref, "A")["midpoint_pct"], 1.5)

    @patch("scripts.run_v41.request", side_effect=[("H", 0), ("b", 0)])
    def test_retry(self, request):
        t = next(t for t in self.tasks if t["records"] == ["247"])
        result = infer(("test", 0, 1, t))
        self.assertEqual(result["values"], ["B"])
        self.assertEqual(result["first"], "H")
        self.assertIn("letter", result["followup"])
