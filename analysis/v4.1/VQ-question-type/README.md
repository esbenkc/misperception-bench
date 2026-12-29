# VQ: The edge over the public shrinks on second-order beliefs

**Claim.** Models outperform the public by a greater margin on statistical facts than on second-order beliefs.

**How we test.** For each type, we compute the model's edge as `median(|plain - T|) / median(|H - T|)` and subtract the statistical edge from the second-order edge.

**Caveat.** Factual knowledge has no plain prompt, so it is not in this test. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
