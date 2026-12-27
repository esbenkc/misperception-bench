# v4.1 hypotheses

> **Status 2026-12-27 12:35 PST.** `code/` and `code/out/` are rebuilt on e93bf9d with 12 models (Opus 5.5 and Astra complete, Gemini 4 Carbon complete with 87% parsed answers, Gemini 4 Argon partial). The `README.md`, `figure.png` and `result.json` inside each hypothesis folder are still the first version (6b5e20b, partial frontier data). For current numbers open `code/out/index.html` or `acl-draft/`.

One folder per hypothesis. Each has `README.md` (claim, test, finding, caveat), `figure.png` and `result.json`.
The code that computes all of them is in [`code/`](code/) (`build.py` plus `iv.py` and `nh.py`; `tags.py` holds the topic tags; `cells.py` fits the per-cell mixed model). `code/out/index.html` is the full interactive hypothesis sheet.

| Folder | Hypothesis | Verdict |
|---|---|---|
| [H1](H1-homogenization/) | Models flatten differences between countries | No |
| [H2a](H2a-inherits-public-error/) | Models repeat the public's error | Yes, open models |
| [H2b](H2b-compression/) | Compression toward 50%, like people | Partial |
| [H3](H3-predict-vs-roleplay/) | Predicting the public beats role-playing it | Mostly yes |
| [H4](H4-roleplay-caricature/) | Role-play exaggerates the public's error | No |
| [H5](H5-anglosphere-advantage/) | More accurate about English-speaking countries | Lead |
| [H6](H6-us-default/) | Models answer other countries with the US number | No |
| [H7](H7-partisan-roleplay/) | Partisan role-play: models get the party gaps right | No: they shrink them |
| [H8](H8-training-cutoff-recall/) | Training cutoff: recall helps more for older surveys | Lead |
| [Imm](Imm-immigration-understatement/) | Models understate immigration more than other shares | Lead |
| [V](V-variance-decomposition/) | Which variable moves the error most | Model adds most |
| [VM](VM-model-size/) | Model: bigger models err less | Yes |
| [VC](VC-country/) | Country: models misjudge the countries the public misjudges | Lead |
| [VQ](VQ-question-type/) | Question type: the edge over the public shrinks on second-order beliefs | Yes |
| [VS](VS-study/) | Study: some surveys are hard beyond their type | Yes |
| [VP1](VP1-official-statistics-prompt/) | Prompt: asking for official statistics helps | No |
| [VP2](VP2-memory-vs-roleplay/) | Prompt: naming the survey beats role-play | Partial |
| [LMM](LMM-mixed-model-per-cell/) | Mixed model per cell: model and country inside each type × prompt | Done |

H1-H3 come from the pre-registration in the README. H4-H8, Imm and the V* cards (one per grouping variable: model, country, question type, study, prompt) are new and exploratory.

All numbers: repeat 1, v4.1 at commit 6b5e20b (the approved rerun in `results/v4.1/approved/`, e93bf9d, is not used yet), climate records and the 95 held review records excluded, Nemotron's bare `0` answers removed (5,035 answers; the model's own text, not a parser fault). Frontier models have partial data (see `results/v4.1/frontier/summary.json`). Intervals: 95% cluster bootstrap over questions with shared draws for all models. Nothing here is frozen for the paper.

Snapshot built 2026-12-27 09:19 PST. Running `code/build.py` from this branch reproduces `code/out/data.json` exactly.
