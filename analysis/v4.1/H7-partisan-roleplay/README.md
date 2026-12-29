# H7: Partisan role-play gets the party gaps right

**Claim.** Models reproduce the real differences between parties, or exaggerate them.

**How we test.** KCL 2026, 30 questions × 5 parties, people prompt. Per question, each party's deviation from the 5-party mean, model vs public. Slope through 0; 1 = right size, under 1 = flattened, over 1 = caricature.

**Caveat.** One survey, one country, 2026 fieldwork (after any cutoff). 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
