import unittest
from collections import Counter

from scripts.build_cumulative_v3 import source_archives
from scripts import v3_public_guess as pg
from scripts import compare_v3_public_guess as paired


class PublicGuessTests(unittest.TestCase):
    def test_archived_prompts_match_rendering(self):
        with source_archives() as (_, path):
            prompts = paired.load_prompts(path.parent)
        for track in pg.TRACKS:
            for pair, text, _ in pg.inputs(track):
                key = (track, pair["item_id"], pair["unit_id"], pair["wave"])
                self.assertEqual(prompts[key]["prompt_text"], text)

    def test_population_target_and_waves(self):
        groups = set()
        for track in pg.TRACKS:
            prompts = list(pg.inputs(track))
            self.assertEqual(len(prompts) * 5, pg.TRACKS[track][0])
            self.assertEqual(len(set(t for _, t, _ in prompts)) * 5, pg.TRACKS[track][1])
            for pair, text, extra in prompts:
                groups.add(pair["question_group"])
                old = pg.v3data.render(pair, "public_guess")[0]
                self.assertTrue(old.startswith("In "))
                self.assertTrue(text.startswith(f"If you asked {pair['estimator']} the following question, "))
                self.assertNotIn("Imagine it is", text)
                self.assertNotIn("what was the average", text)
                self.assertNotIn("20" + pair["fieldwork_start"][2:4], text.split("\n")[0])
                if track == "numeric":
                    self.assertIn("what would the average person guess?", text)
                    self.assertEqual("multiplying it by 10" in text, "neighbors" in pair["item_id"])
                elif "action" in pair:
                    self.assertIn(pair["action"], text)
                else:
                    self.assertIn("what percentage would choose", text)
                    for letter, label, _ in extra["choices"]:
                        self.assertIn(letter + ") " + label, text)
        self.assertEqual(len(groups), 36)

    def test_separate_seeds_and_scoring(self):
        model = pg.v.configure("primary")[0]
        for track in pg.TRACKS:
            cells, unique = pg.cells_for(model, track)
            self.assertEqual((len(cells), len(unique)), pg.TRACKS[track])
            self.assertEqual(Counter(c["settings"]["seed"] for c in cells),
                             {1000+i:len(cells)//5 for i in range(5)})
            cell = cells[0]
            row = pg.q.result(cell, {"text":"0","finish_reason":"stop"})
            self.assertEqual(row["prompt_type"], "public_guess")
            self.assertEqual(row["prompt_variant"], pg.VARIANT)
            self.assertEqual(row["parsed_value"], 0)
            self.assertEqual(pg.h.run.answer_kind(cell), "number")
            self.assertEqual(pg.q.result(cell, {"text":"3","finish_reason":"length"})["parse_status"], "truncated")
