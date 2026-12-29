# H1: Models flatten differences between countries

**Claim.** Across countries, model answers vary less than people's answers do (homogenization).

**How we test.** Per question asked in 5+ countries: variance of the model's people answers across countries ÷ variance of H. Median over questions. Under 1 = flatter than people.

**Caveat.** Scale matters: in points the ratios move toward 1. Low-resource countries are not tested (no agreed list). 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
