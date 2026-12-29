# H2b: Compression toward 50%, like people

**Claim.** The models push small shares up and large shares down, as people do.

**How we test.** The test is the slope `b` of `logit(answer)` on `logit(T)`, computed on the share questions only. `b < 1` is compression.

**Caveat.** The logit clips at 0.5% and 99.5%. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
