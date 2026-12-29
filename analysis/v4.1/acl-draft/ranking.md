Ranking rule: a gate first (the interval excludes 0, or 1 for slopes, at equal repeats per model), then order by relative effect, then by number of models, releases, and n.

| # | Where | Hypothesis | Release | Effect (reference) | Gate | Models | n | Key |
|---|---|---|---|---|---|---|---|---|
| 1 | Main | H2a + T8: closer to truth, but correlated in direction | v4.1 only (needs T) | model error 2.0–9.2 vs public 14.3 → 14–64% of the public's error; λ 18–60% | λ CI above 0 for 11 of 12 (Astra 22 [−1; 41]); adjusted λ CI above 0 for 3 of 12 | 12 of 12 | 1,438 rows, 137 q | main.h2a_t8 |
| 2 | Main | No answer letter on Stance (own position) | v5 only | Opus 25.1% (+24.8 pp [18.8; 31.7]); Carbon 99.3% (+96.5 [95.7; 97.4]); Argon 98.5% (394 of 400, random sample, no interval); all others 0–1.3% | excludes 0 | 3 of 4 frontier (Argon: sample of 400); 0 of 8 open | 3,996 prompts, 337 q | main.stance_refusal |
| 3 | Main | H5: memory prompt; better recall of survey results for English-speaking countries | both | v5: 1.9–3.6 pts less error (frontier ~36% of their own error); v4.1: 1.9–4.7 pts | v5: 8 of 10 exclude 0; v4.1: 10 of 12; flat-guess baseline 0.75 [−0.8; 2.3] | most; SEA-LION reversed on v5 | v5 138 q; v4.1 20 q | main.h5 |
| 4 | Main | H2b: models compress less than people | v4.1 only (needs T) | b 0.67–0.92 vs people 0.45 (distance from 1: 0.08–0.33 vs 0.55) | b − people excludes 0 for 12 of 12 | 12 of 12 | 1,438 rows | main.h2b |
| 5 | Appendix | H1: only Opus flattens countries | both | Opus 0.50 [0.43; 0.65] v4.1, 0.75 [0.68; 0.81] v5; Astra 0.90 [0.67; 1.10] v4.1, 0.87 [0.81; 0.93] v5 | holds on both only for Opus | 1–2 of 12 | v5 138 q / 77 countries | v5_retest.h1 |
| 6 | Appendix | H7: parties made alike | split | v4.1 role-play (KCL): 10 of 11 slope < 1; v5 memory (YouGov R/D/I): Opus 1.02, GLM 1.10, DeepSeek 1.03 → no flattening | does not replicate on v5 | mixed | 30 q / 128 q | v5_retest.h7 |
| 7 | Appendix | H3: predict closer to H than role-play | v4.1 (v5 has no people share) | 6 of 12 positive; frontier 0.3–2.6 pts | 6 of 12 | 6 of 12 | 846 rows | hyp.h3 |
| 8 | Appendix | T1 shared errors (frontier vs open) | v5 | frontier 6.2–6.5 to survey vs 11.3–13.0 to open mean | sign test, no CI | 3 of 3 frontier go opposite | 681 q | tanya10v2 |
| 9 | Appendix | H4 caricature | v4.1 | no: role-play repeats 0.43–0.80 of public error | below 1 |  | 1,438 | hyp.h4 |
| 10 | Appendix | H6 US default | v4.1 | no: 0.13–0.49 vs public 0.43 |  |  | 304 | hyp.h6 |
| 11 | Appendix | Immigration / minorities | v4.1 | lead: 2 of 8 |  |  | 20 q | res |
| 12 | Appendix | Tanya T2–T7, T9, T10 | v5 | her rule, no CI; T2 lead gone at equal repeats; T10 under 20 q |  |  |  | tanya10v2 |
