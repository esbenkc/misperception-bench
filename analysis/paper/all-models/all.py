"""Score 1 (version 5, version 4.1, pooled) and Score 2 (adjusted gap slope) for the 12 models of the first run plus
every model in results/all-models/answers. Exploratory; one sample per model. No model calls.
  python3 all.py          -> bench-all.json           (set A allocation rows scored)
  python3 all.py noalloc  -> bench-all-noalloc.json   (scalar rows only; write.py checks that Score 1 is the same)"""
import json, sys, re, collections, pathlib, random, glob, os
import numpy as np
from load import *
ALLOC = 'noalloc' not in sys.argv[1:]
LIST = {r['slug']: r for r in json.loads((DATA / 'models.json').read_text())}
NJ = collections.Counter(j['kind'] for j in jobs)
slugs = SLUGS
CLIMATE = re.compile(r'climate|eib_|meta_yale|unicef|sparkman|andre_2024|geiger|nber30265')
PK = sorted(k for (k, p) in TGT if p == 'predict' and not CLIMATE.search(P[k]['survey_id']))
Q41 = lambda k: 'v41|' + P[k]['survey_id'] + '|' + P[k]['question_id']
def flat41(k):
    x = P[k]; pr = x['predict']; nopt = len(re.findall(r'(?m)^[A-Z]\) ', pr))
    if x['output_data_type'] in ('Multi-select', 'Number') or nopt < 2: return 50.0
    head = pr.split('to the following question')[0].split('for the following question')[0]
    nt = max(1, len(re.findall(r'“[^”]+”', head))); return 100.0 * min(nt, nopt) / nopt
V, A, info = {}, {}, {}
for m in OLD_ALL:
    V[m] = V5[m]; A[m] = ans41[N2K[m]]; info[m] = dict(source='paper', slug=None)
for s in slugs:
    v5, a41, cnt = load(s, ALLOC); V[s] = v5; A[s] = a41
    info[s] = dict(source='results/all-models/answers (effort minimal or provider default)', slug=s, jobs=cnt, jobs_needed=dict(NJ),
                   date=LIST.get(s, {}).get('date'), family=LIST.get(s, {}).get('family'), role=LIST.get(s, {}).get('role'))
MODELS = list(V)
for m in MODELS:
    info[m]['v5_valid'] = sum(V[m][u] is not None for u in U); info[m]['v5_units'] = len(U)
    info[m]['v41_valid'] = sum((k, 'predict') in A[m] for k in PK); info[m]['v41_units'] = len(PK)
    info[m]['setA_pairs'] = sum((k, 'plain') in A[m] and (k, 'people') in A[m] for k in SETA); info[m]['setA_rows'] = len(SETA)
def s1_ok(m):
    if info[m]['source'] == 'paper': return m in OLD_RANKED
    j = info[m]['jobs']; return j.get('v5p', 0) == NJ['v5p'] and j.get('v41p', 0) == NJ['v41p'] and info[m]['v5_valid'] >= .9 * len(U)
def s2_ok(m):
    if info[m]['source'] == 'paper': return True
    j = info[m]['jobs']; return j.get('plain', 0) == NJ['plain'] and j.get('people', 0) == NJ['people']
RANKED = [m for m in MODELS if s1_ok(m)]
for m in MODELS: info[m]['score1_ranked'] = m in RANKED; info[m]['score2_complete'] = s2_ok(m)
C5 = [u for u in U if all(V[m][u] is not None for m in RANKED)]
C4 = [k for k in PK if all((k, 'predict') in A[m] for m in RANKED)]
print('ranked', len(RANKED), 'C5', len(C5), 'of old', len(C_OLD), 'C4', len(C4))
# who costs units
lost = {m: sum(V[m][u] is None for u in C_OLD) for m in RANKED}; print(sorted(lost.items(), key=lambda x: -x[1])[:8])
def boot(us, q, f, n=1000, seed=9324):
    by = collections.defaultdict(list)
    for u in us: by[q(u)].append(u)
    qs = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n): out.append(f([u for qq in rng.choices(qs, k=len(qs)) for u in by[qq]]))
    out.sort(); return [round(out[int(.025 * n)], 1), round(out[int(.975 * n) - 1], 1)]
def blk(us, q, e, ef):
    S = lambda a, s: sum(a[u] for u in s) / len(s)
    return dict(n=len(us), n_q=len({q(u) for u in us}), mae=round(S(e, us), 2), flat_mae=round(S(ef, us), 2),
                skill_flat=round(100 * (1 - S(e, us) / S(ef, us)), 1), skill_flat_ci=boot(us, q, lambda s: 100 * (1 - S(e, s) / S(ef, s))))
