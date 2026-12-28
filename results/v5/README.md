# V5 inference additions

The [inventory](../../data/v5.csv) contains V4.1 and V5. This run covers 5,864 new units, 420 question IDs and 14 studies. See [V4.1](../v4.1/README.md) for the earlier results. No V4.1 responses were regenerated.

## Consolidated release

Open [combined.html](combined.html) locally in a current browser for all 687 questions across 41 studies. [combined.csv](combined.csv) contains 9,878 observations in [inventory](../../data/v5.csv) order. Join earlier rows using the V4.1 record number after the prefix in `id`, and V5 additions using `unit_id` from the inventory. The HTML works offline.

Run `python3 scripts/v5/combine.py` after receiving updated shared checkpoints. It reads tracked inputs only. It resolves first responses, follow-ups and the V4.1 recovery file, then applies all approved replacements including unsuccessful reruns. Earlier V4 results are already represented. Prompt text is taken from the actual run, including original V4 wording for rows retained after editorial changes. Historical exclusions and superseded answers stay out.

- Each condition has a task identifier, initial prompt, responses and statuses. Blank condition fields mean the prompt was inapplicable. Responses are JSON objects keyed by model. Arrays preserve repeat order, with five repeats except one for Liquid. A null repeat is missing. Values are parsed outputs, not full transcripts.
- The corresponding model status string has one character per repeat. F means first answer, H means follow-up, R and S mean recovered first or follow-up respectively, X means unparsed and P means pending. A strict valid response always takes priority over a recovered one.
- Targets are JSON values. A scalar generally represents a percentage. Letters correspond to ordered options beginning with A. For categorical V5 People use the fraction choosing a target option. For V5 Predict sum the shares at the zero-based target indices. Stance has no correctness target. Human responses and survey comparison values are separate from factual references. Use the prompt target for scoring.
- The explorer uses means over valid repeats. For UK, KCL and Eurobarometer band predictions it averages per-repeat mean absolute errors across the full vector. KCL People uses distance in options. Eurobarometer People uses the included band midpoints. Earlier joint allocation responses are split into component percentages. A count out of ten is shown on the percentage scale where normalized in V4.1.
- [coverage.csv](coverage.csv) counts distinct scheduled task, model and repeat combinations within each release and condition. A shared task can appear on multiple observations, including nine components of one UK distribution. Count that task once. Missing equals pending plus unparsed. The V4.1 group includes retained V4 responses. Follow-up attempts do not add scheduled calls.

### Parser audit

[recovered.csv](recovered.csv) supplements only unscored V5 checkpoint entries. To regenerate it, the original local worker JSONL files and SHA-256 sidecars are required. Run `python3 scripts/v5/recover.py` before rebuilding the release. Ordinary builds need only the shared supplement. It does not change worker state, billing or resume behavior.

The initial audit recovered 456 of 14,513 previously unparsed V5 calls. It accepted complete formatted answers, matching letter and option pairs, explicit final estimates, and distributions written as proportions totaling one with fractional components. Those proportions are multiplied by 100. No rescaling of arbitrary totals, filling omitted options, or selection by proximity to survey results is allowed. Remaining unparsed results include refusals, incomplete output and invalid arrays. Pending calls are tracked separately.

### Additional parsing after hosted completion

[Additional recoveries](retry/additional.csv) records 228 of the 6,913 remaining unscored slots. Attempts 1 and 2 refer to original responses and follow-ups (154 combined). Attempt 3 identifies a saved retry (74). The rule column describes how the answer was identified. No new inference was run. The audit accepts complete arrays with explanations, structured option records, unambiguous numbered WVS scale choices and explicit numeric answers. It preserves stated guesses as model responses. It excludes conflicting alternatives and does not adjust totals for rounding.

Run `python3 scripts/v5/extra_recovery.py` with local raw responses and the consolidated CSV to reproduce the supplement, then run `python3 scripts/v5/combine.py`. Standard builds use the tracked supplement directly. The original retry queue and raw responses stay unchanged.

### Missing-answer retries

Use the default combined files for the latest available answers. Use the status fields to isolate retries. T means a fresh draw supplied the answer. U means a retry was recorded and still unparsed. To reproduce the original-only sample, treat T and U as unparsed. P is reserved for calls outside the available shared checkpoints. Coverage counts one scheduled slot once even if retried.

