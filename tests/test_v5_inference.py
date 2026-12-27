import json, unittest, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/v5"))
from worker import parse, selected
from prompts import inventory, make, OUT


class TestV5Inference(unittest.TestCase):
    def test_outputs(self):
        t = {"size": 3}
        for a in ("[5,90,5]", "```json\n[5,90,5]\n```"):
            self.assertEqual(parse(a, t), [5, 90, 5])
        for a in (
            "[100,0]",
            "[20,20,20]",
            "[true,95,4]",
            "[0,-1,101]",
            "[0,0,100] or [1,2,97]",
        ):
            self.assertIsNone(parse(a, t))
        self.assertEqual(parse("b.", {"letters": "ABC"}), ["B"])
        self.assertIsNone(parse("D", {"letters": "ABC"}))
        self.assertIsNone(parse("1 or 2", {}))
        self.assertEqual(
            selected(dict(first="45%</think>45", answer="70", followup="Guess"), {}),
            ([45], 1),
        )
        self.assertEqual(
            selected(dict(first="?", answer="70", followup="Guess"), {}), ([70], 2)
        )

    def test_all_prompts(self):
        tasks = json.loads((OUT / "tasks.json").read_text())
        stored = {(u, t["prompt"]): t for t in tasks for u in t["records"]}
        rows = inventory()
        self.assertEqual(len(stored), 5864 * 4)
        self.assertEqual(len(rows), 5864)
        for x in rows:
            ts = list(make(x))
            self.assertEqual(
                [t["prompt"] for t in ts],
                [
                    "stance" if x["analysis_role"] == "personal" else "plain",
                    "memory",
                    "people",
                    "predict",
                ],
            )
            for t in ts:
                actual = stored[x["unit_id"], t["prompt"]]
                self.assertEqual(dict(actual, records=t["records"]), t)
                self.assertNotIn("[", t["text"])
