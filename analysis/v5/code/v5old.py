# Old hypotheses re-tested on the v5 rows (Tanya 65f745d). Imports v5.py state; writes v5old.json.
# Only tests against H run here (v5 rows have no T except 121 second-order Percentage units). Same seed family, cluster bootstrap over question_id.
import json, math, random, collections, pathlib
src = open(pathlib.Path(__file__).parent / "v5.py").read().split("D = dict(join")[0]
exec(src)
FULLM = [m for m in MODELS if cov[m] >= 0.95 * len(tasks)]
ZEROS = {}
for m in MODELS:
    nn = [i for i, v in ans[m].items() if v is not None and fmt(tasks[i]) == "number" and tasks[i]["prompt"] in ("memory", "predict", "plain")]
    ZEROS[m] = sum(ans[m][i][0] == 0 for i in nn) / max(1, len(nn))
# Argon has no full Stance run, so it is below the 95% coverage line, but it ran every Memory task, and H1, H5 and H7 read only the Memory prompt.
NUMM = [m for m in MODELS if (m in FULLM or m == "Argon") and ZEROS[m] < 0.2]  # includes Carbon (its numeric answers are not bare zeros); Carbon flagged by its own n
SEED = 6359; B = 1000
lg = lambda p: math.log(min(max(p, .5), 99.5) / (100 - min(max(p, .5), 99.5)))
def ci(xs):
    xs = sorted(x for x in xs if x is not None)
    return [round(xs[int(.025 * len(xs))], 3), round(xs[int(.975 * len(xs)) - 1], 3)] if len(xs) > 50 else None
def cboot(items, qof, f):
    by = collections.defaultdict(list)
    for it in items: by[qof(it)].append(it)
    qs = sorted(by); rng = random.Random(SEED); out = []
    for _ in range(B):
        out.append(f([it for q in rng.choices(qs, k=len(qs)) for it in by[q]]))
    return ci(out)
R = dict(commit="65f745d", models_numeric=NUMM, zero_share={m: round(ZEROS[m], 3) for m in MODELS}, coverage=cov)
# H1: country spread, Memory prompt, log-odds and points, keys = (question, year, option) with >=5 distinct countries
keys = collections.defaultdict(list)
for u, r in rows.items(): keys[(r["question_id"], r["survey_year"], r["response_option"])].append(u)
K = [v for v in keys.values() if len({rows[u]["country"] for u in v}) >= 5 and len({rows[u]["country"] for u in v}) == len(v)]
def var(x):
    m = sum(x) / len(x); return sum((a - m) ** 2 for a in x) / (len(x) - 1)
H1 = dict(n_keys=len(K), n_questions=len({rows[v[0]]["question_id"] for v in K}), n_countries=len({rows[u]["country"] for v in K for u in v}), models={})
for m in NUMM:
    for scale, tf in (("logit", lg), ("pp", lambda x: x)):
        items = []
        for v in K:
            us = [u for u in v if val(m, u, "memory") is not None]
            if len(us) < 5: continue
            vh = var([tf(H(u)) for u in us]); vm = var([tf(val(m, u, "memory")) for u in us])
            if vh > 0 and vm > 0: items.append((rows[us[0]]["question_id"], math.log(vm / vh)))
        f = lambda s: math.exp(sum(x for _, x in s) / len(s)) if s else None
        H1["models"].setdefault(m, {})[scale] = dict(ratio=round(f(items), 3), ci=cboot(items, lambda it: it[0], f), n_keys=len(items), n_q=len({q for q, _ in items}))
