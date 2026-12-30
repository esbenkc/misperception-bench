# v4.1 hypotheses

> **Status 2026-12-29.**
>
> All four frontier runs are complete: Opus 5.5, Astra, Gemini 4 Argon, Gemini 4 Carbon, five repeats each on the V4 prompts.
>
> `code/`, `code/out/`, `acl-draft/` and the `result.json` in each folder are rebuilt on the current data. The verdicts are in [`acl-draft/ranking.md`](acl-draft/ranking.md).
>
> Rule: the interval excludes 0 (1 for slopes) with equal repeats, then relative effect size. Tests against the truth value use the 4,014 V4.1 rows only. The V5 re-tests are in [`../v5/`](../v5/).

One folder per hypothesis. Each folder has `README.md` (claim, test, caveat) and `result.json` (the numbers, taken from `code/out/data.json`).
The code that computes all of them is in [`code/`](code/): `build.py` plus `iv.py` and `nh.py`; `tags.py` holds the topic tags; `cells.py` fits the mixed model per cell. `code/out/index.html` is the full interactive hypothesis sheet. `acl-draft/run.sh` rebuilds the sheet data, the draft tables and Figure 1. `acl-draft/rank.py` writes the `main.*` blocks, and `fig2-stance.py` draws Figure 2.

| Folder | Hypothesis |
|---|---|
| [H1](H1-homogenization/) | Models flatten differences between countries |
| [H2a](H2a-inherits-public-error/) | Model errors correlate with public errors |
| [H2b](H2b-compression/) | Compression toward 50%, like people |
| [H3](H3-predict-vs-roleplay/) | Predicting the public beats role-playing it |
| [H4](H4-roleplay-caricature/) | Role-play exaggerates the public's error |
| [H5](H5-anglosphere-advantage/) | Models recall survey results better for English-speaking countries |
| [H6](H6-us-default/) | Models answer other countries with the US number |
| [H7](H7-partisan-roleplay/) | Partisan role-play: models get the party gaps right |
| [H8](H8-training-cutoff-recall/) | Training cutoff: recall helps more for older surveys |
| [Imm](Imm-immigration-understatement/) | Models understate immigration more than other shares |
| [V](V-variance-decomposition/) | Which variable moves the error most |
| [VM](VM-model-size/) | Model: bigger models err less |
| [VC](VC-country/) | Country: models misjudge the countries the public misjudges |
| [VQ](VQ-question-type/) | Question type: the edge over the public shrinks on second-order beliefs |
| [VS](VS-study/) | Study: some surveys are hard beyond their type |
| [VP1](VP1-official-statistics-prompt/) | Prompt: asking for official statistics helps |
| [VP2](VP2-memory-vs-roleplay/) | Prompt: naming the survey beats role-play |
| [LMM](LMM-mixed-model-per-cell/) | Mixed model per cell: model and country inside each type × prompt |

H1 to H3 come from the pre-registration in the README. H4 to H8, Imm and the V cards are exploratory.

All numbers use repeat 1 unless a card says otherwise.

Climate records and band rows are excluded. Nemotron's bare `0` answers are removed; the count is in `acl-draft/analysis-v41.json`, `meta.nemotron_bare0_dropped`; the cause is not confirmed.

Intervals: 95% cluster bootstrap over questions, with shared draws for all models. Nothing here is frozen for the paper.
