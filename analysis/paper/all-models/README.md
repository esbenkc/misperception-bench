# All-models run (exploratory)

Draft: fact lines only.

- Score 1 and Score 2 for the 12 models of the first run plus the added models in `results/all-models/answers/`.
- Exploratory. One sample per model. No model calls are made by these scripts.
- Ranked on Score 1: 50 models. Rule: all version 5 and version 4.1 Predict jobs run, and a valid answer on at least 90% of the 5,864 version 5 units.
- Common unit set: 5,327 units from 480 questions (4,356 version 5 units, 971 version 4.1 units). A unit counts only when every ranked model gave a valid answer.
- Score 2 (adjusted gap slope): 51 models. Rows and questions differ per model (`n_gap`, `n_q`).
- The scripts write only inside this folder, plus the key `main.bench.all` in `../data/fig1.json`.

| Command | Output |
|---|---|
| `python3 all.py noalloc` | `bench-all-noalloc.json` |
| `python3 all.py` | `bench-all.json` |
| `python3 zero.py` | `zero.json` (share of answers that are exactly 0) |
| `python3 write.py` | `fig1-all.json`, `fig2-all.json`, `../data/fig1.json` key `main.bench.all` |
| `python3 rev.py` | `rev.json` (paired other-country mean, paired differences at the top, fixed unit set) |
| `python3 swap.py` | `swap.json` (swap control, Predict prompt only) |

`./run_all.sh` runs all six in order (about 6 minutes). It needs numpy, for example `uv run --no-project --with numpy ./run_all.sh`.
The loader depends on `../score1/bench.py`, `analysis/v4.1/code/build.py`, `scripts/run_v41.py` and `scripts/v5/`.