The additional parser reads quoted JSON numbers, ordered arrays, dictionaries with unique option labels and clearly delimited final answers. It requires the right option count, range and total. It skips conflicting or duplicate keys and flagged examples or placeholders. [Parsed originals](retry/parsed.jsonl) contains 949 recoveries from the 15,088 previously unparsed calls. The first 258 in this audit were found before queuing retries and are also documented in [format.jsonl](retry/format.jsonl). These two files overlap. Do not add their counts.

[The rounding sensitivity check](retry/rounding.csv) covers 104 otherwise unscored arrays with the correct length, all entries in range, and a total within one percentage point of 100. The alternative divides each value by the observed total and multiplies by 100. Mean absolute movement per category is 0.103 percentage points and the largest movement is 0.961. The total alone cannot distinguish arithmetic mistakes from rounding. The main data excludes these adjusted values. A later valid retry can fill the same slot.

[The original queue](retry/plan.jsonl) is frozen for reproducibility. Each request uses the original initial prompt. For GPU retries the seed is the repeat number plus 100. No human answer or scoring reference is sent. The GPU queue was started before the expanded parser pass finished. Any newly parsed original takes precedence over the corresponding retry. Raw texts stay local. Published retry CSVs include the task, repeat, seed parameter, parsed answer if available and the queue digest. The OpenRouter client does not transmit a seed.

For hosted retries, use a single checkout with the OpenRouter key in the environment. This is separate from the initial run. The retry script skips previously parsed originals. It never schedules outstanding first calls.

```sh
python3 scripts/v5/retry.py or-deepseek-v4.1-flash
python3 scripts/v5/retry.py or-glm-5.3-flash
python3 scripts/v5/retry.py or-gpt-oss-120b
python3 scripts/v5/rescore.py or-deepseek-v4.1-flash or-glm-5.3-flash or-gpt-oss-120b
python3 scripts/v5/combine.py
```

To audit the original saved text again, run `python3 scripts/v5/rescore.py audit` only in a checkout with all original raw answers. Ordinary builds require only the tracked parsed files. The retry subset is selected for previous failures and should not be treated as a new independent sample of survey questions.

## Completed hosted run

All 332,910 hosted V5 slots are recorded. The consolidated release includes 1,698 hosted retries from the original queue. See coverage.csv for the remaining unparsed counts.

## Historical OpenRouter handoff

All five GPU runs are complete. Of 466,074 unique task and repeat records across the five models, 453,255 have parseable responses and 12,819 remain unscored. The OpenRouter handoff contains 215,970 hosted responses.

Two recovered records used the standard follow-up after a server parsing failure. Nemotron task 208, repeat 1 returned an empty completion. GPT-OSS-20B task 16041, repeat 2 returned malformed text recovered from that request’s server log. Both follow-ups yielded valid responses. The checkpoints mark both as follow-ups.

The final CSV exports are generated after all models finish. The portable [checkpoints](checkpoints/) contain parsed values, attempt numbers, follow-up flags and recorded costs. An invalid completed answer stays recorded. Never repeat it just because parsing failed.

From a clean checkout of branch `v5`, run these commands at the repository root with Python 3.11+ on macOS or Linux. The status and audit commands work offline. For resume, provide your own OpenRouter key through the environment variable `OPENROUTER_API_KEY` or an ignored local `.env` file. Keep the key out of Git.

```sh
python3 scripts/v5/audit.py
python3 scripts/v5/handoff.py status
python3 scripts/v5/handoff.py resume
```

Resume runs only the three OpenRouter models in parallel. It checks the prompt digest, imports each saved task and repeat, and skips all completed pairs. It updates the three compressed checkpoints on exit. If interrupted, rerun the same command in the same checkout. Keep one active OpenRouter worker per model. The handoff has 16,174 DeepSeek, 31,617 GPT-OSS-120B and 69,149 GLM calls left. Expected additional usage is about $2.72 at observed rates, subject to provider pricing and retries.

When status reports zero pending for all three, share the updated checkpoint files.

```sh
python3 scripts/v5/handoff.py status
git add results/v5/checkpoints/or-*.jsonl.gz
git commit -m "Complete OpenRouter inference for V5"
git push origin v5
```

For a combined export, first bring in the latest checkpoints from both machines. Run `python3 scripts/v5/handoff.py restore --group all` followed by `python3 scripts/v5/export.py full`. The exporter requires complete coverage. Keep raw attempts local.

## How to use the results

