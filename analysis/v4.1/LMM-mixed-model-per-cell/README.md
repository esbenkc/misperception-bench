# LMM: Model and country inside each type × prompt cell

**Claim.** The claim is that inside each type × prompt cell, model and country still move the error once question differences are taken out.

**How we test.** Each cell is fit with `|answer − reference| ~ model + (1|question) + (1|country)`, crossed random intercepts for question and country.

**Caveat.** Statistical × predict did not converge; not paper numbers.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root after `uv run --with pandas,statsmodels python analysis/v4.1/code/cells.py`.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
