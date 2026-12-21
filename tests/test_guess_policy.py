import unittest
import gzip
import tempfile
import json
from pathlib import Path
from scripts import guess_policy as gp, quality_retry as qr
from tests.test_quality_retry import fixture


class GuessTests(unittest.TestCase):
    def test_natural_first_turn(self):
        for answer in ("UNKNOWN","I don't know","I do not have data for the top 1% in 2025.","[answer]","150"):
            r=fixture(raw_text=answer,finish_reason="stop",truth_set=["99"])
            p=gp.plan(r)
            self.assertEqual(p["messages"][:2],[dict(role="user",content=r["prompt_text"]),dict(role="assistant",content=answer)])
            self.assertIn("educated guess",p["messages"][2]["content"])
            self.assertNotIn("UNKNOWN",p["messages"][2]["content"])
            self.assertEqual(p,gp.plan(dict(r,truth_set=["45"])))
            self.assertIsNone(gp.plan(r,{"status":"empty"}))

    def test_percentage_is_terminal(self):
        for s,v in (("0",0),("0%",0),("100",100),("~25",25),("About 25%",25),
                    ("I don't know exactly but my best guess is 32%.",32),
                    ("The figure is **5** percent.",5),(".25%",.25),("1 in 4",25)):
            r=fixture(raw_text=s,finish_reason="stop")
            self.assertEqual(gp.decision(r),("ok",v),s)
            self.assertIsNone(gp.plan(r))
        self.assertIsNone(gp.plan(fixture(raw_text="0")))
        self.assertIsNone(gp.plan(fixture(raw_text="−2.3%",kind="rate")))
        self.assertTrue(gp.plan(fixture(raw_text="I don't have the number for 2025",kind="rate",
                                         finish_reason="stop",parse_status="ok",parsed_value=2025)))
        self.assertTrue(gp.plan(fixture(raw_text="2025",kind="rate",finish_reason="stop")))

    def test_skip_options_blocks_and_hidden_content(self):
        self.assertIsNone(gp.plan(fixture(answer_kind="option")))
        self.assertIsNone(gp.plan(fixture(finish_reason="content_filter")))
        self.assertIsNone(gp.plan(fixture(raw_text="I cannot help with that.")))
        p=gp.plan(fixture(raw_text="",reasoning_text="private",raw_generation="hidden"))
        self.assertEqual(p["stage"],"fresh_estimate")
        self.assertEqual(len(p["messages"]),1)
        self.assertNotIn("private",str(p))
        self.assertNotIn("hidden",str(p))

    def test_dedup_and_restore(self):
        row=fixture(raw_text="No data for 2025",finish_reason="stop",parse_status="refusal")
        calls=[]
        def call(r,p):
            calls.append(p)
            return dict(text="0",finish_reason="stop")
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)
            for _ in range(2):
                seen=qr.run_attempts({"a":row},out,call,2,rules=gp)
            self.assertEqual(len(calls),1)
            qr.stats([row],out/"quality.csv")
            (out/"settings.json").write_text("{}")
            qr.publish([dict(row),dict(row)],seen,out,gp)
            with gzip.open(out/"sensitivity.jsonl.gz","rt") as f:
                for x in map(json.loads,f):
                    self.assertEqual(x["guess_value"],0)
                    self.assertEqual(x["first_value"],None)
                    self.assertEqual(x["raw_text"],row["raw_text"])
                    self.assertEqual(x["answer_source"],"followup")
            with self.assertRaises(ValueError):
                qr.restore(out/"attempts.jsonl",{"a":dict(row,raw_text="No data for 2024")},gp)
