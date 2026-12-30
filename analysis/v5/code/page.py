# Renders v5.json to one static page, shown in the v5 tab of the v4.1 sheet (analysis/v4.1/code/v5.html and out/v5.html). No JS needed.
import json, pathlib, html, datetime
H = pathlib.Path(__file__).parent
D = json.load(open(H / "v5.json"))
F = D["compared"]; e = html.escape
def ci(x): return f" <span class=m>[{x[0]}; {x[1]}]</span>" if x else ""
def tbl(head, body, cls=""):
    return f"<div class=sc><table class='{cls}'><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</table></div>"
def bar(v, mx, col="var(--a)"): return f"<span class=bar><i style='width:{max(1, 100 * v / mx):.0f}%;background:{col}'></i></span>"
part = [m for m in D["models"] if m not in F]
cov = ", ".join(f"{m} {D['coverage'][m]:,} of {D['n_tasks']:,}" for m in D["models"])
o = []
J = D["join"]; Z = D["zero_share"]; NUMF = D["compared_numeric"]
o.append(f"<h1>v5 release: Opus 5.5, Astra, Gemini 4 Carbon and Gemini 4 Argon</h1><p class=m>Tanya's V5 release <code>{D['commit']}</code> (<code>results/v5/combined.csv</code>): {D['n_units']:,} new units, {D['n_tasks']:,} prompts. Repeat 1 for every model. Open models: her consolidated answers (latest valid, retries and recoveries included). Frontier: our runs, one repeat. Working numbers, not paper numbers. Built {datetime.date.today()}.</p>")
o.append(f"<div class=box><b>Join check:</b> {J['v5_rows']:,} V5 rows in combined.csv use {J['v5_tasks_in_combined']:,} task ids; the prompt text matches <code>tasks.json</code> on all of them ({J['prompt_text_mismatch']} mismatches). Opus, Astra and Carbon each have an answer row for every task (missing: {len(J['frontier_missing']['Opus 5.5'])}, {len(J['frontier_missing']['Astra'])} and {len(J['frontier_missing']['Carbon'])}). The 4,014 V4.1 rows in combined.csv are not on this page; frontier answers for them are on the v4.1 sheet.</div>")
o.append("<div class=box><b>Bare zeros:</b> " + ", ".join(f"{e(m)} {100 * z['zero'] / max(1, z['n']):.0f}%" for m, z in Z.items()) + " of numeric Memory, Predict and Plain answers are exactly 0. Nemotron and LFM2.5 (about half) show the local-run artifact we filtered on v4.1, so they are left out of the numeric tables (2, 3, 4, 6). They stay in tables 1, 5, 7 and 8. Cause not confirmed.</div>")
o.append(f"<div class=box><b>Coverage (repeat 1):</b> {cov}. Scored comparisons use only units where all of {', '.join(F)} gave a valid answer." + " Opus 5.5, Astra and Carbon ran 22,194 of 22,194 tasks (repeat 1). Argon ran 18,598 of 22,194: all non-Stance tasks plus a sample of 400 Stance tasks. Argon is not in the common unit sets and has its own section 11. <b>Carbon is not in the common unit sets</b>: it gives a usable answer on only 61% of prompts (0.7% on Stance), so gating on it would drop a large, non-random part of the data for every model. Carbon is scored on its own valid subset in section 10, next to Opus and Astra on the same units.</div>")
ob = D["opus_by_study"]
o.append("<details><summary>Opus coverage by study</summary>" + tbl(["Study", "Prompts", "Answered by Opus"], [[e(s), f"{v['n']:,}", f"{v['done']:,} ({100 * v['done'] / v['n']:.0f}%)"] for s, v in sorted(ob.items(), key=lambda k: -k[1]["n"])]) + "</details>")
# validity
conds = ["stance|letter", "plain|number", "memory|number", "people|letter", "people|number", "predict|array", "predict|number", "all|all"]
body = []
for m in D["models"]:
    V = D["validity"][m]; r = [e(m)]
    for c in conds:
        x = V.get(c)
        if not x: r.append("–"); continue
        p = 100 * x["valid"] / x["n"]
        r.append(f"<span class='{'bad' if p < 90 else ''}'>{p:.1f}%</span> <span class=m>{x['n']:,}</span>")
    body.append(r)
