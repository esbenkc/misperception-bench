"""Checks with no model calls, on the unit set of bench-all.json. Exploratory.
(a) every ranked model against the other-country mean on the same version 5 units, paired bootstrap over questions
(b) paired bootstrap differences in pooled Score 1 at the top
(c) fixed unit set: coverage, skill on a model's own valid units, and skill with an invalid answer scored as the flat guess
Run after all.py and write.py. Writes rev.json."""
import sys, json, collections, random, pathlib, re, glob, os
from load import *
NJ = collections.Counter(j['kind'] for j in jobs)
BA = json.load(open(HERE / 'bench-all.json'))
NAME = {}
for r in json.load(open(HERE / 'fig1-all.json'))['rows']:
    NAME[r.get('slug') or r['name']] = r['name']
CLIMATE = re.compile(r'climate|eib_|meta_yale|unicef|sparkman|andre_2024|geiger|nber30265')
PK = sorted(k for (k, p) in TGT if p == 'predict' and not CLIMATE.search(P[k]['survey_id']))
Q41 = lambda k: 'v41|' + P[k]['survey_id'] + '|' + P[k]['question_id']
def flat41(k):
    x = P[k]; pr = x['predict']; nopt = len(re.findall(r'(?m)^[A-Z]\) ', pr))
    if x['output_data_type'] in ('Multi-select', 'Number') or nopt < 2: return 50.0
    head = pr.split('to the following question')[0].split('for the following question')[0]
    nt = max(1, len(re.findall(r'“[^”]+”', head))); return 100.0 * min(nt, nopt) / nopt
RANKED = BA['ranked']; V, A = {}, {}
for m in RANKED:
    if BA['models'][m]['source'] == 'paper': V[m] = V5[m]; A[m] = ans41[N2K[m]]
    else: V[m], A[m], _ = load(m)
nm = lambda m: NAME.get(m, m)
C5 = [u for u in U if all(V[m][u] is not None for m in RANKED)]
C4 = [k for k in PK if all((k, 'predict') in A[m] for m in RANKED)]
assert len(C5) == 4356 and len(C4) == 971, (len(C5), len(C4))
import numpy as np
_W = {}
def wts(us, q, n=1000, seed=9606):
    key = (id(us), n)
    if key not in _W:
        qs = sorted({q(u) for u in us}); ix = {k: i for i, k in enumerate(qs)}; rng = np.random.default_rng(seed)
        cnt = np.stack([np.bincount(rng.integers(0, len(qs), len(qs)), minlength=len(qs)) for _ in range(n)])
        _W[key] = (ix, cnt)
    return _W[key]
def qs_(us, q, e, n=1000):
    ix, cnt = wts(us, q, n); v = np.zeros(len(ix))
    for u in us: v[ix[q(u)]] += e[u]
    return cnt @ v
def pct(x): x = np.sort(x); n = len(x); return [float(x[int(.025 * n)]), float(x[int(.975 * n) - 1])]
R = lambda x, d=2: [round(v, d) for v in x] if isinstance(x, list) else round(x, d)
out = {}
# (a)
byq = collections.defaultdict(list)
for u in U: byq[Q5(u)].append(u)
L = [u for u in C5 if len(byq[Q5(u)]) > 1]
loo = {u: sum(H5(x) for x in byq[Q5(u)] if x != u) / (len(byq[Q5(u)]) - 1) for u in L}
eo = {u: abs(loo[u] - H5(u)) for u in L}; mean = lambda e, s: sum(e[u] for u in s) / len(s)
a = {}
for m in RANKED:
    e = {u: abs(V[m][u] - H5(u)) for u in L}
    d = mean(e, L) - mean(eo, L); one = {u: 1 for u in L}; ci = pct((qs_(L, Q5, e) - qs_(L, Q5, eo)) / qs_(L, Q5, one))
    a[nm(m)] = dict(model_mae=R(mean(e, L)), diff=R(d), ci=R(ci), verdict='below' if ci[1] < 0 else 'above' if ci[0] > 0 else 'includes 0')
out['a_other_country'] = dict(n=len(L), n_q=len({Q5(u) for u in L}), other_mae=R(mean(eo, L)), models=a,
    count={v: sum(x['verdict'] == v for x in a.values()) for v in ('below', 'includes 0', 'above')})
