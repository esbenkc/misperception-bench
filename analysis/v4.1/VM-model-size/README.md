# VM: Model: bigger models err less

**Claim.** Error falls with model size: frontier < large open (API) < small local.

**How we test.** Model coefficients from the same OLS (controls: prompt, type, study, country), centred on the mean of the 8 open models.

**Caveat.** Frontier models have ~15% of their answers; the effect may shrink when the run ends. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
