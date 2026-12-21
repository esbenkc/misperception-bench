"""Offline tests for the hosted v2.1 queue."""
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from scripts import hosted as h


class HostedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = h.grid()

    def test_count_and_request(self):
        self.assertEqual(sum(len(j[3]) for j in self.jobs),107385)
        self.assertEqual(sum(len(j[2]) for j in self.jobs),161340)
        for slug, _, _, unique, test in self.jobs:
            self.assertEqual(len(test), 8)
            c = unique[test[0]]
            with patch.object(h.providers.urllib.request, "urlopen") as api:
                api.return_value.__enter__.return_value.read.return_value = json.dumps({
                    "model": slug, "usage": {"cost": 0.00003},
                    "choices": [{"message": {"content": "5"}, "finish_reason": "stop"}]
                }).encode()
                response = h.query(c, "offline")
                body = json.loads(api.call_args.args[0].data)
                self.assertEqual(body["model"],slug)
                self.assertNotIn("include_reasoning",body)
                self.assertTrue(body["reasoning"]["exclude"])
                self.assertEqual(h.cost(response),0.00003)
                self.assertEqual(h.scored(c, dict(response, finish_reason="length"))["parse_status"], "truncated")

    def test_checkpoint_and_publish(self):
        subset = []
        for slug, t, _, unique, sample in self.jobs:
            targets = {k:unique[k] for k in sample}
            subset.append((slug,t,list(targets.values())+[targets[sample[0]]],targets,sample))
        def fake(c, key):
            return {"served_model":c["model"]["slug"], "usage":{"cost_usd":.0001},
                    "text":"A" if h.run.answer_kind(c)=="option" else "3", "ts":"dummy", "when":0}
        with tempfile.TemporaryDirectory() as tmp, patch.object(h,"OUT",Path(tmp)), \
             patch.object(h,"TRACKS",{"numeric":(9,8),"categorical":(9,8)}), \
             patch.object(h,"query",side_effect=fake) as call, patch.object(h,"log"):
            h.execute(subset,"offline")
            self.assertEqual(call.call_count,48)
            with (h.OUT/"answers.checkpoint").open("ab") as f:
                f.write(b'["partial')
            h.execute(subset,"offline")
            self.assertEqual(call.call_count,48)
            with gzip.open(h.OUT/"results.jsonl.gz") as f:
                rows = list(map(json.loads,f))
            self.assertEqual(len(rows),54)
            self.assertAlmostEqual(sum(r["billed_cost_usd"] for r in rows),.0048)
            self.assertTrue((h.OUT/"SHA256SUMS").exists())

    def test_prior_limits_and_inflight_drain(self):
        slug, track, _, unique, sample = self.jobs[0]
        targets = {k: unique[k] for k in sample}
        subset = [(slug, track, list(targets.values()), targets, sample)]
        def fake(c, key):
            if c["key"] == sample[0]:
                h.time.sleep(.13)
                raise ValueError("test provider failure")
            return {"served_model":slug, "usage":{"cost_usd":.0001}, "text":"4", "ts":"dummy", "when":0}
        with tempfile.TemporaryDirectory() as tmp, patch.object(h,"OUT",Path(tmp)), \
             patch.object(h,"TRACKS",{track:(8,8)}), patch.object(h,"SLUGS",[slug]), \
             patch.object(h,"query",side_effect=fake) as call, patch.object(h,"log"):
            with self.assertRaisesRegex(RuntimeError,"cost stop"):
                h.execute(subset,"offline",[(0,5.0)])
            self.assertEqual(call.call_count,0)
            with self.assertRaisesRegex(RuntimeError,"provider"):
                h.execute(subset,"offline")
            saved = h.restore(h.OUT/"answers.checkpoint",targets)
            self.assertGreater(len(saved),0)
            self.assertEqual(len(saved),call.call_count-1)
            self.assertNotIn(sample[0],saved)
