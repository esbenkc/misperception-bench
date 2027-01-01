Note for reviewers: This file is a copy of the plan file for the prompt intervention experiment. The plan file was written before the first intervention call, and later addenda are marked in it. In this copy, names and internal references were removed or replaced with neutral words, and one code path now points to this archive. All other text, including the times, is unchanged. Because of this edit, it is not byte for byte the original file, and the original checksum file is not included.

# PREREG: interventions on the gap slope
Written 2026-12-30 01:57 PST (file created 01:57:42, the same second as run.py and go.sh), before the first intervention call (pilot 01:58-02:00, full run from 02:01, all.log). Clock labels corrected 02:25: the first version said 02:2x. No copy of the 01:57 text exists; the file was appended to until 02:16. Exploratory follow-up; the gap slope itself was not preregistered.

## Outcome
Gap slope per model = slope of (people answer - own plain answer) on (H - T), both residualised on a per-question-type
cubic in T (code: analysis/v4.1/gap-slope, cubic mode). Interval: cluster bootstrap over questions, 1,000 draws, the same
draws for every arm and model. Moved = the 95% interval of (arm slope - baseline slope), paired on the same rows and draws, excludes 0.

## Rows
Set A v4.1 repeat 1 = 1,438 rows. Usable here = 1,249 rows, 95 questions. Left out: 115 rows with an approved-rerun prompt
text, 64 rows with a joint allocation prompt, 10 KCL rows that show census figures to the respondent. Baseline = the
existing repeat-1 answers on the same rows (no new baseline calls). Each arm is compared on rows that parse in both.

## Arms (only the people prompt changes; the plain answer is the existing one, except REASON)
1. TRUTH (a, corrected): the people prompt also states the correct value T. The first plan put T in both prompts; then
   plain = T by construction and only the people call carries information, so I call only the people prompt. Two slopes:
   (people_T - plain) and (people_T - T). Expectation: slope stays above 0 for at least 3 of 4 frontier models (the model
   knows the direction of the public error also when it holds the true value). Change vs baseline: I expect a rise
   (the model's own fact error no longer blurs the people answer), two-sided test.
2. EXPERT (new, negative control): "you are a statistician at the national statistics office" in place of "the average
   person in X". Expectation: slope falls for 4 of 4 frontier models, and to less than half of baseline for at least 3.
   If it does not fall, the gap slope is not specific to the public role, and the title claim is weaker.
3. CUE (new, positive): one added line that asks for the answer the average person would really give, also when far from
   the correct figure. Expectation: slope rises for at least 3 of 4 frontier models.
4. NOCTX (c): no date and no population in the role line ("Imagine you are an average person"). Expectation: small
   fall; the interval of the difference includes 0 for most models, because the question text often names the country.
5. REASON (b): frontier only, effort `high` in place of `low`/`minimal`, new calls for plain AND people.
   Subsample: at most 3 rows per question, random seed 8083. Expectation: no change (interval of difference includes 0).
   Run only if the pilot price puts the arm at or below $120.

## Models
Frontier: Opus 5.5, Astra 6.3, Gemini 4 Carbon (direct APIs, effort low), Gemini 4 Argon (OpenRouter, effort minimal).
Open: GLM, plus DeepSeek and gpt-oss-120B as controls (OpenRouter, the repo's request settings). The 5 local models are not run.

## Money and stop rules
Spend before start: $585.72 (api-spend.csv). Code stops at $900 total. Budget: arms 1-4 at most $80, REASON at most $120.
Pilot = first 200 calls (25 rows x 4 arms x 2 models); price per call from provider usage. Order: arms 1-3 first, then 4, then 5.

## Plan B
- Parse rate below 90% for an arm and model: report it as not usable, no prompt change after the fact.
- REASON above $120: cut to 1 row per question; if still above, run Opus and Astra only and say so.
- No baseline answer for a row: the row drops for that model (Carbon has 960 of 1,249).
## Not claimed
No claim that a prompt arm "fixes" a model. Arms were written in one pass; wording was not tuned on results.

## Addendum 2026-12-30 about 02:13 PST (label corrected from 03:0x; reason.sh started 02:14) (after the price pilots, before any REASON analysis)
- Pilot arms 1-4: 200 calls, $0.22 (Opus $0.0022 per call, GLM under $0.0001).
- Pilot REASON, 20 rows each, people prompt, effort high: Opus $0.0033 per call, Astra $0.0027, Argon $0.019, Carbon $0.149
  (39 calls with follow-ups, 289k output tokens). Full subsample (285 rows x 2 prompts): Opus $2, Astra $2, Argon $11, Carbon $85.
- Deviation: REASON runs now for Opus, Astra and Argon. Carbon REASON is held: $85 for one model on an arm where I expect no
  change. It runs only on a later decision. Total stays under the $120 line either way.
- Note: at effort high Opus wrote about 140 output tokens per call and Astra about 50. So "high" adds little thinking on
  these one-number prompts for those two models. The REASON arm is a weak manipulation for them; say so with the result.

## Addendum 2 2026-12-30 02:16 PST (label corrected from 03:2x; e2.sh started 02:16): arm EXPERT2 (written AFTER the first results of arms 1-4 for Opus, Astra, GLM, DeepSeek, gpt-oss)
- Seen: EXPERT and NOCTX fall by about the same amount (Opus -0.36 and -0.35; Astra -0.49 and -0.55). My EXPERT wording
  dropped the population ("in X") together with the role. So EXPERT does not separate "role" from "population cue".
  My NOCTX expectation (small fall) was wrong.
- EXPERT2 keeps date and population and changes only the role: "you are an expert statistician {in X / among X}".
- Expectation: slope falls vs baseline for at least 3 of 4 frontier models, but less than in EXPERT. If EXPERT2 does not
  fall, the gap slope follows the population cue, not the "average person" role, and the paper must say so.
- This arm is post hoc. Mark it so in any table.

## Addendum 3 2026-12-30 02:25 PST
- Carbon REASON is not run (decision after the pilot).
- From here the file is frozen by PREREG.sha256; later changes are new addenda only.
