# Answers of the added models

Draft: fact lines only.

- `answers/<provider>__<model>.jsonl.gz`: one line per job, with the first answer, the answer after the follow-up, validity, cost and usage. 45 models.
- `jobs.json.gz`: the 9,461 jobs (5,834 version 5 Predict, 1,005 version 4.1 Predict, 1,234 plain, 1,388 people), each with its prompt text.
- `models.json`: slug, family, release date as listed by the router, and role.
- Not every model ran every job. `analysis/paper/all-models/bench-all.json` gives the job counts per model and which models are ranked.
- Analysis: `analysis/paper/all-models/`.
