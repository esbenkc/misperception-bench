# VM: Model: bigger models err less

**Verdict:** Yes

**Claim.** Error falls with model size: frontier < large open (API) < small local.

**How we test.** Model coefficients from the same OLS (controls: prompt, type, study, country), centred on the mean of the 8 open models.

**What we found.** Frontier -9.8 [-12.9, -7.1], API -2.0, local +1.2. The order holds and the intervals do not overlap.

**Caveat.** Frontier models have ~15% of their answers; the effect may shrink when the run ends. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