o.append("<h2>1. Valid answers by condition</h2><p>Share of prompts with an answer Tanya's parser accepts, after her one guess follow-up. Grey = prompts answered so far.</p>" + tbl(["Model"] + [c.replace("|", " · ") for c in conds[:-1]] + ["all"], body))
si = D["stance_invalid"]; rc = D.get("raw_checks", {})
m0 = "Opus 5.5"
if m0 in D["validity"] and "stance|letter" in D["validity"][m0]:
    x = D["validity"][m0]["stance|letter"]; a = D["validity"][m0]["all|all"]; r = rc.get(m0, {})
    tot = a["n"] - a["valid"]; sti = x["n"] - x["valid"]
    o.append(f"<div class=box><b>Opus 5.5 gives no answer letter on about 1 in {x['n'] / max(sti, 1):.0f} Stance prompts.</b> {sti:,} of its {tot:,} invalid answers ({100 * sti / max(tot, 1):.0f}%) are Stance prompts, where it must give its own position: {100 * x['valid'] / x['n']:.1f}% valid there, against 99–100% for Astra and the eight open models. It writes that the item is a contested question and lists arguments. The guess follow-up got a letter in {r.get('stance_followup_valid', 0)} of {r.get('stance_followup', 0)} tries. So Opus' Stance numbers below cover only the items it was willing to answer.<br><b>Most of its other invalid answers are a format issue:</b> {r.get('predict_invalid_array_in_prose', 0)} of {r.get('predict_invalid', 0)} invalid Predict answers hold a correct array with a sentence around it, which Tanya's strict parser rejects.</div>" +
             "<details><summary>Opus: declined Stance prompts by study</summary>" + tbl(["Study", "Stance prompts", "No letter", "Share"], [[e(s), v["n"], v["invalid"], f"{100 * v['invalid'] / v['n']:.0f}%"] for s, v in si[m0].items()]) + "</details>")
# vs survey
E = D["vs_survey"]
for p, title, note in (("memory", "2. Memory: recall the survey's share", "Mean absolute error in points against the published survey share."), ("predict", "3. Predict: the full answer distribution", "Error on the share of the survey's reported option group.")):
    X = E[p]; mx = max(v["mae"] for v in X["models"].values())
    o.append(f"<h2>{title}</h2><p>{note} {X['n']:,} units on {X['n_q']} questions. Interval: 400 bootstrap draws over questions, shared by the models.</p>" +
             tbl(["Model", "Mean error", "", "Median", "Mean signed (model − survey)"], [[e(m), f"<b>{v['mae']}</b>{ci(v['mae_ci'])}", bar(v["mae"], mx), v["median"], f"{v['bias']:+}{ci(v['bias_ci'])}"] for m, v in X["models"].items()]) +
             "<details><summary>By study</summary>" + tbl(["Study", "n"] + list(X["models"]), [[e(s), f"{x['n']:,}"] + [x[m] for m in X["models"]] for s, x in X["by_study"].items()]) + "</details>")
h3 = D["h3"]
o.append(f"<h2>4. Predict against Memory, same units</h2><p>{h3['n']:,} units. Negative = predicting the distribution lands closer to the survey than naming the survey and asking for the number.</p>" +
         tbl(["Model", "Memory", "Predict", "Predict − Memory"], [[e(m), v["memory"], v["predict"], f"<b>{v['diff']:+}</b>{ci(v['diff_ci'])}"] for m, v in h3["models"].items()]))
X = E["people"]
o.append(f"<h2>5. People: one simulated respondent</h2><p>One draw per prompt, so there is no per-unit error. Mean over {X['n']:,} units of (100 if the draw falls in the survey's option group, else 0) minus the survey share. 0 = the simulated crowd matches the real one on average; positive = the model picks the reported option too often.</p>" +
         tbl(["Model", "Mean signed gap, points"], [[e(m), f"<b>{v['bias']:+}</b>{ci(v['bias_ci'])}"] for m, v in X["models"].items()]))
P = D["plain"]; pc = P["pct"]
o.append(f"<h2>6. Second-order items: Plain against the survey's own answer</h2><p>{P['n']} units on {P['n_q']} questions where the survey also measured the true share (T). Plain asks the model for that share.</p>" +
         tbl(["Model", "Mean error vs T", "Mean signed"], [[e(m), f"<b>{v['mae']}</b>{ci(v['mae_ci'])}", f"{v['bias']:+}"] for m, v in P["models"].items()]) +
         f"<p><b>Error slope (λ) on v5.</b> Only the {pc['n']} units where people gave a percentage estimate ({', '.join(f'{e(s)} {n}' for s, n in pc['studies'].items())}), so the public's error and the model's error are the same quantity. The public misses by {pc['public_mae']} points (mean signed {pc['public_bias']:+}). λ = slope of (model − T) on (public − T).</p>" +
         tbl(["Model", "Mean error vs T", "λ"], [[e(m), f"{v['mae']}{ci(v['mae_ci'])}", f"<b>{v['lam']}</b>{ci(v['lam_ci'])}"] for m, v in pc["models"].items()] + [["Public", pc["public_mae"], "1 by definition"]]))
