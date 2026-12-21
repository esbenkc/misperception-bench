# Survey sources

[questions.csv](questions.csv) is the new inventory. Each row records a survey question for a population. The first 44 rows cover the January 2022 YouGov / U.S. News national surveys. The human wording combines the published stem with each chart label. The percentages use the 0–100 scale. The reference statistic comes from the archived benchmark, and `definition_match` records how well its definition fits the question.

To view the table, run `python3 scripts/preview_questions.py --live` from the repository root and open [the live preview](http://127.0.0.1:8764/). It checks the CSV every two seconds. Without `--live`, the command saves a standalone copy at `data/index.html`.

## Historical sources

The [archived source files](https://github.com/tanya-bas/misperception-bench/tree/c644bb04792a4ed4a0cb74c6ef7b02e2aacca167/data) include the original paired tables, transcription notes, validation checks and candidate studies.

For the existing benchmark use the [v4 inputs and supplement](../results/v4/dataset/README.md) or [pilot CSV](../results/v4/pilot.csv). The [v4 runner](../RUNNING.md) works directly from this release. Changes here leave the frozen benchmark unchanged.

## Reproducing earlier work

Historical tracks and the v4 rebuild read their source tables from local Git history at `7c45e6b`. That commit has the same survey files as the archive. The loader extracts the required tables to a temporary directory and removes them on exit. Use a full Git clone for these commands.

For the original extraction scripts, survey-specific instructions and validation workflows, use the [archive branch](https://github.com/tanya-bas/misperception-bench/tree/archive) in a separate checkout.
