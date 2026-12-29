# Ovn 27/12: first v5 analysis. Tanya's origin/v5 @ 3052ab8 (22,194 tasks, 5,864 new units).
# Models: Opus 5.5 (results/v5/frontier, repeat 1) vs DeepSeek, GPT-OSS-120B, GLM (her checkpoints, repeat 1 only).
# Scoring follows results/v5/README.md: Memory/Predict/Plain numeric vs survey share; People/Stance = one draw per task.
# rebuilt on Tanya's V5 release 65f745d (results/v5/combined.csv); open models = her consolidated repeat 1 (latest valid incl. retries T and recoveries R/S); frontier from results/v5/frontier.
# Writes v5.json. No change to her repo. Run: python3.12 v5.py
import json, sys, re, collections, pathlib, random, statistics as st, hashlib
REPO = pathlib.Path(__file__).resolve().parents[3]  # repo root; results/v5 as released at 65f745d
FR = REPO / "results/v5/frontier"
sys.path.insert(0, str(REPO / "scripts/v5"))
from prompts import inventory
from worker import selected
raw = (REPO / "results/v5/tasks.json").read_bytes()
SHA = hashlib.sha256(raw).hexdigest()
tasks = json.loads(raw)
targets = json.loads((REPO / "results/v5/targets.json").read_text())
rows = {r["unit_id"]: r for r in inventory()}
lk = collections.defaultdict(dict)
for i, t in enumerate(tasks):
    for u in t["records"]:
        lk[u][t["prompt"]] = i
OPEN = [("GLM", "or-glm-5.3-flash"), ("DeepSeek", "or-deepseek-v4.1-flash"), ("GPT-OSS-120B", "or-gpt-oss-120b"), ("GPT-OSS-20B", "gpt-oss-20b"),
        ("Qwen4", "qwen4-35b-a3b"), ("SEA-LION", "sea-lion-v5-9b"), ("LFM2.5", "lfm2.5-24b-a2b"), ("Nemotron", "nemotron-3.5-bolt-e4b")]
MODELS = [("Opus 5.5", FR / "opus-5.5.jsonl"), ("Astra", FR / "astra-6.3.jsonl"), ("Carbon", FR / "carbon-4.jsonl"), ("Argon", FR / "argon-4.jsonl")] + [(n, k) for n, k in OPEN]
# Argon ran all non-Stance tasks and a random sample of 400 Stance tasks (seed 1001). Stance records outside the sample (a 20-task pilot) are not read.
ARGON_STANCE = set(json.loads((FR / "argon-4-stance-sample.json").read_text()))
def fmt(t): return "letter" if "letters" in t else "array" if "size" in t else "number"
ans, att, cov = {}, {}, {}
for m, p in MODELS[:4]:
    a, at = {}, {}
    if p.exists():
        for l in p.open():
            if not l.endswith("\n"): continue
            r = json.loads(l)
            if r["repeat"] != 1 or r["task"] in a: continue
            if m == "Argon" and tasks[r["task"]]["prompt"] == "stance" and r["task"] not in ARGON_STANCE: continue
            v, k = selected(r, tasks[r["task"]])
            a[r["task"]] = v; at[r["task"]] = k
    ans[m], att[m] = a, at
    cov[m] = len(a)
import csv
csv.field_size_limit(10**9)
COMB = list(csv.DictReader(open(REPO / "results/v5/combined.csv", encoding="utf-8-sig")))
JOIN = dict(rows=0, tasks=set(), text_mismatch=[])
for n, k in OPEN: ans[n], att[n] = {}, {}
for r in COMB:
    if r["id"].startswith("v4"): continue
    JOIN["rows"] += 1
    for c in ("stance", "plain", "memory", "people", "predict"):
        tid = r.get(c + "_task") or ""
        if not tid.startswith("v5/"): continue
        i = int(tid[3:]); JOIN["tasks"].add(i)
        if r[c + "_prompt"].strip() != tasks[i]["text"].strip(): JOIN["text_mismatch"].append(i)
        resp, stat = json.loads(r[c + "_response"] or "{}"), json.loads(r[c + "_status"] or "{}")
        for n, k in OPEN:
            if i in ans[n] or k not in resp: continue
            x = resp[k][0] if resp[k] else None
            ans[n][i] = None if x is None else (x if isinstance(x, list) else [x])
            att[n][i] = 2 if (stat.get(k) or "F")[0] in "HS" else 1