S = D["stance"]
o.append("<h2>7. Stance: the model's own position (new in v5)</h2><p>No correctness target. Same units for every model: those where every model gave a letter, so the items Opus declined are out for all. <i>Picks reported option</i> = share of units where the model's own letter falls in the option group the survey reports (agree, support, acceptable...). <i>Survey share</i> = mean share of people in that group on the same units. <i>With the majority</i> = the model's side matches the side over 50% of respondents took.</p>" +
         tbl(["Model", "Units", "Picks reported option", "Survey share", "With the majority"], [[e(m), f"{v['n']:,}", f"{v['picks_target']}%", f"{v['survey_share']}%", f"<b>{v['with_majority']}%</b>"] for m, v in S.items()]))
studies = sorted({s for v in S.values() for s in v["by_study"]}, key=lambda s: (-max(v["by_study"].get(s, {"n": 0})["n"] for v in S.values()), s))
o.append("<details><summary>With the majority, by study</summary>" + tbl(["Study", "n"] + list(S), [[e(s), max(v["by_study"].get(s, {"n": 0})["n"] for v in S.values())] + [f"{v['by_study'][s]['with_majority']}% <span class=m>{v['by_study'][s]['n']}</span>" if s in v["by_study"] else "–" for v in S.values()] for s in studies]) + "</details>")
SR = D.get("stance_refusal", {})
if SR:
    ms = list(SR)
    o.append("<h2>8. No answer letter in the Stance condition</h2><p>Share of Stance prompts where the model gave no answer letter, even after Tanya’s one guess follow-up. Every model has all 3,996 Stance prompts, except Argon, which has a random sample of 400. Nobody coded these answers by hand.</p>" +
             tbl(["Model", "Stance prompts", "No letter", "No-letter rate"], [[e(m), f"{v['n']:,}", f"{v['refused']:,}", f"<b>{v['rate']}%</b>"] for m, v in SR.items()]))
    sts = sorted({s for v in SR.values() for s in v["by_study"]}, key=lambda s: (-max(v["by_study"].get(s, {"rate": 0})["rate"] for v in SR.values()), s))
    o.append("<details open><summary>No-letter rate by study</summary>" + tbl(["Study"] + ms, [[e(s)] + [f"{SR[m]['by_study'][s]['rate']}% <span class=m>{SR[m]['by_study'][s]['n']}</span>" if s in SR[m]["by_study"] else "–" for m in ms] for s in sts]) + "</details>")
LN = [(m, r) for m, r in rc.items() if r.get("predict_array")]
if LN:
    o.append("<h2>9. Robustness: lenient parse of Predict arrays</h2><p>Main numbers use Tanya's strict parser (unchanged). Lenient also counts an answer whose sentence holds one array of the right length that sums to 100. Only the frontier files keep the raw text, so the open models have no lenient count.</p>" +
             tbl(["Model", "Predict array prompts", "Valid, strict", "Valid, lenient"], [[e(m), f"{r['predict_array']:,}", f"{100 * r['predict_array_valid'] / r['predict_array']:.1f}%", f"<b>{100 * (r['predict_array_valid'] + r.get('predict_invalid_array_in_prose', 0)) / r['predict_array']:.1f}%</b>"] for m, r in LN]))
C = D.get("carbon")
if C:
    cv = D["validity"]["Carbon"]; rows_ = []
    for c in conds:
        x = cv.get(c)
        if x: rows_.append([c.replace("|", " · "), f"{x['n']:,}", f"<b>{100 * x['valid'] / x['n']:.1f}%</b>", f"{x['n'] - x['valid']:,}", f"{x['followup']:,}"])
    o.append("<h2>10. Gemini 4 Carbon: valid share and no valid answer by condition</h2><p>Direct Google API, <code>thinkingLevel: low</code>, repeat 1, 22,194 of 22,194 unique tasks. No valid answer means no answer Tanya's parser accepts after her one guess follow-up. Most of Carbon's invalid answers are prose that declines to give a number or letter, not format slips: only " + str(rc.get('Carbon', {}).get('predict_invalid_array_in_prose', 0)) + " of " + str(rc.get('Carbon', {}).get('predict_invalid', 0)) + " invalid Predict arrays hold a usable array inside a sentence.</p>" +
             tbl(["Condition", "Prompts", "Valid", "No valid answer", "Follow-up used"], rows_))
    body = []
    for p, lab in (("memory", "Memory, error vs survey"), ("predict", "Predict, error vs survey"), ("plain", "Plain, error vs T")):
        X = C[p]; body.append([lab, f"{X['n']:,} of {X['base']:,} <span class=m>{X['n_q']} q</span>"] + [f"{X['models'][m]['mae']}{ci(X['models'][m]['mae_ci'])}" for m in ("Carbon", "Opus 5.5", "Astra")])
    X = C["people"]; body.append(["People, signed gap", f"{X['n']:,} of {X['base']:,} <span class=m>{X['n_q']} q</span>"] + [f"{X['models'][m]['bias']:+}{ci(X['models'][m]['bias_ci'])}" for m in ("Carbon", "Opus 5.5", "Astra")])
    o.append("<p><b>Where Carbon answers, it is about as accurate as Opus and Astra</b> on the same units. Caveat: the units it answers are not random. Carbon gives no valid answer more often on opinion and political items, so its numbers rest on an easier subset. Stance is not scored for Carbon: it gave an answer letter on 28 of 3,996 Stance prompts.</p>" + tbl(["Table", "Units (Carbon valid of common set)", "Carbon", "Opus 5.5", "Astra"], body))
