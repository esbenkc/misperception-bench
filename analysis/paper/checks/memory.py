import json, sys, collections, pathlib, random, csv
REPO = pathlib.Path(__file__).resolve().parents[3]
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
        ("Qwen4", "qwen4-35b-a3b"), ("SEA-LION", "sea-lion-v5-9b")]
FRONT = [("Opus 5.5", FR / "opus-5.5.jsonl"), ("Astra 6.3", FR / "astra-6.3.jsonl"), ("Gemini 4 Argon", FR / "argon-4.jsonl")]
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
    for c in ("predict", "memory"):
        tid = r.get(c + "_task") or ""
        if not tid.startswith("v5/"): continue
        i = int(tid[3:]); resp = json.loads(r[c + "_response"] or "{}")
        for n, k in OPEN:
            if i in ans[n] or k not in resp: continue
            x = resp[k][0] if resp[k] else None
            ans[n][i] = None if x is None else (x if isinstance(x, list) else [x])
MODELS = [m for m, _ in FRONT] + [n for n, _ in OPEN]
H = lambda u: float(rows[u]["human_response_pct"]); Q = lambda u: rows[u]["question_id"]
def val(m, u, p):
    i = lk[u].get(p)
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
    t = tasks[i]; return "letters" not in t and (("size" in t and bool(targets[u])) or "size" not in t)
U = [u for u in rows if scorable(u)]
P = {m: {u: val(m, u, "predict") for u in U} for m in MODELS}
M = {m: {u: val(m, u, "memory") for u in U} for m in MODELS}
C = [u for u in U if all(P[m][u] is not None for m in MODELS)]
if __name__ == "__main__":
    def skill(m, us):
        e = sum(abs(P[m][u] - H(u)) for u in us); f = sum(abs(flat(u) - H(u)) for u in us)
        return 100 * (1 - e / f)
    def boot(us, f, n=1000, seed=8663):
        by = collections.defaultdict(list)
        for u in us: by[Q(u)].append(u)
        qs = sorted(by); rng = random.Random(seed); out = []
        for _ in range(n):
            s = [u for q in rng.choices(qs, k=len(qs)) for u in by[q]]
            try: out.append(f(s))
            except ZeroDivisionError: pass
        out.sort(); k = len(out); return [round(out[int(.025 * k)], 1), round(out[int(.975 * k) - 1], 1)]
    def blk(m, us):
        return dict(n=len(us), n_q=len({Q(u) for u in us}), skill=round(skill(m, us), 1), ci=boot(us, lambda s: skill(m, s)),
                    mae=round(sum(abs(P[m][u] - H(u)) for u in us) / len(us), 2), flat_mae=round(sum(abs(flat(u) - H(u)) for u in us) / len(us), 2))
    rem = lambda m, u, th: M[m][u] is not None and abs(M[m][u] - H(u)) <= th
    D = dict(plan_sha256="80f0ea08a766e077699c15d00c24d9b80a053a43df246c42c6dbf36341d4086c", commit="65f745d", units_common=len(C), base={m: blk(m, C) for m in MODELS})
    assert len(C) == 5548, len(C)
    D["memory_valid"] = {m: sum(M[m][u] is not None for u in C) for m in MODELS}
    D["a1_own"] = {}
    for th in (1.0, 2.0, 5.0):
        D["a1_own"][str(th)] = {}
        for m in MODELS:
            keep = [u for u in C if not rem(m, u, th)]
            d = blk(m, keep) if th == 2.0 else dict(n=len(keep), skill=round(skill(m, keep), 1))
            d["removed"] = len(C) - len(keep); d["removed_pct"] = round(100 * (len(C) - len(keep)) / len(C), 1)
            D["a1_own"][str(th)][m] = d
    anyrem = [u for u in C if any(rem(m, u, 2.0) for m in MODELS)]
    keep = [u for u in C if u not in set(anyrem)]
    D["a2_any"] = dict(removed=len(anyrem), kept=len(keep), models={m: blk(m, keep) for m in MODELS})
    # predict also exact?  share of units with predict within 2 for comparison
    D["predict_within2_pct"] = {m: round(100 * sum(abs(P[m][u] - H(u)) <= 2 for u in C) / len(C), 1) for m in MODELS}
    D["memory_within2_pct"] = {m: round(100 * sum(rem(m, u, 2.0) for u in C) / len(C), 1) for m in MODELS}
    def ybin(u):
        y = rows[u]["survey_year"]
        if not y.isdigit(): return "no year"
        y = int(y); return "<=2023" if y <= 2023 else str(y)
    g = collections.defaultdict(list)
    for u in C: g[ybin(u)].append(u)
    D["b_year"] = {}
    for b in sorted(g):
        us = g[b]; st = collections.Counter(rows[u]["study"] for u in us)
        D["b_year"][b] = dict(n=len(us), n_q=len({Q(u) for u in us}), studies=dict(st.most_common()), models={m: blk(m, us) for m in MODELS} if len(us) >= 30 else {})
    g = collections.defaultdict(list)
    for u in C: g[rows[u]["study"]].append(u)
    D["by_study"] = {s: dict(n=len(us), years=sorted({rows[u]["survey_year"] for u in us}), skill={m: round(skill(m, us), 1) for m in MODELS}) for s, us in g.items()}
    json.dump(D, open(pathlib.Path(__file__).parent / "mem.json", "w"), indent=1, ensure_ascii=False)
    pr = lambda d: " ".join(f"{m[:8]}:{d[m]['skill']}" + (str(d[m].get('ci','')) ) for m in MODELS)
    print("base", pr(D["base"])); print("memvalid", D["memory_valid"]); print("mem<=2%", D["memory_within2_pct"]); print("pred<=2%", D["predict_within2_pct"])
    for th in D["a1_own"]: print("a1", th, " ".join(f"{m[:8]}:{x['skill']}(-{x['removed_pct']}%)" for m, x in D["a1_own"][th].items()))
    print("a1 2.0 ci", pr(D["a1_own"]["2.0"]))
    print("a2", D["a2_any"]["removed"], D["a2_any"]["kept"], pr(D["a2_any"]["models"]))
    for b, x in D["b_year"].items(): print("year", b, x["n"], x["n_q"], x["studies"], pr(x["models"]) if x["models"] else "")
    for s, x in D["by_study"].items(): print(s, x["n"], x["years"][:3], x["skill"])
