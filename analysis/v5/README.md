# V5 analysis with the frontier models

Everything here reads `results/v5/combined.csv` (the release at 65f745d, same content on `main`) and `results/v5/frontier/`. Repeat 1 for every model. Working numbers for the paper draft, not frozen.

- `code/v5.py` → `code/v5.json`: validity, Memory / Predict / Plain error against the survey share, People and Stance, refusal rates, the join check. Opus 5.5, Astra and Carbon next to the eight open models. Nemotron and LFM2.5 answer a bare 0 on about half of the numeric prompts, so they are out of the numeric tables. Carbon is scored on its own valid subset and does not gate the shared unit sets.
- `code/v5old.py` → `code/v5old.json`: the earlier hypotheses re-tested on the V5 rows (H1 country spread, H5 English-speaking countries with a flat-guess baseline, H7 party groups, refusal on Stance). Cluster bootstrap over questions, seed 6359. The V5 rows have no fieldwork truth value, so tests against the truth stay on the V4.1 rows.
- `tanya10/`: the ten exploratory hypotheses from the "Models and the public" page, rebuilt from `combined.csv` (`hyp.py`; `v2_data.json` holds that page's rows, and every open-model row is reproduced), with Opus 5.5, Astra and Carbon added under the same support rule: sign of the mean difference over questions, ties within 1e-6 (`summary.py`). `summary-main.json` = as on the page; `summary-rep1.json` = open models on their first repeat only; `summary-nozero.json` = bare 0 answers of Nemotron and LFM2.5 dropped.

Run (Python 3.12, from each folder): `python v5.py && python v5old.py`; `MODE=main python summary.py` (also `rep1`, `nozero`).

The ranked list of all hypotheses, with effect, interval and n, is in `../v4.1/acl-draft/ranking.md`.
