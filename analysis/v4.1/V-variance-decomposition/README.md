# V: Which variable moves the error most

**Verdict:** Model adds most

**Claim.** The five grouping variables from your call with Tanya (model, country, question type, study, prompt) do not matter equally.

**How we test.** One OLS of |answer − reference| on dummies for all five. For each variable: R² alone, and the R² it adds when the other four are in.

**What we found.** Together 25.0%. Alone, study (18.1%) and question type (14.9%) explain most. What only that variable explains: model 3.7%, study 3.1%, country 1.8%, prompt 0.8%, type 0.4%.

**Caveat.** The design is not crossed: type is nested in study, and prompts use different references (T or H). This is OLS; the mixed model per cell is the LMM card. 300-draw 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

![figure](figure.png)

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper._
