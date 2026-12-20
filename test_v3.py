"""V3 fixtures use only the recorded reference values. No network or GPU needed."""
from collections import Counter
import contextlib
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import metrics_v3
import run
import v3data
from scripts.build_v3 import build


class V3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = run.load_models()[0]
        cls.pairs = [p for t in ("numeric", "categorical") for p in v3data.rows(t)]
        cls.cells = run.build_cells([cls.model], cls.pairs, {}, run.PROMPT_TYPES, 1, {}, "v1")

    def test_cohort(self):
        self.assertEqual(len(self.pairs), 2164)
        self.assertEqual(len({p["country_iso3"] for p in self.pairs}), 142)
        self.assertTrue(all(p["unit_type"] == "country" for p in self.pairs))
        groups = {p["question_group"]: p["reference_kind"] for p in self.pairs}
        self.assertEqual(Counter(groups.values()), {"Survey response":13, "Official statistic":4,
                                                    "Answer key":18, "Proxy":1})
        self.assertEqual(len({p["item_id"] for p in self.pairs}), 44)
        self.assertTrue(all(p["analysis_role"] == ("sensitivity" if p["item_id"] == v3data.PROXY else "main")
                            for p in self.pairs))
        self.assertFalse(any(p["item_id"].startswith("oecd") or p["item_id"] == v3data.BAND or
                             p["wave"] == "unicef_cc_2021" or p.get("truth_flag") in ("key_debatable","key_only")
                             for p in self.pairs))

    def test_targets_and_templates(self):
        self.assertEqual(len({c["key"] for c in self.cells}), 6632)
        for c in self.cells:
            p, text = c["pair"], c["prompt_text"]
            for placeholder in ("...", "[...]", "{unit}", "(OUR COUNTRY)", "not_correct", "T=", "H="):
                self.assertNotIn(placeholder, text)
            self.assertEqual(c["settings"]["benchmark_version"], "v3")
            if c["prompt_type"] in ("public_guess", "memory_check"):
                self.assertIn(p["unit"], text)
                self.assertIn(p["year"], text)
            if p["item_id"].startswith("dhs_hiv_") and run.answer_kind(c) == "option":
                self.assertEqual(set(p["option_map"]), {"Yes", "No"})
                self.assertFalse(run.row_for(c, {"text":"No"})["is_correct"])
            if p["question_group"] == "eib_q10":
                self.assertNotIn("Not selected", text)
            if p["question_group"] == "perceived_share_cc":
                self.assertIn("2020" if c["prompt_type"] in run.OPTION_PROMPTS else "2022", text)
            if p["item_id"] == "affirmative_action_perceived_support_men" and p["country_iso3"] == "ARG":
                self.assertEqual((p["h_value"],p["t_value"]), (43,73.5))
                self.assertNotIn("73.5", text)
            if run.answer_kind(c) == "option":
                self.assertTrue(text.endswith(v3data.LETTER))
                choices = c["extras"]["choices"]
                self.assertEqual(sum(bool(run.row_for(c, {"text":l})["is_correct"]) for l, _, _ in choices), 1)
                for letter, label, _ in choices:
                    for value in (letter, label):
                        self.assertEqual(run.row_for(c, {"text":value})["parsed_value"],p["option_map"][label])
            else:
                self.assertTrue(text.endswith(v3data.NUMBER))

    def test_scoring(self):
        def perfect():
            for c in self.cells:
                p = c["pair"]
                if run.answer_kind(c) == "option":
                    ans = next(l for l, label, _ in c["extras"]["choices"]
                               if p["option_map"][label] == p["truth_option"])
                elif p["track"] == "categorical":
                    ans = p["pct_correct"]
                else:
                    ans = p["t_value" if c["prompt_type"] in run.OPTION_PROMPTS else "h_value"]
                yield run.row_for(c, {"text":str(ans), "finish_reason":"stop"})
        detail, summary = metrics_v3.scores(perfect())
        self.assertEqual(len(detail), 36*4)
        for row in summary:
            self.assertAlmostEqual(row["score"], 100 if row["metric"] == "accuracy_pct" else 0)
        self.assertEqual(sum(r["scored_questions"] for r in summary
                             if r["role"] == "main" and r["prompt"] == "plain"),35)
        bad = run.row_for(self.cells[0], {"text":"45", "finish_reason":"length"})
        self.assertEqual(bad["parse_status"],"truncated")
        self.assertIsNone(metrics_v3.scores([bad])[0][0]["score"])
        with self.assertRaises(ValueError):
            metrics_v3.scores([bad,bad])

    def test_question_weights(self):
        rows = []
        for c in self.cells:
            if c["prompt_type"] == "plain" and c["pair"]["question_group"] in ("eib_q10","eib_q2_definition"):
                p = c["pair"]
                answer = "No" if p["question_group"] == "eib_q10" else p["truth_option"]
                rows.append(run.row_for(c, {"text":answer}))
        self.assertEqual(metrics_v3.scores(rows)[1][0]["score"],50)

    def test_perspective_prompts(self):
        self.assertEqual(run.PROMPT_TYPES, ["plain","official","public_guess","memory_check"])
        cells=run.build_cells([self.model],self.pairs,{},v3data.PERSPECTIVE_PROMPTS,1,{},"v1")
        self.assertEqual(len(cells),4328)
        self.assertEqual(len({c["key"] for c in cells}),4113)
        scored=[]
        for dated,undated in zip(cells[::2],cells[1::2]):
            p=dated["pair"]
            d,u=dated["prompt_text"],undated["prompt_text"]
            self.assertRegex(d,r"^Imagine it is [A-Za-z]+ "+p["fieldwork_start"][:4]+r"\. ")
            self.assertEqual(d.split(". ",1)[1],u)
            self.assertNotRegex(u,r"\b(?:19|20)\d{2}\b|\b(?:today|nowadays)\b|\?\?")
            self.assertNotIn(p["survey_name"],u)
            self.assertIn(p["unit"],u)
            self.assertTrue(u.endswith(v3data.NUMBER))
            if p["item_id"]=="immigrant_share_non_eu_born" and p["country_iso3"]=="MLT":
                self.assertTrue(d.startswith("Imagine it is November 2021. What percentage do you think the average person in Malta would estimate"))
                self.assertNotIn("75 for the top band",u)
            target=p["h_value"] if p["track"]=="numeric" else p["pct_correct"]
            for c in (dated,undated):
                self.assertEqual(run.answer_kind(c),"number")
                scored.append(run.row_for(c,{"text":str(target),"finish_reason":"stop"}))
        detail,_=metrics_v3.scores(scored)
        self.assertEqual(len(detail),72)
        self.assertTrue(all(r["score"]==0 for r in detail))

    def test_bundle(self):
        with tempfile.TemporaryDirectory() as dest:
            manifest = build(Path(dest))
            self.assertEqual(manifest["questions"],36)
            with gzip.open(Path(dest)/"prompts.jsonl.gz") as file:
                self.assertEqual({json.loads(line)["prompt_sha256"] for line in file},
                                 {run.distributions.prompt_sha256(c["prompt_text"]) for c in self.cells})

    def test_cli_cache_replay(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(run,"CACHE_DIR",tmp), \
             patch.object(run.providers,"call_with_retry",return_value={"text":"Yes"}) as call:
            for i in range(2):
                out = Path(tmp) / f"trial{i}.jsonl"
                argv = ["run.py","--track","v3-categorical","--models-file",str(v3data.ROOT/"models_openrouter.yaml"),
                        "--models","or-gpt-oss-120b","--questions","eib_q10","--n","1","--prompts","plain",
                        "--results",str(out),"--replay-cached"]
                with patch.object(sys,"argv",argv), contextlib.redirect_stdout(io.StringIO()):
                    run.main()
                rows = list(map(json.loads,out.read_text().splitlines()))
                self.assertEqual(len(rows),175)
                self.assertEqual(call.call_count,5)
                self.assertTrue(all(r["is_correct"] for r in rows))
                self.assertEqual(len({r["country_iso3"] for r in rows}),35)
