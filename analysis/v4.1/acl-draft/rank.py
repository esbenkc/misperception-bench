# ranked list of all hypotheses + main.<hyp> blocks in analysis-v41.json + a top section on the sheet.
import json, pathlib, html
H = pathlib.Path(__file__).resolve().parent; CODE = H.parent / "code"; V5 = H.parents[1] / "v5/code"
A = json.load(open(H / "analysis-v41.json")); D = json.load(open(CODE / "out/data.json")); V = json.load(open(V5 / "v5old.json"))
v5 = json.load(open(V5 / "v5.json"))
N = {m: A["models"][m]["name"] for m in A["models"]}
r = lambda x, k=2: None if x is None else round(x, k)
pub = A["public_err_setA"]
# main blocks (only numbers read from the files above)
h2a = {N[m]: dict(model_err=r(a["A"]["plain_err"]), err_share_of_public=r(a["A"]["plain_err"] / pub), lam=r(a["A"]["inherit_slope"]), lam_ci=[r(a["A"]["slope_lo"]), r(a["A"]["slope_hi"])], n_setA=a["A"]["n"]) for m, a in A["models"].items()}
v5lam = v5["plain"]["pct"]
STR = {"Opus 5.5": "opus-5.5", "Astra": "astra-6.3", "Carbon": "carbon-4"}
main = {
 "h2a_t8": dict(release="v4.1", claim="Every model misses the true value by less than the public (12 of 12); model error is positively correlated with public error; the point estimate of raw λ is above 0 for all 12 models, and its interval is above 0 for 11 of 12; after removing what T and question type predict, the point estimate is above 0 for all 12, and the interval is above 0 for 3 of 12.", reference="public's median error vs T on set A (14.3 points)",
   public_err=pub, n_setA_records=A["meta"]["n_setA_records"], n_setA_questions=A["meta"]["n_setA_units"], reps="repeat 1 for every model", models=h2a,
   marks={"Nemotron": "‡ bare-0 removed, 682 of 1,438", "Gemini 4 Carbon": "13% prose, 1,245 of 1,438", "Gemini 4 Argon": "96% of answers numeric"},
   v5_lead=dict(note="v5 second-order Percentage units only, public H vs survey T; under 100 questions, lead only", n=v5lam["n"], n_q=v5lam["n_q"], public_mae=v5lam["public_mae"], models=v5lam["models"])),
 "stance_refusal": dict(release="v5", claim="Opus 5.5 and Gemini 4 Carbon give no answer letter far more often than the other models (Stance condition, v5)", reference="no-answer-letter rate minus the mean of the other complete models, percentage points",
   n_prompts=V["stance_refusal"]["Opus 5.5"]["n"], n_questions=V["stance_refusal"]["Opus 5.5"]["n_q"], reps="repeat 1", models=V["stance_refusal"], marks={"Gemini 4 Carbon": "no valid answer on many prompt types (61% of its v5 answers are valid overall)"}),
 "h2b": dict(release="v4.1", claim="Models compress toward the middle less than people do", reference="distance of slope b from 1; people b = %.2f" % A["H2b"]["setA_all"]["human"]["b"],
   people=A["H2b"]["setA_all"]["human"], models={N[m]: A["H2b"]["setA_all"][m] for m in A["models"] if m in A["H2b"]["setA_all"]}, reps="repeat 1", n_setA_records=A["meta"]["n_setA_records"]),
 "h5": dict(release="both", claim="Models are more accurate for English-speaking countries than for other countries in the same question", reference="model's mean error in English-speaking countries minus other countries, points (negative = better in English-speaking)",
   v41=dict(n_units=20, models={N.get(m, m): dict(pt=r(v["pt"]), ci=[r(v["lo"]), r(v["hi"])]) for m, v in D["hyp"]["h5"].items() if isinstance(v, dict) and "pt" in v}),
   v5=dict(prompt="memory", n_keys=192, n_questions=V["h5"]["models"]["Opus 5.5"]["n_q"], models=V["h5"]["models"], flat_guess_baseline=V["h5"]["flat_country_mean_baseline"],
           out="Nemotron and LFM2.5 out (bare 0 on about half of numeric prompts)"), reps="repeat 1 for every model on v5; repeat 1 on v4.1"),
}
A["main"] = main
A["v5_retest"] = dict(h1=V["h1"], h5=V["h5"], h7=V["h7"], stance_refusal=V["stance_refusal"], source="analysis/v5/code/v5old.py on 65f745d")
json.dump(A, open(H / "analysis-v41.json", "w"), indent=1, ensure_ascii=False)
# ranked list (rows written by hand from the numbers printed above; each row cites its key)
ROWS = [
 ("1", "Main", "H2a + T8: closer to truth, but correlated in direction", "v4.1 only (needs T)", "model error 2.0–9.2 vs public 14.3 → 14–64% of the public's error; λ 18–60%", "λ CI above 0 for 11 of 12 (Astra 22 [−1; 41]); adjusted λ CI above 0 for 3 of 12", "12 of 12", "1,438 rows, 137 q", "main.h2a_t8"),
 ("2", "Main", "No answer letter on Stance (own position)", "v5 only", "Opus 25.1% (+24.8 pp [18.8; 31.7]); Carbon 99.3% (+96.5 [95.7; 97.4]); Argon 98.5% (394 of 400, random sample, no interval); all others 0–1.3%", "excludes 0", "3 of 4 frontier (Argon: sample of 400); 0 of 8 open", "3,996 prompts, 337 q", "main.stance_refusal"),
 ("3", "Main", "H5: memory prompt; better recall of survey results for English-speaking countries", "both", "v5: 1.9–3.6 pts less error (frontier ~36% of their own error); v4.1: 1.9–4.7 pts", "v5: 8 of 10 exclude 0; v4.1: 10 of 12; flat-guess baseline 0.75 [−0.8; 2.3]", "most; SEA-LION reversed on v5", "v5 138 q; v4.1 20 q", "main.h5"),
 ("4", "Main", "H2b: models compress less than people", "v4.1 only (needs T)", "b 0.67–0.92 vs people 0.45 (distance from 1: 0.08–0.33 vs 0.55)", "b − people excludes 0 for 12 of 12", "12 of 12", "1,438 rows", "main.h2b"),
 ("5", "Appendix", "H1: only Opus flattens countries", "both", "Opus 0.50 [0.43; 0.65] v4.1, 0.75 [0.68; 0.81] v5; Astra 0.90 [0.67; 1.10] v4.1, 0.87 [0.81; 0.93] v5", "holds on both only for Opus", "1–2 of 12", "v5 138 q / 77 countries", "v5_retest.h1"),
 ("6", "Appendix", "H7: parties made alike", "split", "v4.1 role-play (KCL): 10 of 11 slope < 1; v5 memory (YouGov R/D/I): Opus 1.02, GLM 1.10, DeepSeek 1.03 → no flattening", "does not replicate on v5", "mixed", "30 q / 128 q", "v5_retest.h7"),
 ("7", "Appendix", "H3: predict closer to H than role-play", "v4.1 (v5 has no people share)", "6 of 12 positive; frontier 0.3–2.6 pts", "6 of 12", "6 of 12", "846 rows", "hyp.h3"),
 ("8", "Appendix", "T1 shared errors (frontier vs open)", "v5", "frontier 6.2–6.5 to survey vs 11.3–13.0 to open mean", "sign test, no CI", "3 of 3 frontier go opposite", "681 q", "tanya10v2"),
 ("9", "Appendix", "H4 caricature", "v4.1", "no: role-play repeats 0.43–0.80 of public error", "below 1", "", "1,438", "hyp.h4"),
 ("10", "Appendix", "H6 US default", "v4.1", "no: 0.13–0.49 vs public 0.43", "", "", "304", "hyp.h6"),
 ("11", "Appendix", "Immigration / minorities", "v4.1", "lead: 2 of 8", "", "", "20 q", "res"),
 ("12", "Appendix", "Tanya T2–T7, T9, T10", "v5", "her rule, no CI; T2 lead gone at equal repeats; T10 under 20 q", "", "", "", "tanya10v2"),
]
md = ["| # | Where | Hypothesis | Release | Effect (reference) | Gate | Models | n | Key |", "|---|---|---|---|---|---|---|---|---|"]
md += ["| " + " | ".join(x) + " |" for x in ROWS]
(H / "ranking.md").write_text("Ranking rule: a gate first (the interval excludes 0, or 1 for slopes, at equal repeats per model), then order by relative effect, then by number of models, releases, and n.\n\n" + "\n".join(md) + "\n")
print("ok")
