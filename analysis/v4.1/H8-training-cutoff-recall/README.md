# H8: Training cutoff: recall helps more for older surveys

**Claim.** If models remember published surveys, naming the survey (memory prompt) should help more for surveys fielded before their training cutoff.

**How we test.** Memory gain = |people − H| − |memory − H|. Compare surveys fielded by 2023 with 2025-26 (a proxy for after cutoff).

**Caveat.** Recent surveys are only 4 studies, mostly KCL 2026, so year and study are confounded. Real cutoffs are not public. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
