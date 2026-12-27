# VC: Country: models misjudge the countries the public misjudges

**Verdict:** Lead

**Claim.** The countries where the public is most wrong are also the ones where models are most wrong.

**How we test.** Country effect = mean of (error − the question's mean error) per country, for models and for the public; correlation across countries.

**What we found.** All 7 open models with data correlate positively (0.07 to 0.69); no interval excludes 0.

**Caveat.** Only 19 questions span 3+ countries. Frontier: not enough yet. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