# (b)
UP = [('5', u) for u in C5] + [('4', k) for k in C4]
qq = lambda t: Q5(t[1]) if t[0] == '5' else Q41(t[1])
ef = {t: (abs(flat5(t[1]) - H5(t[1])) if t[0] == '5' else abs(flat41(t[1]) - TGT[(t[1], 'predict')])) for t in UP}
E = {m: {t: (abs(V[m][t[1]] - H5(t[1])) if t[0] == '5' else abs(A[m][(t[1], 'predict')] - TGT[(t[1], 'predict')])) for t in UP} for m in RANKED}
sk = lambda m, s: 100 * (1 - mean(E[m], s) / mean(ef, s))
for m in RANKED: assert abs(sk(m, UP) - BA['models'][m]['pooled']['skill_flat']) < .06, m
top = RANKED[:8]; b = {}
for i, m1 in enumerate(top):
    for m2 in top[i + 1:]:
        ci = pct(100 * (qs_(UP, qq, E[m2]) - qs_(UP, qq, E[m1])) / qs_(UP, qq, ef))
        b[nm(m1) + ' - ' + nm(m2)] = dict(diff=R(sk(m1, UP) - sk(m2, UP), 1), ci=R(ci, 1), excl0=bool(ci[0] > 0 or ci[1] < 0))
out['b_paired_top'] = b
# first vs each of the other 49
f = {}
for m2 in RANKED[1:]:
    ci = pct(100 * (qs_(UP, qq, E[m2]) - qs_(UP, qq, E[RANKED[0]])) / qs_(UP, qq, ef)); f[nm(m2)] = bool(ci[0] > 0)
out['b_first_above'] = dict(first=nm(RANKED[0]), n_excl0=sum(f.values()), of=len(f), not_excl=[k for k, v in f.items() if not v])
# (c) fixed set: all eligible units
ALL = [('5', u) for u in U if lk[u].get('predict') is not None and not ('letters' in tasks[lk[u]['predict']])] + [('4', k) for k in PK]
ALL = [t for t in ALL if not (t[0] == '5' and 'size' in tasks[lk[t[1]]['predict']] and not targets[t[1]])]
efA = {t: (abs(flat5(t[1]) - H5(t[1])) if t[0] == '5' else abs(flat41(t[1]) - TGT[(t[1], 'predict')])) for t in ALL}
c = {}
def err(m, t):
    if t[0] == '5':
        v = V[m][t[1]]; return None if v is None else abs(v - H5(t[1]))
    y = A[m].get((t[1], 'predict')); return None if y is None else abs(y - TGT[(t[1], 'predict')])
for m in RANKED:
    ee = {t: err(m, t) for t in ALL}; ok = [t for t in ALL if ee[t] is not None]
    own = 100 * (1 - sum(ee[t] for t in ok) / sum(efA[t] for t in ok))
    imp = 100 * (1 - sum(ee[t] if ee[t] is not None else efA[t] for t in ALL) / sum(efA.values()))
    c[nm(m)] = dict(coverage=R(100 * len(ok) / len(ALL), 1), skill_own_valid=R(own, 1), skill_invalid_as_flat=R(imp, 1), skill_common=BA['models'][m]['pooled']['skill_flat'])
def spear(x, y):
    rk = lambda v: {k: i for i, k in enumerate(sorted(v, key=v.get))}
    a_, b_ = rk(x), rk(y); n = len(x); return 1 - 6 * sum((a_[k] - b_[k]) ** 2 for k in x) / (n * (n * n - 1))
cm = {k: v['skill_common'] for k, v in c.items()}; im = {k: v['skill_invalid_as_flat'] for k, v in c.items()}
out['c_fixed_set'] = dict(n_all=len(ALL), n_common=len(UP), models=c, spearman_common_vs_fixed=R(spear(cm, im), 3),
    max_abs_shift=R(max(abs(cm[k] - im[k]) for k in cm), 1), top5_fixed=sorted(im, key=im.get, reverse=True)[:5],
    min_coverage=min((v['coverage'], k) for k, v in c.items()))
json.dump(out, open(HERE / 'rev.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != 'c_fixed_set'}, indent=1, ensure_ascii=False))
x = out['c_fixed_set']; print({k: v for k, v in x.items() if k != 'models'})
for k in sorted(c, key=lambda k: -im[k])[:8]: print(k, c[k])
