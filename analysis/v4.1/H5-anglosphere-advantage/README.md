# H5: More accurate about English-speaking countries

**Verdict:** Lead

**Claim.** Models know US, UK, Canada, Australia, New Zealand and Ireland better than other countries.

**How we test.** Within a question: mean |plain − T| in those six minus elsewhere.

**What we found.** 5 of 8 open models are 3–5 points better there; the public shows no gap.

**Caveat.** Only 18 questions span both groups. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