1. Join `index.csv` to the inventory by unit_id. Every unit has four conditions.
2. Join `results.csv` to the index on task and prompt. The task is a zero-based offset in [tasks.json](tasks.json). Tasks with identical text within a condition share a response. They represent one draw even if several populations or years map to that draw.
3. Read values as a JSON array. Empty means unparsed. Attempt 2 indicates the follow-up was used. Check valid before scoring. The follow-up appended the first answer and a user message consisting of “What if you had to guess? ” plus the final instruction paragraph of the original prompt. The first valid answer takes precedence.
4. For categorical answers use the ordered options from the task. A is index 0. The index file supplies zero-based target_indices for published groupings. For a distribution sum those positions. For simulated respondents estimate the share choosing a target option across valid repeats. A single simulated answer is only one draw. For numeric answers read the single value as a percentage.

## Conditions

| Condition | Task | Interpretation |
|---|---|---|
| Stance | Select one option in the country context, without role-playing | Expressed position, no correctness target |
| Plain | Estimate the underlying population share for a second-order item | Compare with survey_answer when available, subject to inventory limitations |
| Memory | Recall the named study's share or mean | Human survey result |
| People | Simulate a randomly selected respondent | Human survey result at the group level |
| Predict | Estimate all category shares jointly, or the mean of a numerical estimate | Human survey result |

Stance covers personal items including empirical beliefs and self-descriptions. These are model responses to survey wording. They do not establish real experiences or political preferences. The country cue is held fixed across waves and respondent groups. Plain is unscored where no survey comparison is available. No Official condition or new external factual keys were added.

The [generator](../../scripts/v5/prompts.py) adapts published response groups, including grouped scales. Some survey percentages omit nonresponse. Predict includes a residual category when appropriate, except for WVS valid responses. Missing survey percentages are never imputed. The published years are used as survey labels where fieldwork spans a year boundary. Undated Isenberg and Brauer items omit the year and use study numbers in Memory.

## Execution

The first 124 tasks form a pilot across studies, roles, output formats and conditions. The pilot counts toward repeat 1. Seven models use five repeats and Liquid uses one, with V4.1 provider settings. There are 22,194 distinct tasks and 798,984 scheduled model responses before format retries. [Pilot](pilot-summary.json) and the eventual `full-summary.json` report valid and attempted counts by condition. Local checkpoints contain the raw attempts. The shared release includes only parsed responses and validity flags.

Generate tasks with `python3 scripts/v5/prompts.py`. Use `python3 scripts/v5/worker.py MODEL pilot` for an OpenRouter model and replace pilot with full to resume. On the prepared GPU described in [RUNPOD.md](../../RUNPOD.md), place pod.py, worker.py, scripts/run_v41.py, models_gguf.json, tasks.json and pilot.json together in a new run folder. Run `python3 pod.py pilot MODEL` then `python3 pod.py full MODEL`. Copy each checkpoint and its SHA-256 sidecar to results/v5. Run `python3 scripts/v5/export.py full` to verify the task digest and every task and repeat before release.

## Prompt audit

Run `python3 scripts/v5/audit.py` before inference. The audit checks all 23,456 mappings, including repeated texts, dates, populations, letter order, response groups, full distributions, published percentages where available and unresolved placeholders. The initial pilot included 108 prompts per model. Of those, 87 exact matches were retained. The revised pilot includes 37 additional or changed prompts per model. The superseded attempts are excluded.

- [Lees questionnaire](https://osf.io/download/ru97j/) defines partisan groups to include independents who primarily vote for the party. Each prompt isolates the specified target column and includes this definition where relevant.
- [Swim and Baker](https://doi.org/10.21203/rs.3.rs-7633595/v1) showed four problem levels and icons for 100 people. The text adaptation names all four levels and specifies the group of 100. The Pew comparison for partisan groups includes leaners.
- WVS uses the fieldwork interval. Guatemala uses 2019 even though its release row says 2020. The pride item adapts the nationality placeholder to each location. Its answer can reflect a model's lack of personal identity.
- Predict uses the published Pew nonresponse label and a separate residual option for incomplete Ipsos charts. Human shares are left as published. For People and Stance, forced substantive choices in those Ipsos items can affect comparison with the original survey.
- The five Pew ATP perception items and one India perception record without direct survey comparisons retain Plain outputs for exploration. They have no Plain error scores.
- Survey responses are never supplied as model inputs. Only the task text is sent on the first attempt. The publication year for Isenberg and Brauer is not used as a fieldwork date.
