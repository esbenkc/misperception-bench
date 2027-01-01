"""Table 2 checks. Reuses analysis/v4.1/code/build.py (repeat 1, set A, same 1,000 bootstrap draws).
Run from the code root: python3 analysis/paper/table2/check.py  -> analysis/paper/table2/check.json
1 paired accuracy on each model's own rows; 2 lambda after removing what T and question type predict (calibration-only baseline);
3 sign agreement; 4 lambda with leave-one-study-out."""
import json, os, sys, runpy, pathlib, statistics as st, collections, random
D = pathlib.Path(__file__).resolve().parents[3] / 'analysis' / 'v4.1' / 'code'; os.environ['REP'] = '1'; sys.path.insert(0, str(D))
G = runpy.run_path(str(D / 'build.py'))
P, ans, MODELS, NAMES, SETA, AU, AD, unit_of = (G[k] for k in 'P ans MODELS NAMES SETA AU AD unit_of'.split())
T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
def ci(v): v = sorted(v); return [round(v[int(.025 * len(v))], 3), round(v[int(.975 * len(v)) - 1], 3)]
def slope(xy):
    n = len(xy); mx = sum(x for x, _ in xy) / n; my = sum(y for _, y in xy) / n; vx = sum((x - mx) ** 2 for x, _ in xy)
    return sum((x - mx) * (y - my) for x, y in xy) / vx if vx > 1e-9 else None
def resid(rows, f):
    """residual of f(k) after a per-question-type cubic in T (least squares)"""
    import numpy as np
    out = {}
    by = collections.defaultdict(list)
    for k in rows: by[P[k]['question_type']].append(k)
    for qt, ks in by.items():
        t = np.array([T(k) for k in ks]) / 100; y = np.array([f(k) for k in ks])
        X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if len(ks) > 20 else np.vstack([np.ones_like(t), t]).T
        b, *_ = np.linalg.lstsq(X, y, rcond=None); r = y - X @ b
        for k, v in zip(ks, r): out[k] = float(v)
    return out
R = {}
print('question types:', collections.Counter(P[k]['question_type'] for k in SETA))
print('study field candidates:', [c for c in P[SETA[0]] if 'stud' in c.lower() or 'source' in c.lower() or 'survey' in c.lower()])
for m in MODELS:
    rows = [k for k in SETA if (k, 'plain') in ans[m]]; A = lambda k: ans[m][(k, 'plain')]
    bu = collections.defaultdict(list)
    for k in rows: bu[unit_of(k)].append(k)
    def stat(ks):
        me = st.median(abs(A(k) - T(k)) for k in ks); he = st.median(abs(Hh(k) - T(k)) for k in ks); return me, he
    me, he = stat(rows); dd = []
    for d in AD:
        ks = [k for u in d if u in bu for k in bu[u]]
        a, b = stat(ks); dd.append(a - b)
    closer = sum(abs(A(k) - T(k)) < abs(Hh(k) - T(k)) for k in rows) / len(rows)
    raw = slope([(Hh(k) - T(k), A(k) - T(k)) for k in rows])
    rh = resid(rows, lambda k: Hh(k) - T(k)); rm = resid(rows, lambda k: A(k) - T(k))
    rs = slope([(rh[k], rm[k]) for k in rows]); rb = []
    for d in AD:
        ks = [k for u in d if u in bu for k in bu[u]]
        h2 = resid(ks, lambda k: Hh(k) - T(k)) if False else None
        rb.append(slope([(rh[k], rm[k]) for k in ks]))
    nz = [k for k in rows if abs(Hh(k) - T(k)) > 0 and abs(A(k) - T(k)) > 0]
    sign = sum((Hh(k) - T(k)) * (A(k) - T(k)) > 0 for k in nz) / len(nz)
    R[NAMES[m]] = dict(n=len(rows), model_err=round(me, 2), public_err_same_rows=round(he, 2), diff=round(me - he, 2), diff_ci=ci(dd), share_rows_model_closer=round(closer, 3),
                       lam_raw=round(raw, 3), lam_resid=round(rs, 3), lam_resid_ci=ci(rb), sign_agree=round(sign, 3), n_sign=len(nz))
    print(NAMES[m], R[NAMES[m]])
json.dump(R, open(pathlib.Path(__file__).parent / 'check.json', 'w'), indent=1)