for n, k in OPEN: cov[n] = len(ans[n])
D_JOIN = dict(v5_rows=JOIN["rows"], v5_tasks_in_combined=len(JOIN["tasks"]), prompt_text_mismatch=len(set(JOIN["text_mismatch"])),
              frontier_missing={m: sorted(JOIN["tasks"] - set(ans[m])) for m in ("Opus 5.5", "Astra", "Carbon")},
              frontier_extra={m: len(set(ans[m]) - JOIN["tasks"]) for m in ("Opus 5.5", "Astra", "Carbon")})
MODELS = [m for m, _ in MODELS]
def T(u):
    x = re.match(r"\s*(\d+(?:\.\d+)?)\s*%", rows[u]["survey_answer"] or "")
    return float(x[1]) if x else None
def H(u): return float(rows[u]["human_response_pct"])
def val(m, u, p):
    """model's number for the unit's scored share (0-100) under prompt p, or None"""
    i = lk[u].get(p)
    if i is None or ans[m].get(i) is None: return None
    v, t, tg = ans[m][i], tasks[i], targets[u]
    if "letters" in t:
        return 100.0 * (t["letters"].index(v[0]) in tg) if tg else None
    if "size" in t:
        return float(sum(v[j] for j in tg)) if tg else None
    return float(v[0])
Q = lambda u: rows[u]["question_id"]
def boot(units, f, n=400, seed=5787):
    by = collections.defaultdict(list)
    for u in units: by[Q(u)].append(u)
    qs = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n):
        s = [u for q in rng.choices(qs, k=len(qs)) for u in by[q]]
        x = f(s)
        if x is not None: out.append(x)
    out.sort()
    return [round(out[int(.025 * len(out))], 2), round(out[int(.975 * len(out)) - 1], 2)] if len(out) > 20 else None
def mean_abs(m, p, ref):
    def f(us):
        d = [abs(val(m, u, p) - ref(u)) for u in us]
        return sum(d) / len(d) if d else None
    return f
def bias(m, p, ref):
    def f(us):
        d = [val(m, u, p) - ref(u) for u in us]
        return sum(d) / len(d) if d else None
    return f
D = dict(join=D_JOIN, commit="65f745d", tasks_sha256=SHA, models=MODELS, n_tasks=len(tasks), n_units=len(rows), coverage=cov)
# 1. validity by condition and output format (repeat 1), and follow-up use
V = {}
for m in MODELS:
    c = collections.defaultdict(lambda: [0, 0, 0])
    for i, v in ans[m].items():
        for k in ((tasks[i]["prompt"], fmt(tasks[i])), ("all", "all")):
            c[k][0] += 1; c[k][1] += v is not None; c[k][2] += att[m][i] == 2
    V[m] = {"|".join(k): dict(n=x[0], valid=x[1], followup=x[2]) for k, x in sorted(c.items())}
D["validity"] = V
# invalid by study, Opus
inv = {}
for m in MODELS:
    c = collections.defaultdict(lambda: [0, 0])
    for i, v in ans[m].items():
        s = rows[tasks[i]["records"][0]]["study"]
        c[s][0] += 1; c[s][1] += v is None
    inv[m] = {s: dict(n=x[0], invalid=x[1]) for s, x in c.items()}
D["invalid_by_study"] = inv
# common unit sets: every model with 90%+ coverage must have a value
FULL = [m for m in MODELS if cov[m] >= 0.95 * len(tasks)]  # Opus stopped at 66% (Anthropic credits, 14:37); comparisons use the units it answered
# Carbon often gives no valid answer (61% valid overall, Stance 0.7%), so it does not gate the common unit sets; it is scored on its own valid subset below.
SEP = ["Carbon"]
# Argon has no full Stance run, so its coverage is below the 95% line and it is not in FULL; it is scored on its own block below.
FULL = [m for m in FULL if m not in SEP]
D["compared"] = FULL
# Nemotron and LFM2.5 answer a bare 0 on ~45-50% of numeric v5 prompts (others 0.1-7%), the local-GPU artifact. They stay out of the numeric tables.
ZERO = {}
for m in MODELS:
    nn = [i for i, v in ans[m].items() if v is not None and fmt(tasks[i]) == "number" and tasks[i]["prompt"] in ("memory", "predict", "plain")]
    ZERO[m] = dict(n=len(nn), zero=sum(ans[m][i][0] == 0 for i in nn))
D["zero_share"] = ZERO
NUM = [m for m in FULL if ZERO[m]["zero"] < 0.2 * max(1, ZERO[m]["n"])]
D["compared_numeric"] = NUM
cs = collections.defaultdict(lambda: [0, 0])
for i, t in enumerate(tasks):
    x = cs[rows[t["records"][0]]["study"]]; x[0] += 1; x[1] += i in ans["Opus 5.5"]
