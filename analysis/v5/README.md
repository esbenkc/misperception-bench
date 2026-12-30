# V5 analysis with the frontier models

Everything here reads `results/v5/combined.csv` (the release at `65f745d`, same content on `main`) and `results/v5/frontier/`. Repeat 1 for every model. These are working numbers for the paper draft, not frozen.

- `code/v5.py` writes `code/v5.json`: validity, Memory, Predict and Plain error against the survey share, People and Stance, the share of Stance prompts with no answer letter, and the join check. Opus 5.5, Astra, Carbon and Argon are reported next to the eight open models. Nemotron and LFM2.5 answer a bare `0` on about half of the numeric prompts, so they are out of the numeric tables. Carbon is scored on its own valid subset and does not limit the shared unit sets. Argon is also scored on its own block and does not limit the shared unit sets. Argon has no full Stance run, so its Stance numbers come only from the random sample of 400.
- `code/v5old.py` writes `code/v5old.json`: the earlier hypotheses tested again on the V5 rows. H1 country spread, H5 English-speaking countries with a flat-guess baseline, H7 party groups, no answer letter on Stance. Cluster bootstrap over questions, seed 6359. The V5 rows have no fieldwork truth value, so tests against the truth stay on the V4.1 rows.
- `tanya10/`: Tanya's ten exploratory hypotheses from the "Models and the public" page, rebuilt from `combined.csv` (`hyp.py`). `v2_data.json` holds that page's rows, and every open-model row is reproduced. Opus 5.5, Astra, Carbon and Argon are added under the same support rule: the sign of the mean difference over questions, ties within 1e-6 (`summary.py`). Argon has no row on T5 and T6, the two Stance tests. `summary-main.json` is as on the page; `summary-rep1.json` uses the open models' first repeat only; `summary-nozero.json` drops the bare 0 answers of Nemotron and LFM2.5.
- `code/page.py` builds `../v4.1/code/v5.html` and `../v4.1/code/out/v5.html` from `code/v5.json` and `code/words-argon.json`. Run `python page.py` in `analysis/v5/code`.

Run (Python 3.12, from each folder): `python v5.py && python v5old.py`; `MODE=main python summary.py` (also `rep1`, `nozero`).

The ranked list of all hypotheses, with effect, interval and n, is in `../v4.1/acl-draft/ranking.md`.
