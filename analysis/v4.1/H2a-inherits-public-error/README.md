# H2a: Models repeat the public's error

**Verdict:** Yes, open models

**Claim.** Where the public is wrong, models are wrong in the same direction.

**How we test.** λ = OLS slope of (plain − T) on (H − T). 0 = ignores the public's error; 1 = copies it.

**What we found.** 8 of 8 open models repeat part of the error; frontier models sit near 0 with ~1 point error.

**Caveat.** Frontier rows are partial and may be the easy ones; check when the run ends. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
