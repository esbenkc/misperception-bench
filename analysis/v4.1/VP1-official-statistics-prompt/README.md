# VP1: Prompt: asking for official statistics helps

**Verdict:** No

**Claim.** Framing the question as "according to official statistics" moves answers toward T.

**How we test.** Paired per row: |plain − T| − |official − T|.

**What we found.** 0 of 8 open models improve; 2 get worse. Frontier ≈ 0.

**Caveat.** 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
