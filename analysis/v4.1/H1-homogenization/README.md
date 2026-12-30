# H1: Models flatten differences between countries

**Claim.** The homogenization hypothesis claims that across countries, model answers vary less than people’s answers do.

**How we test.** For each question asked in 5+ countries, compute the variance of the model's people answers across countries, divide by the variance of `H`, and take the median over questions. Values under 1 mean the model is flatter than people.

**Caveat.** Scale matters: in points the ratios move toward 1. Low-resource countries are not tested, because there is no agreed list. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
