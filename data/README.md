# Survey inventory

[studies.csv](studies.csv) has one row per study. Geographic counts describe available estimates. The 2022 YouGov study has national results only. Of 45 questions, 44 have a usable reference statistic. The source counts and definition matches apply to those 44. [See the archived source notes](https://github.com/tanya-bas/misperception-bench/tree/archive/data/v2/yougov_2022_group_shares).

For the 10 items sourced only from YouGov’s chart (`t_flag=yougov_stated`), the inventory assigns the study publication year, 2022. The underlying measurement years are unknown. All other items retain their recorded reference years. The year counts include 11 items for 2022, one dated by the source and ten by this convention.

Run `python3 scripts/preview_studies.py --live` from the repository root to open the [live inventory](http://127.0.0.1:8764/). The table checks for updates every two seconds. Without `--live`, the command writes a standalone copy to `data/index.html`.

## Historical sources

The [archived source files](https://github.com/tanya-bas/misperception-bench/tree/c644bb04792a4ed4a0cb74c6ef7b02e2aacca167/data) include the original paired tables, transcription notes, validation checks and candidate studies.

For the existing benchmark use the [v4 inputs and supplement](../results/v4/dataset/README.md) or [pilot CSV](../results/v4/pilot.csv). The [v4 runner](../RUNNING.md) works directly from this release. Changes here leave the frozen benchmark unchanged.

## Reproducing earlier work

Historical tracks and the v4 rebuild read their source tables from local Git history at `7c45e6b`. That commit has the same survey files as the archive. The loader extracts the required tables to a temporary directory and removes them on exit. Use a full Git clone for these commands.

For the original extraction scripts, survey-specific instructions and validation workflows, use the [archive branch](https://github.com/tanya-bas/misperception-bench/tree/archive) in a separate checkout.