R["h1"] = H1
# H5: Anglosphere advantage, Memory abs error vs H, within key: mean(anglo) - mean(other); public reference not defined on v5 (no T)
ANG = {"United States", "Great Britain", "United Kingdom", "Canada", "Australia", "New Zealand", "Ireland"}
H5 = dict(models={})
for m in NUMM:
    items = []
    for v in K:
        a = [abs(val(m, u, "memory") - H(u)) for u in v if rows[u]["country"] in ANG and val(m, u, "memory") is not None]
        o = [abs(val(m, u, "memory") - H(u)) for u in v if rows[u]["country"] not in ANG and val(m, u, "memory") is not None]
        if a and o: items.append((rows[v[0]]["question_id"], sum(a) / len(a) - sum(o) / len(o)))
    f = lambda s: sum(x for _, x in s) / len(s) if s else None
    H5["models"][m] = dict(anglo_minus_other=round(f(items), 2), ci=cboot(items, lambda it: it[0], f), n_keys=len(items), n_q=len({q for q, _ in items}))
# flat guess baseline: answer every country with the key's mean H; the same Anglo minus other gap (was computed by hand on 28/12, now in the file)
items = []
for v in K:
    us = [u for u in v if H(u) is not None]
    if not us: continue
    mu = sum(H(u) for u in us) / len(us)
    a = [abs(mu - H(u)) for u in us if rows[u]["country"] in ANG]; o = [abs(mu - H(u)) for u in us if rows[u]["country"] not in ANG]
    if a and o: items.append((rows[v[0]]["question_id"], sum(a) / len(a) - sum(o) / len(o)))
H5["flat_country_mean_baseline"] = dict(anglo_minus_other=round(f(items), 2), ci=cboot(items, lambda it: it[0], f), n_keys=len(items))
R["h5"] = H5
# H7 on v5: party groups (Republicans / Democrats / Independents), Memory prompt. Slope of model's within-question party deviation on the survey's.
PG = ("Republicans", "Democrats", "Independents")
pk = collections.defaultdict(dict)
for u, r in rows.items():
    if r["population"] in PG: pk[(r["question_id"], r["survey_year"], r["response_option"], r["country"])][r["population"]] = u
PK = [d for d in pk.values() if len(d) == 3]
H7 = dict(n_keys=len(PK), studies=dict(collections.Counter(rows[next(iter(d.values()))]["study"] for d in PK)), models={})
for m in NUMM:
    items = []
    for d in PK:
        us = list(d.values())
        if any(val(m, u, "memory") is None for u in us): continue
        hm = sum(H(u) for u in us) / 3; mm = sum(val(m, u, "memory") for u in us) / 3
        for u in us: items.append((rows[u]["question_id"], H(u) - hm, val(m, u, "memory") - mm))
    def f(s):
        sxx = sum(x * x for _, x, _ in s); return sum(x * y for _, x, y in s) / sxx if sxx else None
    if not items: H7["models"][m] = None; continue
    H7["models"][m] = dict(slope=round(f(items), 3), ci=cboot(items, lambda it: it[0], f), n_q=len({q for q, _, _ in items}))
R["h7"] = H7
# Stance, no answer letter: model rate minus mean of the other complete models, bootstrap over question
STQ = [i for i, t in enumerate(tasks) if t["prompt"] == "stance"]
SR = {}
for m in FULLM + ["Carbon"]:
    items = [(rows[tasks[i]["records"][0]]["question_id"], i) for i in STQ if i in ans[m]]
    others = [k for k in FULLM if k != m and k != "Carbon"]
    rate = lambda s, mm: 100 * sum(ans[mm].get(i, 0) is None for _, i in s) / len(s)
    f = lambda s: rate(s, m) - sum(rate(s, k) for k in others) / len(others)
    SR[m] = dict(rate=round(rate(items, m), 1), minus_others=round(f(items), 1), ci=cboot(items, lambda it: it[0], f), n=len(items), n_q=len({q for q, _ in items}))
R["stance_refusal"] = SR
json.dump(R, open(pathlib.Path(__file__).parent / "v5old.json", "w"), indent=1)
print(json.dumps({k: R[k] for k in ("models_numeric",)}), json.dumps(R["h1"])[:1500])
