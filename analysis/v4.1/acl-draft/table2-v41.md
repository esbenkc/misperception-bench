Table 2 on v4.1 @ e93bf9d, repeat 1. * = partial run (Opus 5.5 complete; Astra 6.3 complete; Gemini 4 Argon run complete, but only 96% of answers are a bare number (the rest are prose and do not count); Gemini 4 Carbon run complete, but only 87% of answers are a bare number (the rest are prose and do not count)). ‡ = bare-0 answers removed, so n is under half of set A.

| Model | λ % (A) [95%] | plain→T (A) | people→H (C) | predict→H (C) | n A / n C |
|---|--:|--:|--:|--:|--:|
| Gemini 4 Carbon | 18 [8; 28] | 2.0 | 7.0 | 6.1 | 1,245 / 804 |
| Astra 6.3 | 22 [-1; 41] | 2.0 | 9.0 | 7.3 | 1,438 / 845 |
| Gemini 4 Argon | 24 [10; 37] | 2.5 | 8.0 | 8.0 | 1,422 / 840 |
| GLM | 28 [9; 50] | 4.5 | 15.4 | 12.0 | 1,436 / 846 |
| Opus 5.5 | 28 [7; 48] | 3.0 | 7.0 | 7.0 | 1,438 / 844 |
| DeepSeek | 38 [13; 65] | 4.0 | 15.0 | 13.9 | 1,438 / 846 |
| Nemotron‡ | 40 [22; 60] | 5.7 | 19.5 | 16.0 | 682 / 204 |
| SEA-LION | 40 [20; 60] | 9.2 | 38.0 | 20.0 | 1,398 / 846 |
| gpt-oss-120B | 47 [29; 66] | 6.1 | 17.0 | 16.0 | 1,427 / 845 |
| Qwen4 | 47 [26; 71] | 5.9 | 22.0 | 19.0 | 1,436 / 846 |
| gpt-oss-20B | 59 [34; 83] | 9.0 | 22.0 | 19.0 | 1,437 / 846 |
| LFM2.5 | 60 [41; 76] | 9.2 | 34.0 | 15.7 | 1,408 / 787 |
| Public (H vs T) | 100† | 14.3 | – | – | 1,438 |
