# H2b: Compression toward 50%, like people

**Verdict:** Partial

**Claim.** Models push small shares up and large shares down, as people do.

**How we test.** Slope b of logit(answer) on logit(T), share questions only. b < 1 = compression.

**What we found.** People b = 0.44. 8 of 8 open models compress, but less than people. Frontier ≈ 1.

**Caveat.** Logit clips at 0.5% and 99.5%. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
