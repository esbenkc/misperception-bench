"""Swap control at the level of answers, no model calls. For each version 5 unit whose question has other countries
in the common set, score the model's OWN predictions for the other countries (their mean) against this country's survey value,
and compare with its prediction for the right country. Paired bootstrap over questions. Predict prompt only. Writes swap.json."""
import sys, json, collections, pathlib
import numpy as np
from load import *
OUT = HERE
BA = json.load(open(HERE / 'bench-all.json')); RANKED = BA['ranked']
NAME = {(r.get('slug') or r['name']): r['name'] for r in json.load(open(HERE / 'fig1-all.json'))['rows']}
V = {m: (V5[m] if BA['models'][m]['source'] == 'paper' else load(m)[0]) for m in RANKED}
C5 = [u for u in U if all(V[m][u] is not None for m in RANKED)]; assert len(C5) == 4356
byq = collections.defaultdict(list)
for u in C5: byq[Q5(u)].append(u)
L = [u for u in C5 if len(byq[Q5(u)]) > 1]
qs = sorted({Q5(u) for u in L}); ix = {q: i for i, q in enumerate(qs)}; rng = np.random.default_rng(9606)
cnt = np.stack([np.bincount(rng.integers(0, len(qs), len(qs)), minlength=len(qs)) for _ in range(1000)])
def qv(e):
    v = np.zeros(len(qs))
    for u in L: v[ix[Q5(u)]] += e[u]
    return v
nq = qv({u: 1 for u in L}); res = {}
hl = {u: abs(sum(H5(x) for x in byq[Q5(u)] if x != u) / (len(byq[Q5(u)]) - 1) - H5(u)) for u in L}
for m in RANKED:
    own = {u: abs(V[m][u] - H5(u)) for u in L}
    sw = {u: abs(sum(V[m][x] for x in byq[Q5(u)] if x != u) / (len(byq[Q5(u)]) - 1) - H5(u)) for u in L}
    d = (cnt @ (qv(own) - qv(sw))) / (cnt @ nq); d.sort()
    res[NAME.get(m, m)] = dict(own=round(sum(own.values()) / len(L), 2), swapped=round(sum(sw.values()) / len(L), 2),
        diff=round((sum(own.values()) - sum(sw.values())) / len(L), 2), ci=[round(float(d[25]), 2), round(float(d[974]), 2)])
n_b = sum(r['ci'][1] < 0 for r in res.values()); n_a = sum(r['ci'][0] > 0 for r in res.values())
out = dict(n=len(L), n_q=len(qs), survey_other_country_mae=round(sum(hl.values()) / len(L), 2), own_better=n_b, swapped_better=n_a, includes0=len(res) - n_b - n_a, models=res)
json.dump(out, open(OUT / 'swap.json', 'w'), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != 'models'})
for k in list(res)[:10] + list(res)[-5:]: print(k, res[k])
