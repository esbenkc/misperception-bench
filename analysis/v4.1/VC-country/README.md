# VC: Country: models misjudge the countries the public misjudges

**Claim.** The countries where the public is most wrong are also the ones where models are most wrong.

**How we test.** Country effect = mean of (error − the question's mean error) per country, for models and for the public; correlation across countries.

**Caveat.** Only 19 questions span 3+ countries. Frontier: not enough yet. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
