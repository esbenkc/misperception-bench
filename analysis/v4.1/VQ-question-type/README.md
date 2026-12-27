# VQ: Question type: the edge over the public shrinks on second-order beliefs

**Verdict:** Yes

**Claim.** Models beat the public by more on statistical facts than on second-order beliefs (what others think).

**How we test.** Edge = model median |plain − T| ÷ public median |H − T|, per type. Test: second-order edge minus statistical edge.

**What we found.** 4 of 8 open models and 3 of 3 frontier models lose more of their edge on second-order.

**Caveat.** Factual knowledge has no plain prompt, so it is not in this test. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
