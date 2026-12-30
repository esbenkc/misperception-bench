import json, statistics as st, collections, os
import load, hyp
from load import OPEN, FRONT
from hyp import mk, FN, D
def avg(a): return [sum(x[j] for x in a) / len(a) for j in range(len(a[0]))]
def byq(a):
    g = collections.defaultdict(list)
    for x in a: g[x[1]].append(x[4:])
    return [avg(v) for v in g.values()]
def sign(v): return 0 if abs(v[0] - v[1]) < 1e-6 else (1 if v[0] > v[1] else -1)
def counts(a, k):
    g = collections.defaultdict(list)
    for x in a: g[x[k]].append(x)
    v = [sign(avg(byq(x))) for x in g.values()]
    return dict(y=v.count(1), n=len(v), opp=v.count(-1), tie=v.count(0))
def summ(rows):
    o = [x for x in rows if x[2] in OPEN]
    res = dict(open=dict(mean=[round(x, 2) for x in avg(byq(o))], Q=counts(o, 1), S=counts(o, 0), M=counts(o, 2), nq=len({x[1] for x in o})))
    for m, n in FRONT.items():
        f = [x for x in rows if x[2] == m]
        if not f: res[n] = None; continue
        qs = {x[1] for x in f}
        os_ = [x for x in o if x[1] in qs]
        res[n] = dict(mean=[round(x, 2) for x in avg(byq(f))], Q=counts(f, 1), S=counts(f, 0), nq=len(qs),
                      open_same_q=[round(x, 2) for x in avg(byq(os_))], model_sign=sign(avg(byq(f))))
    allm = [x for x in rows]
    res["all10"] = dict(M=counts(allm, 2), Q=counts(allm, 1), S=counts(allm, 0))
    return res
OUT = {}
mode = os.environ.get("MODE", "main")
if mode == "nozero":   # Nemotron + LFM2.5 bare 0 dropped (scalar answers only)
    _r = load.reps
    def reps(r, c, m):
        v = _r(r, c, m)
        if m in ("nemotron-3.5-bolt-e4b", "lfm2.5-24b-a2b") and not r.get(c + "_indices", "[]").strip("[]"):
            v = [x for x in v if not (isinstance(x, (int, float)) and x == 0)]
        return v
    load.reps = reps
if mode == "rep1":     # open models: first repeat only (same as frontier)
    _r = load.reps
    load.reps = lambda r, c, m: _r(r, c, m)[:1]
for i in range(10):
    rows = mk(i, FN[i]); OUT[i + 1] = summ(rows)
    if i == 1:
        OUT[i + 1]["below_survey_q"] = {n: sum(x[5] < x[4] for x in rows if x[2] == m) for m, n in FRONT.items()}
OUT["dups"] = load.dups
json.dump(OUT, open(f"summary-{mode}.json", "w"), indent=1)
for k, v in OUT.items(): print(k, json.dumps(v)[:700])
