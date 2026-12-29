# Gap slope (exploratory)

Draft: fact lines only.

- Gap = people answer minus plain answer. Public error = H minus T. Gap slope = OLS slope of the gap on the public error.
- Data: v4.1, set A. Bootstrap: 1,000 draws over questions, the draws of `../code/build.py`.
- Adjusted: a cubic in T per question type is removed from both sides, refitted in each draw.
- Not preregistered. Computed after the review.
- `gapslope.py` writes every json file and table here; `run_all.sh` runs all steps (about 6 minutes).

| File | Content |
|---|---|
| `gap.json` | raw slope and direction share, repeat 1 |
| `gap-adj.json` | raw, cubic-adjusted and linear-adjusted slope, repeat 1 |
| `gap-rep1.json` to `gap-rep5.json`, `table.md` | adjusted slope on each repeat; frontier models also on rows where both answers have five real samples |
| `gap-sub-rep1.json` to `gap-sub-rep5.json`, `table-sub.md` | all models on those rows (1,253 rows, 98 of 135 questions) |
| `gap-qtype.json`, `table-qtype.md` | raw and adjusted slope per question type, repeat 1 |
| `q37.json` | studies and question types of the 37 questions outside those rows |
