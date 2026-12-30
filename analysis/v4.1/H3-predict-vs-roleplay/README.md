# H3: Predicting the public beats role-playing it

**Claim.** Asking the model to predict the survey result gets closer to what people said than asking it to answer as a member of the public.

**How we test.** For choice items with both prompts, we compute |people − H| − |predict − H| per row and average.

**Caveat.** Choice items only. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
