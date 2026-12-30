# H2a: Model errors correlate with public errors

**Claim.** Models tend to err in the same direction as the public. This is mostly explained by the true value and the question type, and does not show that models inherit the public's bias.

**How we test.** We measure `λ` as the OLS slope of `plain − T` on `H − T`: `0` means the model’s error has no relation to the public’s error, `1` means it moves one for one with it.

**Caveat.** Nemotron rests on 682 of 1,438 rows (bare "0" answers removed); Carbon rests on 1,245 of 1,438 rows. After removing what the true value and the question type predict from both errors (a cubic in T per question type, refitted in each of the 1,000 bootstrap draws), λ is 0.05 to 0.42, positive for 12 of 12 models, and its interval excludes 0 for 3 of 12 (Qwen4, gpt-oss-120B, Gemini 4 Carbon). So most of the raw λ follows a shared pattern of error against T. Code and numbers in `adjusted/`. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
