# H7: Partisan role-play: models get the party gaps right

**Verdict:** No: they shrink them

**Claim.** Asked to answer as a Conservative, Labour, Lib Dem, Reform or Green supporter, models reproduce the real differences between parties (or exaggerate them).

**How we test.** KCL 2026, 30 questions × 5 parties, people prompt. Per question, each party's deviation from the 5-party mean, model vs public; slope through 0. 1 = right size, under 1 = flattened, over 1 = caricature.

**What we found.** 10 of 11 models sit below 1. Gemini comes closest (0.92); gpt-oss-120B and SEA-LION show almost no party signal. Frontier models get the direction right (r ≈ 0.85). So parties are homogenized even though countries are not (H1).

**Caveat.** One survey, one country, 2026 fieldwork (after any cutoff). 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
