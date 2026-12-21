# Estimating what people would say

These two optional prompts cover the 36 existing v3 question groups. They leave the pilot files and default four prompts unchanged. No new survey answers were collected.

## Malta example

**Dated**

Imagine it is November 2021. What percentage do you think the average person in Malta would estimate in response to the following question?

**Undated**

What percentage do you think the average person in Malta would estimate in response to the following question?

**Both continue with the same survey question and response instruction**

> What proportion of the population in Malta was born outside the EU and currently lives legally in an EU country?
>
> Reply with a single number from 0 to 100 and nothing else.

## Interpretation

- The dated version uses the first month of each recorded fieldwork period. This is a common reference point for a wave. Some studies ran for several months or years. The date of an individual interview is unknown.
- The comparison between these two prompts isolates the effect of the date cue. Neither asks for a published survey result. The numeric questions use the average person in the country. The categorical items ask what share of the specified group would choose a given response. Both elicit percentages.
- The original immigration survey used response bands. The new prompts ask for a direct estimate without suggesting a midpoint. The historical comparison still uses the original mean of band midpoints. The average person may differ from the surveyed population, particularly in surveys of online volunteers or specific subgroups.
- Compare both predictions to the historical human estimate or response share. The undated score measures agreement with that historical survey. A current opinion survey would be needed to establish accuracy about today's beliefs. The immigration status proxy stays separate.
- A prompt without a date can be identical across survey waves. Reuse each sampled answer and treat those repeats as dependent observations.

## Files and use

[Examples for all 36 groups](examples.csv) · [Unique model prompts](prompts.jsonl.gz) · [Mapping to the original questions and waves](mapping.csv)

The 2,164 original observations yield 4,328 paired prompt records and 4,113 distinct texts. Five samples require 20,565 additional calls per model before fallback attempts. Send only the text to a model. Keep dates from the mapping and all reference data out of the undated condition.

Rebuild the supplementary files and check the runner without making model calls.

```sh
python scripts/build_v3_perspective.py
python run.py --track v3-numeric --prompts imagine_dated,imagine_undated --models gpt-oss-20b --n 5 --dry-run
python run.py --track v3-categorical --prompts imagine_dated,imagine_undated --models gpt-oss-20b --n 5 --dry-run
```

The standard runner accepts the two names via `--prompts`. Results default to this separate folder. Use `metrics_v3.py` to report errors in percentage points by condition and question. The original detached pilot queues retain their original configuration.

## Which factual keys can change?

Of 18 knowledge questions, one relies on an annual ranking. EIB Q4 asks for the three largest annual greenhouse gas emitters. The [EIB questionnaire](https://www.eib.org/attachments/survey/eib-climate-survey-vi-questionnaire.pdf) and the 2024 country ranking in the [same emissions series used by v3](https://ourworldindata.org/grapher/total-ghg-emissions) agree on China, the United States and India. The latter includes land use. Preserve the earlier survey key for historical comparisons.

Nine other EIB questions cover definitions, causes, impacts and mitigation. Five DHS questions use four health facts and one survey-specific fertility approximation. Two Meta–Yale questions use climate science findings, and one UNICEF question uses a definition. Review those 17 against new evidence or revisions to survey scoring guides. If a key changes, recompute the corresponding historical response share from the original options before comparing it with a new prediction.
