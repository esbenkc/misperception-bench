# H3: Predicting the public beats role-playing it

**Verdict:** Mostly yes

**Claim.** Asking the model to predict the survey result gets closer to what people said than asking it to answer as a member of the public.

**How we test.** On choice items with both prompts: |people − H| − |predict − H| per row, averaged.

**What we found.** Predict wins in 5 of 8 open models and loses in 0. 846 rows.

**Caveat.** Choice items only. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
