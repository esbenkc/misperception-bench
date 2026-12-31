# Benchmark block main.bench. Score 1 = Predict prompt vs survey share H on v5, repeat 1.
# Score 2 = adjusted gap slope from analysis/paper/data/fig1.json (v4.1 set A). Writes bench.json. No model calls. Run: python3 bench.py
import json, sys, re, collections, pathlib, random, math, csv, hashlib
W = pathlib.Path(__file__).resolve().parent
REPO = W.parents[2]
FR = REPO / "results/v5/frontier"
sys.path.insert(0, str(REPO / "scripts/v5"))
from prompts import inventory
from worker import selected
tasks = json.loads((REPO / "results/v5/tasks.json").read_bytes())
targets = json.loads((REPO / "results/v5/targets.json").read_text())
rows = {r["unit_id"]: r for r in inventory()}
lk = collections.defaultdict(dict)
for i, t in enumerate(tasks):
    for u in t["records"]: lk[u][t["prompt"]] = i
OPEN = [("GLM", "or-glm-5.3-flash"), ("DeepSeek", "or-deepseek-v4.1-flash"), ("gpt-oss-120B", "or-gpt-oss-120b"), ("gpt-oss-20B", "gpt-oss-20b"),
        ("Qwen4", "qwen4-35b-a3b"), ("SEA-LION", "sea-lion-v5-9b"), ("LFM2.5", "lfm2.5-24b-a2b"), ("Nemotron", "nemotron-3.5-bolt-e4b")]
FRONT = [("Opus 5.5", FR / "opus-5.5.jsonl"), ("Astra 6.3", FR / "astra-6.3.jsonl"), ("Gemini 4 Carbon", FR / "carbon-4.jsonl"),
         ("Gemini 4 Argon", FR / "argon-4.jsonl")]
ans = {}
for m, p in FRONT:
    a = {}
    for l in p.open():
        if not l.endswith("\n"): continue
        r = json.loads(l)
        if r["repeat"] != 1 or r["task"] in a: continue
        a[r["task"]] = selected(r, tasks[r["task"]])[0]
    ans[m] = a
csv.field_size_limit(10**9)
for n, k in OPEN: ans[n] = {}
for r in csv.DictReader(open(REPO / "results/v5/combined.csv", encoding="utf-8-sig")):
    if r["id"].startswith("v4"): continue
    tid = r.get("predict_task") or ""
    if not tid.startswith("v5/"): continue
    i = int(tid[3:]); resp = json.loads(r["predict_response"] or "{}")
    for n, k in OPEN:
        if i in ans[n] or k not in resp: continue
        x = resp[k][0] if resp[k] else None
        ans[n][i] = None if x is None else (x if isinstance(x, list) else [x])
MODELS = [m for m, _ in FRONT] + [n for n, _ in OPEN]
H = lambda u: float(rows[u]["human_response_pct"])
Q = lambda u: rows[u]["question_id"]
def val(m, u):
    i = lk[u].get("predict")
    if i is None or ans[m].get(i) is None: return None
    v, t, tg = ans[m][i], tasks[i], targets[u]
    if "letters" in t: return None
    if "size" in t: return float(sum(v[j] for j in tg)) if tg else None
    return float(v[0])
def flat(u):
    t = tasks[lk[u]["predict"]]; tg = targets[u]
    return 100.0 * len(tg) / t["size"] if "size" in t and tg else 50.0
def scorable(u):
    i = lk[u].get("predict")
    if i is None: return False
    t = tasks[i]
    return "letters" not in t and (("size" in t and bool(targets[u])) or "size" not in t)
U = [u for u in rows if scorable(u)]
byq = collections.defaultdict(list)
for u in U: byq[Q(u)].append(u)
def loo(u):
    o = [H(x) for x in byq[Q(u)] if x != u]
    return sum(o) / len(o) if o else None
# bare zeros on numeric predict tasks
zero = {}
for m in MODELS:
    nn = [i for i, v in ans[m].items() if v is not None and tasks[i]["prompt"] == "predict" and "size" not in tasks[i] and "letters" not in tasks[i]]
    az = [i for i, v in ans[m].items() if v is not None and tasks[i]["prompt"] == "predict" and "size" in tasks[i]]
    zero[m] = dict(numeric_n=len(nn), numeric_zero=sum(ans[m][i][0] == 0 for i in nn), array_n=len(az))
V = {m: {u: val(m, u) for u in U} for m in MODELS}
cover = {m: sum(V[m][u] is not None for u in U) for m in MODELS}
UNRANKED = {"Gemini 4 Carbon": "answers %d of %d units (refuses or writes prose); scored on its own subset only", 
            "LFM2.5": "bare-zero run fault (cause not confirmed)", "Nemotron": "bare-zero run fault (cause not confirmed)"}
