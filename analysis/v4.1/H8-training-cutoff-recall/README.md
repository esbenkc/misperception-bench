# H8: Training cutoff: recall helps more for older surveys

**Verdict:** Lead

**Claim.** If models remember published surveys, naming the survey (memory prompt) should help more for surveys fielded before their training cutoff.

**How we test.** Memory gain = |people − H| − |memory − H|. Compare surveys fielded by 2023 with 2025-26 (a proxy for after cutoff).

**What we found.** The gain is larger for older surveys in GLM, DeepSeek, SEA-LION, Nemotron, Astra 6.3, Gemini 4 Argon; no model shows the reverse.

**Caveat.** Recent surveys are only 4 studies, mostly KCL 2026, so year and study are confounded. Real cutoffs are not public. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
