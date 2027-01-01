# Benchmark

Score 1 is a ranking of 50 models on the shared valid answers: 5,327 units across 480 questions (4,356 v5 and 971 v4.1). Eligibility: all Predict jobs in both versions, valid answers in at least 90% of the 5,864 v5 units.

Score 2: adjusted gap slope, 51 models. Question and unit counts vary by model.

Replay everything locally from `analysis/paper/all-models/` with `bash run_all.sh` (Python 3, NumPy). No model calls are needed.

| Command | Output |
|---|---|
| `python3 all.py noalloc` | `bench-all-noalloc.json` |
| `python3 all.py` | `bench-all.json` |
| `python3 zero.py` | `zero.json` (share of answers that are exactly 0) |
| `python3 write.py` | `fig1-all.json`, `fig2-all.json`, `../data/fig1.json` key `main.bench.all` |
| `python3 rev.py` | `rev.json` (paired other-country mean, paired differences at the top, fixed unit set) |
| `python3 swap.py` | `swap.json` (swap control, Predict prompt only) |
