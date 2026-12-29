# VP2: Naming the survey beats role-play

**Claim.** When the prompt names the survey, the answer is closer to what people said than when the model role-plays the public.

**How we test.** Tests whether `|people − H| − |memory − H|` is positive.

**Caveat.** If memory wins, part of the "simulation" is recall of the published survey. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
