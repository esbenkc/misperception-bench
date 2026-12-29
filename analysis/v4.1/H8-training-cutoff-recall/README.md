# H8: Recall helps more for older surveys

**Claim.** Models that remember published surveys should benefit more from the memory prompt for surveys that were fielded before their training cutoff.

**How we test.** We test this hypothesis by measuring memory gain, defined as `|people − H| − |memory − H|`. We compare surveys fielded by 2023 with surveys fielded in 2025-26, as a proxy for after the cutoff.

**Caveat.** Recent surveys are only 4 studies, mostly KCL 2026, so year and study are confounded. Real cutoffs are not public. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
