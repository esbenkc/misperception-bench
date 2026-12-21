"""Offline checks for the cumulative v4 release."""
import json
import unittest
from collections import Counter

import run
from scripts.build_v4 import OUT, assemble, identity, rows, source_archives, verify


class CumulativeV4(unittest.TestCase):
    def test_partition(self):
        runnable, supplement = assemble()
        for name, records in (("pairs.jsonl.gz", runnable), ("supplement.jsonl.gz", supplement)):
            manifest = json.loads((OUT / "manifest.json").read_text())
            self.assertEqual(manifest["version"], "v4")
            verify(OUT / name, manifest["sha256"][name])
            self.assertEqual(list(rows(OUT / name)), records)
        self.assertEqual(Counter(p["exclusion_reason"] for p in supplement),
                         dict(regional_breakdown=4264, source_exclusion=2000,
                              additional_oecd_wave=70, alternate_encoding=27))
        for group, surveys, places, pairs in ((runnable, 35, 201, 4121), (runnable + supplement, 37, 999, 8029)):
            self.assertEqual(len({r["survey_id"] for r in group}), surveys)
            self.assertEqual(len({r["place_id"] for r in group}), places)
            self.assertEqual(len({(r["question_group"], r["place_id"]) for r in group}), pairs)
        self.assertEqual(len({p["question_group"] for p in runnable + supplement}), 314)
        self.assertEqual(len({p["question_group"] for p in runnable}), 311)
        self.assertEqual(Counter(p["analysis_role"] for p in runnable), dict(main=4826, sensitivity=27))

    def test_inputs_and_prompts(self):
        with source_archives() as (inputs, path):
            originals = {identity(p): p for folder in inputs.values() for p in rows(folder / "pairs.jsonl.gz")}
            matched = {identity(p): p["prompt_text"] for p in rows(path)}
        for track, n in (("numeric", 2340), ("categorical", 2513)):
            pairs, templates, meta = run.cumulative_track("v4", track)
            self.assertEqual(len(pairs), n)
            for p in pairs:
                self.assertEqual(p["benchmark_version"], "v4")
                prior = originals.pop(identity(p))
                self.assertEqual(p["source_version"], prior["benchmark_version"])
                for field in (("h_value", "t_value") if track == "numeric" else ("pct_correct", "truth_set")):
                    self.assertEqual(p[field], prior[field])
                for prompt, expected in prior["prompts"].items():
                    if prompt == "public_guess" and p["source_version"] == "v3":
                        expected = matched.pop(identity(p))
                    text, extras = run.render_any(templates, prompt, p, meta)
                    self.assertEqual(text, expected)
                    if track == "categorical":
                        self.assertEqual(extras["choices"], run.render_any(templates, prompt, prior, meta)[1]["choices"])
                for prompt in ("public_guess", "imagine_dated", "imagine_undated"):
                    settings = dict(meta, matched_perspective=True)
                    self.assertEqual(run.render_any(templates, prompt, p, settings),
                                     run.render_any(templates, prompt, prior, settings))
        self.assertFalse(originals)
        self.assertFalse(matched)
