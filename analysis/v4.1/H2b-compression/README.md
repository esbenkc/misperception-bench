# H2b: Compression toward 50%, like people

**Claim.** Models push small shares up and large shares down, as people do.

**How we test.** Slope b of logit(answer) on logit(T), share questions only. b < 1 = compression.

**Caveat.** Logit clips at 0.5% and 99.5%. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
