# VP2: Prompt: naming the survey beats role-play

**Claim.** When the prompt names the survey (memory), the answer is closer to what people said than when the model role-plays the public (people).

**How we test.** Paired per row: |people − H| − |memory − H|.

**Caveat.** If memory wins, part of the "simulation" is recall of the published survey. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
