# Preliminary results across three models

The first completed comparisons cover GPT-OSS-20B, Nemotron 3.5 Bolt E4B and Qwen4-35B-A3B. Five more models are outside this snapshot. See the [matched question analysis](matched_pilot.csv), [individual predictions](by_question.csv) and [full Nemotron numeric analysis](nemotron_full_numeric.csv).

## How much does a date help?

The pilot uses one selected observation per question ID, one generation per condition and the same seed. All comparisons below use the same 309 question IDs across models and conditions. The original 311 included one legal-status proxy and one item where GPT-OSS-20B declined the dated question. Both are excluded. Two UK survey items have identical model inputs and distinct survey response bands.

Mean absolute errors against historical human responses are in percentage points. Date shift is the average absolute change in prediction. Date benefit is the reduction in error from adding the date to otherwise identical wording. A positive number means the dated prediction was closer to the survey.

| Model | Public guess | Dated | Undated | Date shift | Date benefit and 95% interval |
|---|---:|---:|---:|---:|---:|
| GPT-OSS-20B | 20.16 | 19.31 | 19.50 | 13.67 | 0.19 [−1.40, 1.83] |
| Nemotron | 20.68 | 20.27 | 21.82 | 7.49 | 1.56 [0.40, 2.74] |
| Qwen4-35B-A3B | 18.46 | 19.02 | 19.35 | 9.22 | 0.33 [−0.98, 1.66] |
| Average | 19.76 | 19.53 | 20.23 | 10.13 | 0.69 [−0.09, 1.48] |

The intervals use 10,000 paired bootstrap resamples of distinct undated prompt texts. Repeated prompts stay together and all models are paired. This measures variation across sampled questions, conditional on these models, markets and seeds. It does not estimate variation across generations, survey sampling error or dependence within sources. The contrasts are exploratory.

On 159 numeric percentage items the dated condition improved error by 1.18 points [0.32, 2.12]. The corresponding improvement was 0.17 [−1.11, 1.49] for 149 categorical response shares. These subgroup results do not establish that the effects differ. For the constant-50 comparison, exclude the unbounded inflation rate. On those 308 items, always predicting 50% gives an error of 19.40 points, compared with 19.59 for the dated condition averaged across models.

## Does Nemotron amplify the public's errors?

This is a separate test using the full original numeric benchmark. For each question and market, compare Nemotron's direct estimate to the reference and to the measured human estimate. Take the median of usable first responses from five seeds per cell, average components and waves within market, then weight markets within question and questions equally. Missing results stay missing. The file also includes a separate calculation using the one-step educated guesses.

| Version | Direct question target | Questions scored | Model error | Human error | Zero median, weighted |
|---|---|---:|---:|---:|---:|
| v2.1 | Factual statistic | 92/103 | 14.02 | 14.52 | 36.4% |
| v2.1 | Measured beliefs | 38/41 | 48.25 | 28.95 | 77.7% |
| v3 | Factual statistic | 4/4 | 6.64 | 7.17 | 41.1% |
| v3 | Measured beliefs | 13/13 | 68.20 | 19.69 | 95.5% |

For human errors of at least three points, count amplification when the model errs in the same direction and by more than the human estimate. In v2.1 the weighted rate on belief items is 51.9%, with 50.0 percentage points coming from model medians of zero. In v3 it is 72.3%, with 71.7 points coming from zero. That makes a general tendency to predict zero a plausible explanation for apparent amplification. These data do not establish that the model inherited the underlying human misconception.

The survey-prediction pilot and the direct-answer benchmark measure different outcomes. A model can predict an inaccurate public estimate well. A direct answer can be far from the measured truth without reproducing the human error.
