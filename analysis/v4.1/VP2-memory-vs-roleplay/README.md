# VP2: Prompt: naming the survey beats role-play

**Verdict:** Partial

**Claim.** When the prompt names the survey (memory), the answer is closer to what people said than when the model role-plays the public (people).

**How we test.** Paired per row: |people − H| − |memory − H|.

**What we found.** Memory wins for 2 of 8 open models and Astra 6.3, Gemini 4 Argon; it loses for none.

**Caveat.** If memory wins, part of the "simulation" is recall of the published survey. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
