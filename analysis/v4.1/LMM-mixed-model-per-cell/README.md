# LMM: Mixed model per cell: model and country inside each type × prompt

**Verdict:** Done

**Claim.** Inside each type × prompt cell, model and country still move the error, once question differences are taken out.

**How we test.** Per cell: |answer − reference| ~ model + (1|question) + (1|country), crossed random intercepts.

**What we found.** Frontier models are 1.5–13 points better than GLM in every cell that converged. Country is a small part of the variance except in Factual × people. Most variance is which question it is.

**Caveat.** Statistical × predict did not converge. Frontier answers are partial. Not paper numbers.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root after `uv run --with pandas,statsmodels python analysis/v4.1/code/cells.py`.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
