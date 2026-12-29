# H2a: Models repeat the public's error

**Claim.** Where the public is wrong, models are wrong in the same direction.

**How we test.** We measure `λ` as the OLS slope of `plain − T` on `H − T`: `0` ignores the public's error, `1` copies it.

**Caveat.** Nemotron rests on 682 of 1,438 rows (bare "0" answers removed); Carbon rests on 1,245 of 1,438 rows. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