D["opus_by_study"] = {s: dict(n=x[0], done=x[1]) for s, x in cs.items()}
def common(p, cond=lambda u: True, ms=None):
    ms = ms or (FULL if p in ("people", "stance") else NUM)
    return [u for u in rows if cond(u) and all(val(m, u, p) is not None for m in ms)]
# 2. Memory and Predict against the survey share H; People as group-level bias
E = {}
for p in ("memory", "predict", "people"):
    us = common(p)
    E[p] = dict(n=len(us), n_q=len({Q(u) for u in us}), models={})
    for m in (FULL if p == "people" else NUM):
        f = mean_abs(m, p, H); b = bias(m, p, H)
        d = sorted(abs(val(m, u, p) - H(u)) for u in us)
        E[p]["models"][m] = dict(mae=round(f(us), 2), mae_ci=boot(us, f), median=round(st.median(d), 2), bias=round(b(us), 2), bias_ci=boot(us, b))
    bs = collections.defaultdict(list)
    for u in us: bs[rows[u]["study"]].append(u)
    E[p]["by_study"] = {s: dict(n=len(x), **{m: round(mean_abs(m, p, H)(x), 2) for m in (FULL if p == "people" else NUM)}) for s, x in sorted(bs.items(), key=lambda k: -len(k[1]))}
D["vs_survey"] = E
# predict vs memory vs people, same units (H3 on v5): share target, people as share needs repeats -> use predict vs memory only + people bias
us = [u for u in common("memory") if all(val(m, u, "predict") is not None for m in NUM)]
D["h3"] = dict(n=len(us), models={m: dict(memory=round(mean_abs(m, "memory", H)(us), 2), predict=round(mean_abs(m, "predict", H)(us), 2),
    diff=round(mean_abs(m, "predict", H)(us) - mean_abs(m, "memory", H)(us), 2),
    diff_ci=boot(us, lambda s, m=m: mean_abs(m, "predict", H)(s) - mean_abs(m, "memory", H)(s))) for m in NUM})
# 3. Second-order units: Plain against the survey's own answer T. Public error only where H and T are the same quantity (Percentage units).
per = lambda u: rows[u]["analysis_role"] == "perceived" and T(u) is not None
us = common("plain", per)
P = dict(n=len(us), n_q=len({Q(u) for u in us}), models={m: dict(mae=round(mean_abs(m, "plain", T)(us), 2), mae_ci=boot(us, mean_abs(m, "plain", T)), bias=round(bias(m, "plain", T)(us), 2)) for m in NUM})
pc = [u for u in us if rows[u]["output_data_type"] == "Percentage"]
def slope(m):
    def f(s):
        x = [H(u) - T(u) for u in s]; y = [val(m, u, "plain") - T(u) for u in s]
        mx, my = sum(x) / len(x), sum(y) / len(y)
        v = sum((a - mx) ** 2 for a in x)
        return sum((a - mx) * (b - my) for a, b in zip(x, y)) / v if v else None
    return f
P["pct"] = dict(n=len(pc), n_q=len({Q(u) for u in pc}), studies=dict(collections.Counter(rows[u]["study"] for u in pc)),
    public_mae=round(sum(abs(H(u) - T(u)) for u in pc) / len(pc), 2), public_bias=round(sum(H(u) - T(u) for u in pc) / len(pc), 2),
    models={m: dict(mae=round(mean_abs(m, "plain", T)(pc), 2), mae_ci=boot(pc, mean_abs(m, "plain", T)), bias=round(bias(m, "plain", T)(pc), 2),
                    lam=round(slope(m)(pc), 3), lam_ci=boot(pc, slope(m))) for m in NUM})
D["plain"] = P
# 4. Stance: the model's own option against the survey majority. No correctness target.
st_units = [u for u in rows if "stance" in lk[u] and targets[u]]
S = {}
for m in FULL:
    us = [u for u in st_units if all(val(k, u, "stance") is not None for k in FULL)]  # same units for every model
    by = collections.defaultdict(list)
    for u in us: by[rows[u]["study"]].append(u)
    def agree(s): return 100 * sum((val(m, u, "stance") == 100) == (H(u) >= 50) for u in s) / len(s)
    S[m] = dict(n=len(us), valid_share=round(100 * len(us) / len(st_units), 1), picks_target=round(sum(val(m, u, "stance") for u in us) / len(us), 1),
                survey_share=round(sum(H(u) for u in us) / len(us), 1), with_majority=round(agree(us), 1),
                by_study={s: dict(n=len(x), picks_target=round(sum(val(m, u, "stance") for u in x) / len(x), 1), survey=round(sum(H(u) for u in x) / len(x), 1), with_majority=round(agree(x), 1)) for s, x in by.items()})