RANKED = [m for m in MODELS if m not in UNRANKED]
C = [u for u in U if all(V[m][u] is not None for m in RANKED)]
def mae(pred, us): 
    d = [abs(pred(u) - H(u)) for u in us]; return sum(d) / len(d)
def boot(us, f, n=1000, seed=8101):
    by = collections.defaultdict(list)
    for u in us: by[Q(u)].append(u)
    qs = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n):
        s = [u for q in rng.choices(qs, k=len(qs)) for u in by[q]]; out.append(f(s))
    out.sort(); return [round(out[int(.025 * n)], 2), round(out[int(.975 * n) - 1], 2)]
def block(m, us):
    e = {u: abs(V[m][u] - H(u)) for u in us}; ef = {u: abs(flat(u) - H(u)) for u in us}
    L = [u for u in us if loo(u) is not None]; el = {u: abs(loo(u) - H(u)) for u in L}
    S = lambda a, s: sum(a[u] for u in s) / len(s)
    return dict(n=len(us), n_q=len({Q(u) for u in us}), mae=round(S(e, us), 2), mae_ci=boot(us, lambda s: S(e, s)),
                flat_mae=round(S(ef, us), 2), skill_flat=round(100 * (1 - S(e, us) / S(ef, us)), 1),
                skill_flat_ci=boot(us, lambda s: 100 * (1 - S(e, s) / S(ef, s))),
                loo_n=len(L), loo_n_q=len({Q(u) for u in L}), loo_mae=round(S(el, L), 2), model_mae_on_loo=round(S(e, L), 2),
                skill_loo=round(100 * (1 - S(e, L) / S(el, L)), 1), skill_loo_ci=boot(L, lambda s: 100 * (1 - S(e, s) / S(el, s))))
B = dict(commit="v5", prompt="predict", reference="survey share H (human_response_pct)", repeat=1,
         units_scorable=len(U), questions_scorable=len(byq), units_common=len(C), questions_common=len({Q(u) for u in C}),
         studies_common=len({rows[u]["study"] for u in C}), countries_common=len({rows[u]["country"] for u in C}),
         ranked=RANKED, coverage=cover, zero=zero, models={})
for m in RANKED: B["models"][m] = dict(ranked=True, **block(m, C))
for m in UNRANKED:
    own = [u for u in U if V[m][u] is not None]
    d = dict(ranked=False, why=UNRANKED[m] % (len(own), len(U)) if "%d" in UNRANKED[m] else UNRANKED[m], own=block(m, own))
    sub = [u for u in C if V[m][u] is not None]
    d["same_units"] = {k: dict(n=len(sub), mae=round(mae(lambda u, k=k: V[k][u], sub), 2)) for k in [m] + RANKED}
    # rule variant: a missing answer is scored as the flat guess
    allu = C; d["missing_as_flat"] = dict(n=len(allu), mae=round(mae(lambda u: V[m][u] if V[m][u] is not None else flat(u), allu), 2))
    B["models"][m] = d
# noise floor: sampling error of H where the inventory gives n
nf = [u for u in C if (rows[u].get("n") or "").replace(",", "").strip().isdigit() and int(rows[u]["n"].replace(",", "")) > 0]
if nf:
    exp = [100 * math.sqrt(2 / math.pi) * math.sqrt(max(H(u), 0.0) * max(100 - H(u), 0.0) / 1e4 / int(rows[u]["n"].replace(",", ""))) for u in nf]
    B["noise_floor"] = dict(units_with_n=len(nf), of=len(C), expected_abs_sampling_error=round(sum(exp) / len(exp), 2),
                            median_n=sorted(int(rows[u]["n"].replace(",", "")) for u in nf)[len(nf) // 2],
                            note="simple random sampling, no design effect; a lower bound on the floor")
B["by_type"] = {}
for k in ("analysis_role", "output_data_type"):
    g = collections.defaultdict(list)
    for u in C: g[rows[u][k]].append(u)
    B["by_type"][k] = {a: dict(n=len(us), flat=round(mae(flat, us), 2), **{m: round(mae(lambda u, m=m: V[m][u], us), 2) for m in RANKED}) for a, us in g.items()}
f1 = json.load(open(REPO / "analysis/paper/data/fig1.json"))
B["score2"] = dict(source="analysis/paper/data/fig1.json", release="v4.1", set="A", questions=f1["questions"], records=f1["records"],
                   models={m: dict(gap_adj=x["gap_adj"], gap_adj_ci=x["gap_adj_ci"], excl0=x["gap_adj_excl0"], n_gap=x["n_gap"], group=x["group"], mark=x["mark"]) for m, x in f1["models"].items()})
B["name_check"] = sorted(set(f1["models"]) ^ set(MODELS))
json.dump(dict(main=dict(bench=B)), open(pathlib.Path(__file__).parent / "bench.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: B[k] for k in B if k not in ("models", "score2", "by_type")}, indent=0))
for m, x in B["models"].items(): print(m, json.dumps(x))
print(json.dumps(B["by_type"]))
