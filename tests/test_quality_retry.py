import gzip
import json
import tempfile
import unittest
from pathlib import Path
from scripts import quality_retry as qr
from scripts.guess_followup import followup


def fixture(**kwargs):
    r=dict(cache_key="a",model_id="bolt",prompt_text="Please estimate a percentage.",kind="share",
           parse_status="truncated",raw_text="We need to",finish_reason="length",parsed_value=None,
           track="numeric",prompt_type="plain",settings=dict(max_tokens=64,seed=1002))
    return dict(r,**kwargs)


class Retry(unittest.TestCase):
    def test_followup_only_after_abstention(self):
        row=fixture()
        turns=followup(row,"Actual question","UNKNOWN","stop")
        self.assertEqual([m["role"] for m in turns], ["user","assistant","user"])
        self.assertEqual(turns[1]["content"], "UNKNOWN")
        self.assertIn("guess",turns[-1]["content"])
        for reply in ("0","15","I cannot help with that","A",""):
            self.assertIsNone(followup(row,"Actual question",reply,"stop"))
        self.assertIsNone(followup(row,"Actual question","UNKNOWN","length"))
        self.assertIsNone(followup(row,"Actual question","UNKNOWN","content_filter"))

    def test_keep_zero_and_declines(self):
        r=fixture(raw_text="0",parse_status="ok",parsed_value=0,finish_reason="stop")
        self.assertEqual(qr.decision(r),("ok",0))
        self.assertIsNone(qr.plan(r))
        r.update(raw_text="I do not have access to the survey in 2025",kind="rate",parsed_value=2025)
        self.assertEqual(qr.decision(r),("declined",None))
        self.assertIsNone(qr.plan(r))
        self.assertIsNone(qr.plan(dict(r,finish_reason="length")))
        self.assertIsNone(qr.plan(fixture(finish_reason="content_filter")))
        self.assertEqual(qr.classify(r,"≈ ‑2 %","stop"),("ok",-2))
        self.assertEqual(qr.classify(r,"2025","stop"),("review",None))

    def test_option_mapping_and_limits(self):
        r=fixture(answer_kind="option",choices=[["A","Yes","Yes"],["B","No","No"]],
                  option_map={"Yes":"correct","No":"not_correct"},truth_set=["correct"])
        self.assertEqual(qr.classify(r,"B","stop"),("ok","not_correct"))
        self.assertEqual(qr.classify(r,"A","length"),("truncated",None))
        self.assertEqual(qr.classify(r,"Because","stop"),("format",None))
        self.assertIsNone(qr.plan(dict(r,raw_text="B",finish_reason="stop",parse_status="ok")))
        self.assertEqual(qr.plan(r),qr.plan(dict(r,truth_set=["not_correct"])))
        self.assertEqual(qr.classify(fixture(),"110","stop"),("range",None))

    def test_resumable_retries_and_replays(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            r=fixture()
            requests=[]
            def call(row,p):
                requests.append(p)
                return dict(text="I estimate 5" if p["stage"]=="longer" else "25",finish_reason="stop")
            qr.run_attempts({"a":r},out,call,1,limit=1)
            with (out/"attempts.jsonl").open("ab") as f: f.write(b'{"broken"')
            for _ in range(2): seen=qr.run_attempts({"a":r},out,call,1)
            self.assertEqual([p["stage"] for p in requests],["longer","format"])
            self.assertEqual(requests[0]["settings"],dict(seed=1002,max_tokens=256))
            self.assertEqual(requests[0]["prompt_text"],r["prompt_text"])
            self.assertEqual(r["settings"]["max_tokens"],64)
            (out/"settings.json").write_text("{}")
            qr.stats([r],out/"quality.csv")
            qr.publish([dict(r),dict(r)],seen,out)
            with gzip.open(out/"sensitivity.jsonl.gz") as f: result=list(map(json.loads,f))
            self.assertEqual([a["parsed_value"] for a in result],[25,25])
            self.assertEqual(result[0]["original_parse_status"],"truncated")
            self.assertIsNone(qr.plan(r,{"stage":"format","status":"truncated"}))

    def test_one_attempt_and_stop(self):
        for text,finish in (("0","stop"),("I cannot answer","stop")):
            with tempfile.TemporaryDirectory() as d:
                seen=qr.run_attempts({"a":fixture()},Path(d),lambda r,p:dict(text=text,finish_reason=finish),1)
                self.assertEqual(seen["a"]["stage"],"longer")
                self.assertIsNone(qr.plan(fixture(),seen["a"]))

    def test_alerts(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/"quality.csv"
            qr.stats([fixture(raw_text="0",finish_reason="stop",parse_status="ok")]*50,file)
            self.assertIn("frequent zero",file.read_text())
