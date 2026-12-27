# VS: Study: some surveys are hard beyond their type

**Verdict:** Yes

**Claim.** The survey itself (its wording, year, topic) changes the error, beyond model, prompt, type and country.

**How we test.** Drop-one ΔR² for study; per-study mean residual from the model without study.

**What we found.** Study adds 3.1% [1.9%, 5.6%]. Hardest: gapminder_refugee_2023_report +9.3, oecd_infe +3.7. Easiest: eb522_volume_a -5.4, annenberg_civics -5.2.

**Caveat.** A study effect can hide answer format or year; there is no year column yet. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
