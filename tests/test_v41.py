"""Regressions for the incremental 4.1 release."""

import json
import unittest
from collections import Counter

from scripts.build_v41 import CLIMATE, CENSUS, DEFINITION, DATA, OUT, PROMPTS, model_wording, read
from scripts.run_v41 import parse
from scripts.score_v41 import MODELS, target


class ClimateRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read(DATA / "v4.1.csv")
        cls.prompts = read(OUT / "prompts.csv")
        cls.old = {p["record"]: p for p in read(OUT.parent / "v4/rerun/prompts.csv")}
        cls.tasks = json.loads((OUT / "tasks.json").read_text()) + json.loads(
            (OUT / "electricity/tasks.json").read_text()
        )
        cls.tasks.extend(json.loads((OUT / "ireland/tasks.json").read_text()))
        cls.current = {p["record"]: p for p in cls.prompts}

    def test_counts(self):
        self.assertEqual(len(self.rows), 4014)
        self.assertEqual(len(self.current), 4014)
        self.assertEqual(len({r["survey_id"] for r in self.rows}), 27)
        self.assertEqual(len({r["question_id"] for r in self.rows}), 267)
        self.assertFalse(any(r["derived_group"] == "yes" for r in self.rows))
        excluded = read(DATA / "exclusions/kcl_derived_v41.csv")
        self.assertEqual(len(excluded), 11)
        self.assertEqual(len({r["question_id"] for r in excluded}), 2)
        for p, r in zip(self.prompts, self.rows, strict=True):
            self.assertEqual(p["question_id"], r["question_id"])
            self.assertEqual(p["country"], r["country"])

    def test_study_references(self):
        income = next(r for r in self.rows if r["question_id"] == "income_over_500k")
        self.assertEqual(income["fieldwork_match"], "study_reported")
        self.assertEqual(income["fieldwork_year"], "2022")
        self.assertEqual(income["fieldwork_pct"], "0.74")
        self.assertEqual(income["human_response_pct"], "25.98")
        self.assertEqual(income["latest_pct"], "")
        self.assertTrue(
            all(
                r["fieldwork_match"] == "approximate"
                for r in self.rows
                if r["question_id"] == "immigrant_share_non_eu_born"
            )
        )
        self.assertTrue(
            all(
                r["fieldwork_match"] != "study_reported"
                for r in self.rows
                if r["ground_truth_data_type"] == "N/A"
            )
        )

    def test_climate(self):
        extra = [r for r in self.rows if r["survey_id"] in CLIMATE]
        self.assertEqual(Counter(r["survey_id"] for r in extra), dict(zip(CLIMATE, [214, 55, 180, 490])))
        self.assertEqual(len({r["question_id"] for r in extra}), 26)
        self.assertFalse(any("clim_rank" in r["question_id"] or r["wave"] == "ccos_2022" for r in extra))
        for r in extra:
            self.assertTrue(r["fieldwork_answer"] and r["fieldwork_source_detail"])
            if r["output_data_type"] == "Multi-select":
                self.assertEqual(r["human_statistic"], "Share selected")
                self.assertIn(r["response_option"], json.loads(r["response_options"]))
                distribution = json.loads(r["option_shares_pct"])
                self.assertEqual(
                    float(r["human_response_pct"]),
                    distribution.get("Selected", distribution.get(r["response_option"] + " selected")),
                )
        for p in self.prompts:
            if p["survey_id"] in CLIMATE:
                self.assertEqual([k for k in PROMPTS if p[k]], ["memory", "people", "predict"])
                self.assertEqual(target(p, "predict"), float(p["human_pct"]))

    def test_wording_scope(self):
        policy = [p for p in self.prompts if p["question_id"] == "re100_by_2035_us"]
        self.assertEqual(len(policy), 55)
        for p in policy:
            self.assertIn("hold the following opinions", p["question"])
            for condition in ("plain", "memory", "people"):
                self.assertIn("support requiring", p[condition])
        preserved = [p for p in self.prompts if p["question_id"] in {"atheist", "own_gun", "veteran"}]
        self.assertEqual(len(preserved), 3)
        for p in preserved:
            for field in ("question", *PROMPTS):
                self.assertEqual(p[field], self.old[p["record"]][field])

    def test_interviewer_cue(self):
        edited = set()
        for i, row in self.old.items():
            for k in PROMPTS:
                if "[READ LIST]" in row[k]:
                    p = self.current[i]
                    self.assertEqual(p["question"], row["question"])
                    self.assertEqual(p[k], row[k].replace(" [READ LIST]", ""))
                    self.assertNotIn("[READ LIST]", p[k])
                    edited.add((i, k))
        self.assertEqual(len(edited), 21)
        self.assertEqual(len({i for i, k in edited}), 7)
        self.assertFalse(edited & {(i, t["prompt"]) for t in self.tasks for i in t["records"]})

    def test_uk_predict(self):
        p = self.current["433"]
        for key in ("question", "memory", "people", "plain", "official", "human_pct", "fact_key"):
            self.assertEqual(p[key], self.old["433"][key])
        rows = read(OUT / "bands/targets.csv")
        self.assertEqual([int(r["pct"]) for r in rows], [1, 4, 1, 4, 10, 14, 14, 40, 12])
        for k, r in zip("ABCDEFGHI", rows, strict=True):
            self.assertIn(f"{k}) {r['band']}", p["predict"])
        self.assertIn(p["question"], p["predict"])
        [t] = json.loads((OUT / "bands/tasks.json").read_text())
        self.assertEqual(t["text"], p["predict"])
        self.assertEqual(t["records"], ["433:" + k for k in "ABCDEFGHI"])

    def test_write_in_removed_without_rerun(self):
        edited = set()
        for i, row in self.old.items():
            for k in PROMPTS:
                if " Write in " in row[k]:
                    p = self.current[i]
                    self.assertEqual(p["question"], row["question"])
                    self.assertEqual(
                        p[k], row[k].replace(" Write in 0-100", "").replace(" Write in 1-100?", "")
                    )
                    self.assertNotIn(" Write in ", p[k])
                    edited.add((i, k))
        self.assertEqual(len(edited), 73)
        self.assertEqual(len({i for i, k in edited}), 20)
        self.assertFalse(edited & {(i, t["prompt"]) for t in self.tasks for i in t["records"]})

    def test_ireland(self):
        self.assertEqual(self.old["625"]["question"], self.current["625"]["question"])
        for k in ["plain", "official", "memory", "people"]:
            self.assertIn(
                "working-age people living in Ireland who were born outside Ireland",
                self.current["625"][k],
            )
            self.assertNotEqual(self.old["625"][k], self.current["625"][k])
        self.assertEqual(self.old["25"], self.current["25"])

    def test_exact_delta(self):
        jobs = {(i, t["prompt"]): t["text"] for t in self.tasks for i in t["records"]}
        delta = {
            (i, k): p[k]
            for i, p in self.current.items()
            for k in PROMPTS
            if p[k] and p[k] != model_wording(self.old.get(i, {}), k)
        }
        self.assertEqual(delta.pop(("433", "predict")), self.current["433"]["predict"])
        self.assertEqual(jobs, delta)
        ids = {i for i, k in jobs if i in self.old}
        self.assertEqual(len(ids), 211)
        self.assertEqual((len(self.tasks) + 1) * sum(MODELS.values()), 118260)
        self.assertEqual(len({self.current[i]["question_id"] for i in ids}), 20)
        self.assertEqual(sum(CENSUS in text for text in jobs.values()), 10)
        self.assertEqual(sum(DEFINITION in text for text in jobs.values()), 54)
        for i, p in self.current.items():
            if i in self.old and "Split B" in p["population"]:
                self.assertEqual(p, self.old[i])
            for k in PROMPTS:
                self.assertNotIn("[member of a political party]", p[k])
                if p["question_id"] == "perceived_share_cc" and p[k]:
                    self.assertIn("E) ", p[k])
                    self.assertIn("Don’t know", p[k])
        self.assertIn("negative number", self.current["414"]["people"])
        self.assertEqual(self.current["415"], self.old["415"])

    def test_allocation(self):
        joint = [t for t in self.tasks if len(t["records"]) > 1]
        self.assertEqual(Counter(len(t["records"]) for t in joint), {4: 24, 5: 32})
        for t in joint:
            self.assertEqual(len({self.current[i]["population"] for i in t["records"]}), 1)
            self.assertIn("summing to 100", t["text"])
        self.assertEqual(parse("[0, 55.2, 40, 4.8]", 4), [0, 55.2, 40, 4.8])
        for value in ["[50,30,19,0]", "[100]", "[110,-10,0,0]", "[true,99,0,0]", "[NaN,0,0,0]"]:
            self.assertIsNone(parse(value, 4))
        self.assertIsNone(parse("-2", 1))
        self.assertEqual(parse("-2", 1, True), [-2.0])
