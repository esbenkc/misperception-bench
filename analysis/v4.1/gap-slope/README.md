# Gap slope (exploratory)

- Gap is the people answer minus the plain answer. The gap slope is the OLS slope of the gap on the public error.
- Data: v4.1, set A. Bootstrap: 1,000 draws over questions. These are the same draws as in `../code/build.py`.
- Adjusted: a cubic in T per question type is removed from both sides. The cubic is refitted in each bootstrap draw.
- Not preregistered: computed after the review. Results are exploratory.
- Multiple tests: `table-qtype.md` holds 24 adjusted intervals (12 models × 2 question types). There is no correction for multiple tests, and the split per question type is not a result on its own.
- `gapslope.py` writes every json file and table in this folder. `run_all.sh` runs all steps. A full run takes about 6 minutes.

| File | Content |
|---|---|
| `gap.json` | raw slope and direction share, repeat 1 |
| `gap-adj.json` | raw, cubic-adjusted and linear-adjusted slope, repeat 1 |
| `gap-rep1.json` to `gap-rep5.json`, `table.md` | adjusted slope on each repeat; frontier models also on rows where both answers have five real samples |
| `gap-sub-rep1.json` to `gap-sub-rep5.json`, `table-sub.md` | all models on those rows (1,253 rows, 98 of 135 questions) |
| `gap-qtype.json`, `table-qtype.md` | raw and adjusted slope per question type, repeat 1 |
| `q37.json` | studies and question types of the 37 questions outside those rows |
