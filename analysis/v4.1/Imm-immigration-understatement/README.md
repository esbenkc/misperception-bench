# Imm: Models understate immigration more than other shares

**Claim.** Post-training makes models play down immigration numbers more than other, non-political shares.

**How we test.** Signed error vs T (log-odds), immigration questions minus other share questions, per model.

**Caveat.** Immigration is only 20 questions. Tags are rules in `tags.py`. Base vs chat needs LFM2.5-Base, which is not run. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
