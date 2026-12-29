# V: Which variable moves the error most

**Claim.** The five grouping variables from your call with Tanya (model, country, question type, study, prompt) do not matter equally.

**How we test.** One OLS of |answer − reference| on dummies for all five. For each variable: R² alone, and the R² it adds when the other four are in.

**Caveat.** The design is not crossed: type is nested in study, and prompts use different references (T or H). This is OLS; the mixed model per cell is the LMM card. 300-draw 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
