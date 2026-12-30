"""Adjusted lambda for H2a: both errors are residualised on a per-question-type fit in T, then the slope is taken.
The fit is redone inside every bootstrap draw, for a cubic and a linear fit. Repeat 1, set A, the 1,000 draws (AD) of build.py."""
import json, os, sys, runpy, pathlib, collections
import numpy as np
D = pathlib.Path(__file__).resolve().parents[2] / 'code'; os.environ['REP'] = '1'; sys.path.insert(0, str(D))
G = runpy.run_path(str(D / 'build.py'))
P, ans, MODELS, NAMES, SETA, AD, unit_of = (G[k] for k in 'P ans MODELS NAMES SETA AD unit_of'.split())
T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
def ci(v): v = sorted(v); return [round(v[int(.025 * len(v))], 3), round(v[int(.975 * len(v)) - 1], 3)]
def slope(x, y):
    x = x - x.mean(); y = y - y.mean(); vx = (x * x).sum()
    return float((x * y).sum() / vx) if vx > 1e-9 else None
def resid_slope(ks, A, cubic):
    """ks may hold repeats (bootstrap). Residualise both errors on a per-question-type fit in T, then slope."""
    by = collections.defaultdict(list)
    for k in ks: by[P[k]['question_type']].append(k)
    rh, rm = [], []
    for qt, g in by.items():
        t = np.array([T(k) for k in g]) / 100
        X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if (cubic and len(g) > 20) else np.vstack([np.ones_like(t), t]).T
        for f, out in ((lambda k: Hh(k) - T(k), rh), (lambda k: A(k) - T(k), rm)):
            y = np.array([f(k) for k in g]); b, *_ = np.linalg.lstsq(X, y, rcond=None); out.extend(y - X @ b)
    return slope(np.array(rh), np.array(rm))
R = {}
for m in MODELS:
    rows = [k for k in SETA if (k, 'plain') in ans[m]]; A = lambda k: ans[m][(k, 'plain')]
    bu = collections.defaultdict(list)
    for k in rows: bu[unit_of(k)].append(k)
    r = dict(n=len(rows))
    for name, cubic in (('cubic', True), ('linear', False)):
        pt = resid_slope(rows, A, cubic); bs = []; skipped = 0
        for d in AD:
            ks = [k for u in d if u in bu for k in bu[u]]
            s = resid_slope(ks, A, cubic)
            if s is None: skipped += 1
            else: bs.append(s)
        c = ci(bs); r[name] = dict(lam=round(pt, 3), ci=c, excludes0=bool(c[0] > 0), draws=len(bs), skipped=skipped,
                                   share_draws_above0=round(sum(s > 0 for s in bs) / len(bs), 3))
    R[NAMES[m]] = r; print(NAMES[m], r, flush=True)
json.dump(R, open(pathlib.Path(__file__).parent / 'check-boot.json', 'w'), indent=1)
