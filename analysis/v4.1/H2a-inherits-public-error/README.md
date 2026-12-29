# H2a: Models repeat the public's error

**Claim.** Where the public is wrong, models are wrong in the same direction.

**How we test.** λ = OLS slope of (plain − T) on (H − T). 0 = ignores the public's error; 1 = copies it.

**Caveat.** Frontier rows are partial and may be the easy ones; check when the run ends. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
