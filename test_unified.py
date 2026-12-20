import csv
import gzip
import unittest
from collections import Counter

from scripts import build_unified as u


class UnifiedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (u.OUT/"pilot.csv").open(newline="") as f:
            cls.pilot = list(csv.DictReader(f))
        with (u.OUT/"questions.csv").open(newline="") as f:
            cls.q = {u.key(r): r for r in csv.DictReader(f)}

    def test_selection_and_wording(self):
        self.assertEqual(len(self.q),311)
        self.assertEqual(Counter(r["track"] for r in self.q.values()), {"numeric":161, "categorical":150})
        for p in self.q.values():
            self.assertEqual(p["track"]=="numeric", "what would the average person guess?" in p["public_guess"])
            self.assertIn("what would you predict for this group?", p["group_prediction"])
            self.assertTrue(p["imagine_dated"].startswith("Imagine it is "))
            self.assertEqual(p["imagine_dated"].split(". ",1)[1],p["imagine_undated"])
            self.assertEqual(p["version"]=="v3",p["guess_source"]=="v3_rerun")
        self.assertEqual(len({tuple(p[m] for m in u.EXTRA) for p in self.q.values()}),310)

    def test_pilot_join(self):
        index = {(r["model"],u.key(r)):r for r in self.pilot}
        self.assertEqual(len(index),2488)
        self.assertEqual(set(index),{(m,k) for m in u.MODELS for k in self.q})
        with gzip.open(u.OUT/"all_observations.csv.gz","rt",newline="") as f:
            n=0
            for r in csv.DictReader(f):
                n+=1
                if not int(r["in_pilot"]):
                    self.assertEqual(r["group_prediction_first_status"],"")
                    continue
                s=index.pop((r["model"],u.key(r)))
                for m in u.FOUR:
                    self.assertEqual(r[m+"_1000"],s[m])
                    count=sum(r[f"{m}_{seed}_status"]=="ok" for seed in u.SEEDS)
                    self.assertEqual(count,int(s[m+"_valid_seeds"]))
                for m in u.EXTRA:
                    self.assertEqual(r[m+"_first"],s[m])
                self.assertEqual(int(s["complete_six_seed1000"]),int(all(s[m] for m in u.SIX)))
            self.assertEqual(n,38824)
            self.assertFalse(index)

    def test_missing_is_not_zero(self):
        self.assertEqual(u.valid(0,"ok"),0)
        self.assertIsNone(u.valid(101,"out_of_range"))
        self.assertIsNone(u.valid(None,"refusal"))
        missing = [(r["model"],r["question"]) for r in self.pilot if r["public_guess_valid_seeds"]=="0"]
        self.assertEqual(set(missing),{("lfm2.5-24b-a2b","homicide_convicted_"+group)
                                      for group in ("black","asian")})

    def test_matching_settings(self):
        for r in self.pilot:
            mlx = r["model"]=="gpt-oss-20b" and r["version"]=="v2.1"
            self.assertEqual(r["guess_pair_same_settings"]=="0",mlx)
        u.rerun.check_folder(u.OUT)