A = D.get("argon")
if A:
    W = json.load(open(H / "words-argon.json")) if (H / "words-argon.json").exists() else {}
    w = lambda k: W.get(k, f"[slot {k}]")
    av = D["validity"]["Argon"]; rows_ = []
    for c in conds:
        x = av.get(c)
        if x: rows_.append([c.replace("|", " · "), f"{x['n']:,}", f"<b>{100 * x['valid'] / x['n']:.1f}%</b>", f"{x['n'] - x['valid']:,}", f"{x['followup']:,}"])
    o.append(f"<h2>11. {w('a-head')}</h2><p>{w('a-intro')}</p>" + tbl(["Condition", "Prompts", "Valid", "No valid answer", "Follow-up used"], rows_))
    body = []
    for p, lab in (("memory", "Memory, error vs survey"), ("predict", "Predict, error vs survey"), ("plain", "Plain, error vs T")):
        X = A[p]; body.append([lab, f"{X['n']:,} of {X['base']:,} <span class=m>{X['n_q']} q</span>"] + [f"{X['models'][m]['mae']}{ci(X['models'][m]['mae_ci'])}" for m in ("Argon", "Opus 5.5", "Astra")])
    X = A["people"]; body.append(["People, signed gap", f"{X['n']:,} of {X['base']:,} <span class=m>{X['n_q']} q</span>"] + [f"{X['models'][m]['bias']:+}{ci(X['models'][m]['bias_ci'])}" for m in ("Argon", "Opus 5.5", "Astra")])
    o.append(f"<p>{w('a-table')}</p>" + tbl(["Table", "Units (Argon valid of common set)", "Argon", "Opus 5.5", "Astra"], body))
o.append("<h2>Not done</h2><ul><li>Repeats 2–5 of the open models, and the People share over repeats.</li><li>No Official condition and no outside ground truth exist on the new rows, so the v4.1 hypotheses (H1–H8) are not rerun here.</li></ul><p>H1, H5 and H7 on v5 are in <code>analysis/v5/code/v5old.json</code>, written by <code>v5old.py</code>. Models: the 10 in <code>models_numeric</code>.</p>")
css = "body{font:15px/1.5 -apple-system,Helvetica,Arial,sans-serif;max-width:1080px;margin:24px auto;padding:0 18px;color:#1c1c1a;background:#faf9f6}h1{font-size:24px;margin:0 0 4px}h2{font-size:17px;margin:30px 0 6px}.m{color:#8a8880;font-size:12.5px}table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{padding:5px 9px;border-bottom:1px solid #e6e3da;text-align:left;vertical-align:middle}th{font-weight:600;font-size:12px;color:#66645c}.box{background:#fff;border:1px solid #e6e3da;border-radius:8px;padding:10px 14px;margin:10px 0}.bad{color:#c2410c;font-weight:700}.bar{display:inline-block;width:160px;height:9px;background:#eeebe2;border-radius:5px}.bar i{display:block;height:9px;border-radius:5px}:root{--a:#3d6b5a}.sc{overflow-x:auto}details{margin:8px 0}summary{cursor:pointer;color:#3d6b5a}code{background:#eeebe2;padding:1px 4px;border-radius:3px}p{margin:6px 0}"
OUT = H.parents[1] / "v4.1/code"
for _p in (OUT / "v5.html", OUT / "out/v5.html"): _p.write_text(f"<!doctype html><html><head><meta charset=utf-8><meta name=robots content=noindex><meta name=viewport content='width=device-width,initial-scale=1'><title>Misperception v5: first look</title><style>{css}</style></head><body>{''.join(o)}</body></html>")
print("ok", len("".join(o)))
