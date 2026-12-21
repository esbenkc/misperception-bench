"""The refreshed protocol is opt-in and matches question, market, wave and seed."""
import csv
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from collections import Counter
import perspective as pm
from scripts.build_perspective import build


class PerspectiveTests(unittest.TestCase):
    def test_cohort_and_human_targets(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)
            rows=build(path)
            self.assertEqual(Counter(r["version"] for r in rows),{"v2.1":275,"v3":36})
            with gzip.open(path/"pilot.jsonl.gz","rt") as f:
                prompts=list(map(json.loads,f))
            self.assertEqual(len({x["prompt_sha256"] for x in prompts}),930)
            self.assertTrue(all("human_value" not in r and "truth_option" not in r and
                                "anchor" not in r and "human_stat" not in r for r in prompts))
            with gzip.open(path/"all_prompts.jsonl.gz","rt") as f:
                all_prompts=list(map(json.loads,f))
            self.assertEqual(len(all_prompts),(2689+2164)*3)
            for public,dated,undated in zip(*[iter(all_prompts)]*3):
                self.assertEqual([r["prompt_type"] for r in [public,dated,undated]],list(pm.TYPES))
                self.assertRegex(public["prompt_text"],r"^If you asked .+ the following question, what would you predict for this group\?\n\n")
                self.assertIn("Estimate the percentage ",public["prompt_text"])
                self.assertEqual(dated["prompt_text"].split(". ",1)[1],undated["prompt_text"])
                if public["item"]=="immigrant_share_non_eu_born" and public["unit"]=="MLT":
                    self.assertTrue(dated["prompt_text"].startswith("Imagine it is November 2021. "))
                    self.assertNotIn("2021",undated["prompt_text"])
                if public["item"]=="climate_wtc1pct_perceived_share":
                    self.assertTrue(dated["prompt_text"].startswith("Imagine it is 2021–2022. "))
            self.assertTrue(any("2020 election" in x["prompt_text"] for x in all_prompts
                                if x["prompt_type"]=="imagine_undated"))
            for r in rows:
                self.assertEqual(r["imagine_dated"],"Imagine it is "+r["anchor"]+". "+r["imagine_undated"])
                self.assertTrue(r["human_value"] is not None)
