# H5: Models recall survey results better for English-speaking countries

**Claim.** Models err less for the US, UK, Canada, Australia, New Zealand and Ireland than for other countries on the same question. On v5 the memory prompt carries the result. Not a claim about accuracy in general.

**How we test.** Within a question: mean |plain − T| in those six countries minus elsewhere.

**Caveat.** On v4.1 only 20 question units span both groups; v5 has 138 questions and carries the result. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
