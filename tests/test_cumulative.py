"""Offline regression checks for cumulative releases and extended option letters."""
import gzip
import hashlib
import json
from pathlib import Path
import unittest

import parse
import run
import v2data


class CumulativeTracks(unittest.TestCase):
    def test_grid_and_templates(self):
        for track, first, second in [("numeric", 280, 958), ("categorical", 972, 479)]:
            rendered = []
            for version in ["v2", "v2.1"]:
                rows, templates, meta = run.cumulative_track(version, track)
                self.assertEqual(sum(p["origin_version"] == "v1" for p in rows), first)
                self.assertEqual(len(rows), first + second)
                self.assertEqual(len({(p["item_id"], p["country_iso3"], p["wave"]) for p in rows}), len(rows))
                rendered.append([run.render_any(templates, pt, p, meta)[0] for p in rows for pt in run.PROMPT_TYPES])
                if track == "categorical":
                    wrong = sum(not set(p["truth_set"]) <= set(p["options"]) for p in rows
                                if p["source_id"] == "oecd_infe_2023")
                    self.assertEqual(wrong, 117 if version == "v2" else 0)
            self.assertEqual(rendered[0], rendered[1])

    def test_release_archives(self):
        for version in ("v2", "v2.1"):
            folder = Path(run.ROOT) / "results/v3/raw_runs/cumulative" / version
            spec = json.loads((folder / "manifest.json").read_text())
            for f, digest in spec["sha256"].items():
                self.assertEqual(hashlib.sha256((folder / f).read_bytes()).hexdigest(), digest)
            counts = {"numeric": 0, "categorical": 0, "excluded": 0}
            with gzip.open(folder / "results.jsonl.gz") as stream:
                for row in map(json.loads, stream):
                    self.assertEqual(row["analysis_included"], row["origin_version"] != "v0")
                    self.assertEqual(row["benchmark_version"], version)
                    counts[row["track"] if row["analysis_included"] else "excluded"] += 1
            self.assertEqual(counts, {"numeric": 74280, "categorical": 87060, "excluded": 5400})

    def test_extended_choice_letters(self):
        choices = [(letter, str(i), str(i)) for i, letter in enumerate(v2data.LETTERS)]
        for letter, answer, _ in choices:
            self.assertEqual(parse.parse_option(letter, choices)[:2], (answer, "ok"))
        self.assertEqual(parse.parse_option("I don't know", choices)[0], None)
        self.assertEqual(parse.parse_option("J", choices[:8])[0], None)


if __name__ == "__main__":
    unittest.main()
