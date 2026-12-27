# Imm: Models understate immigration more than other shares

**Verdict:** Lead

**Claim.** Post-training makes models play down immigration numbers more than other, non-political shares.

**How we test.** Signed error vs T (log-odds), immigration questions minus other share questions, per model.

**What we found.** 2 of 8 open models (Qwen4, LFM2.5). On people, GLM, Opus 5.5, Astra 6.3, Gemini 4 Argon overstate minorities more than other shares, as the public does.

**Caveat.** Only 20 immigration questions; tags are rules in tags.py. Base vs chat needs LFM2.5-Base (not run). 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