UP = [('5', u) for u in C5] + [('4', k) for k in C4]
qq = lambda t: Q5(t[1]) if t[0] == '5' else Q41(t[1])
ef = {t: (abs(flat5(t[1]) - H5(t[1])) if t[0] == '5' else abs(flat41(t[1]) - TGT[(t[1], 'predict')])) for t in UP}
out = dict(what='Score 1 and Score 2 for the 12 models of the first run plus the complete added models; exploratory; one sample per model',
           rule='ranked on Score 1: all v5 and v4.1 Predict jobs run and a valid answer on >= 90 % of the 5,864 v5 units; common units = units every ranked model answered',
           units=dict(v5_common=len(C5), v5_common_paper9=len(C_OLD), v5_questions=len({Q5(u) for u in C5}), v41_common=len(C4),
                      v41_questions=len({Q41(k) for k in C4}), pooled=len(UP), pooled_questions=len({qq(t) for t in UP})),
           models={})
u5 = [t for t in UP if t[0] == '5']; u4 = [t for t in UP if t[0] == '4']
for m in RANKED:
    e = {t: (abs(V[m][t[1]] - H5(t[1])) if t[0] == '5' else abs(A[m][(t[1], 'predict')] - TGT[(t[1], 'predict')])) for t in UP}
    out['models'][m] = dict(info[m], pooled=blk(UP, qq, e, ef), v5=blk(u5, qq, e, ef), v41=blk(u4, qq, e, ef))
    print(m, out['models'][m]['pooled']['skill_flat'], out['models'][m]['pooled']['skill_flat_ci'], out['models'][m]['v5']['skill_flat'], flush=True)
for m in MODELS:
    if m not in RANKED: out['models'][m] = dict(info[m])
# other-country line on the new common v5 units
byq = collections.defaultdict(list)
for u in U: byq[Q5(u)].append(u)
L = [u for u in C5 if len(byq[Q5(u)]) > 1]
loo = lambda u: sum(H5(x) for x in byq[Q5(u)] if x != u) / (len(byq[Q5(u)]) - 1)
out['other_country_v5'] = dict(n=len(L), mae=round(sum(abs(loo(u) - H5(u)) for u in L) / len(L), 2),
                               skill_flat=round(100 * (1 - sum(abs(loo(u) - H5(u)) for u in L) / sum(abs(flat5(u) - H5(u)) for u in L)), 1),
                               model_mae_same_units={m: round(sum(abs(V[m][u] - H5(u)) for u in L) / len(L), 2) for m in RANKED})
# check: the 9 paper models on the paper's own units reproduce fig1.json
f1 = json.load(open(REPO / 'analysis/paper/data/fig1.json'))['main']['bench']
chk = {}
for m in OLD_RANKED:
    e = sum(abs(V[m][u] - H5(u)) for u in C_OLD) / len(C_OLD); chk[m] = [round(e, 2), f1['models'][m]['mae']]
out['check_paper9_v5_mae'] = chk; assert all(a == b for a, b in chk.values()), chk
# Score 2: adjusted gap slope, the cubic method of analysis/v4.1/gap-slope/gapslope.py
T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
def slope(x, y):
    x = x - x.mean(); y = y - y.mean(); vx = (x * x).sum(); return float((x * y).sum() / vx) if vx > 1e-9 else None
def adj(ks, Y):
    by = collections.defaultdict(list)
    for k in ks: by[P[k]['question_type']].append(k)
    rx, ry = [], []
    for qt, g in by.items():
        x = np.array([Hh(k) - T(k) for k in g]); y = np.array([Y(k) for k in g]); t = np.array([T(k) for k in g]) / 100
        X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if len(g) > 20 else np.vstack([np.ones_like(t), t]).T
        for v, o in ((x, rx), (y, ry)):
            b, *_ = np.linalg.lstsq(X, v, rcond=None); o.extend(v - X @ b)
    return slope(np.array(rx), np.array(ry))
f1m = json.load(open(REPO / 'analysis/paper/data/fig1.json'))['models']
for m in MODELS:
    if not s2_ok(m): continue
    a = A[m]; rws = [k for k in SETA if (k, 'plain') in a and (k, 'people') in a]
    Y = lambda k: a[(k, 'people')] - a[(k, 'plain')]
    bu = collections.defaultdict(list)
    for k in rws: bu[unit_of(k)].append(k)
    bs = [s for s in (adj([k for u in d if u in bu for k in bu[u]], Y) for d in AD) if s is not None]; bs.sort()
    c = [round(bs[int(.025 * len(bs))], 3), round(bs[int(.975 * len(bs)) - 1], 3)]
    err = sorted(abs(a[(k, 'plain')] - T(k)) for k in SETA if (k, 'plain') in a)
    d = dict(gap_adj=round(adj(rws, Y), 3), gap_adj_ci=c, excl0=bool(c[0] > 0 or c[1] < 0), n_gap=len(rws), n_q=len(bu),
             model_err_median=round(err[len(err) // 2], 2) if err else None)
    if info[m]['source'] == 'paper':
        nm = m; d['check_fig1'] = [f1m[nm]['gap_adj'], f1m[nm]['gap_adj_ci']]
    out['models'][m]['score2'] = d; print('S2', m, d, flush=True)
out['ranked'] = sorted(RANKED, key=lambda m: -out['models'][m]['pooled']['skill_flat'])
json.dump(out, open(HERE / ('bench-all.json' if ALLOC else 'bench-all-noalloc.json'), 'w'), indent=1, ensure_ascii=False)
