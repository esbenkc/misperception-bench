# VQ: Question type: the edge over the public shrinks on second-order beliefs

**Claim.** Models beat the public by more on statistical facts than on second-order beliefs (what others think).

**How we test.** Edge = model median |plain − T| ÷ public median |H − T|, per type. Test: second-order edge minus statistical edge.

**Caveat.** Factual knowledge has no plain prompt, so it is not in this test. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