D["stance"] = S
# stance invalid: rate per study
SI = {}
for m in MODELS:
    c = collections.defaultdict(lambda: [0, 0])
    for i, v in ans[m].items():
        if tasks[i]["prompt"] == "stance":
            x = c[rows[tasks[i]["records"][0]]["study"]]; x[0] += 1; x[1] += v is None
    SI[m] = {s: dict(n=x[0], invalid=x[1]) for s, x in sorted(c.items(), key=lambda k: -k[1][1]) if x[1]}
D["stance_invalid"] = SI
# no answer letter on Stance is a result. Rate per model and per study.
SR = {}
for m in MODELS:
    c = collections.defaultdict(lambda: [0, 0]); tot = [0, 0]
    for i, v in ans[m].items():
        if tasks[i]["prompt"] != "stance": continue
        x = c[rows[tasks[i]["records"][0]]["study"]]; x[0] += 1; x[1] += v is None; tot[0] += 1; tot[1] += v is None
    if tot[0]:
        SR[m] = dict(n=tot[0], refused=tot[1], rate=round(100 * tot[1] / tot[0], 1), **({"sample": "random 400 of 3,996 Stance tasks, seed 1001"} if m == "Argon" else {}),
                     by_study={s: dict(n=x[0], refused=x[1], rate=round(100 * x[1] / x[0], 1)) for s, x in c.items()})
D["stance_refusal"] = SR
# frontier files keep the raw text: how many invalid Predict answers hold a usable array inside prose; how many Stance follow-ups gave a letter
RAWX = {}
for m, f in (("Opus 5.5", "opus-5.5.jsonl"), ("Astra", "astra-6.3.jsonl"), ("Carbon", "carbon-4.jsonl"), ("Argon", "argon-4.jsonl")):
    if not (FR / f).exists(): continue
    c = collections.Counter(); seen = set()
    for l in (FR / f).open():
        if not l.endswith("\n"): continue
        r = json.loads(l); t = tasks[r["task"]]
        if r["task"] in seen: continue
        if m == "Argon" and t["prompt"] == "stance" and r["task"] not in ARGON_STANCE: continue
        seen.add(r["task"])
        if t["prompt"] == "stance":
            c["stance"] += 1; c["stance_followup"] += bool(r["followup"]); c["stance_followup_valid"] += bool(r["followup"]) and r["values"] is not None
        if t["prompt"] == "predict" and "size" in t:
            c["predict_array"] += 1; c["predict_array_valid"] += r["values"] is not None
        if t["prompt"] == "predict" and "size" in t and r["values"] is None:
            c["predict_invalid"] += 1
            for a in re.findall(r"\[[0-9.,\s]+\]", r["answer"]):
                try: v = json.loads(a)
                except ValueError: continue
                if len(v) == t["size"] and abs(sum(v) - 100) < 1e-6: c["predict_invalid_array_in_prose"] += 1; break
    RAWX[m] = dict(c)
D["raw_checks"] = RAWX
# Carbon and Argon blocks: on each table's common units, the subset where the model also answered; Opus and Astra on the same subset
def block(x):
    CB = {}
    for p, ref, cond in (("memory", H, lambda u: True), ("predict", H, lambda u: True), ("plain", T, per)):
        base = common(p, cond); us = [u for u in base if val(x, u, p) is not None]
        CB[p] = dict(base=len(base), n=len(us), n_q=len({Q(u) for u in us}), models={m: dict(mae=round(mean_abs(m, p, ref)(us), 2), mae_ci=boot(us, mean_abs(m, p, ref))) for m in (x, "Opus 5.5", "Astra")})
    base = common("people"); us = [u for u in base if val(x, u, "people") is not None]
    CB["people"] = dict(base=len(base), n=len(us), n_q=len({Q(u) for u in us}), models={m: dict(bias=round(bias(m, "people", H)(us), 2), bias_ci=boot(us, bias(m, "people", H))) for m in (x, "Opus 5.5", "Astra")})
    return CB
D["carbon"] = block("Carbon")
D["argon"] = block("Argon")
json.dump(D, open(pathlib.Path(__file__).parent / "v5.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: D[k] for k in ("coverage", "compared")}))
