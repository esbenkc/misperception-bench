"""Robustness check 1: leave-one-survey-out for adjusted lambda (check_boot.py, cubic) and adjusted gap slope (cubic, as gap-slope/gapslope.py). Point estimates, repeat 1, set A.
Run from the code root: python3 analysis/paper/robustness/loso.py  -> analysis/paper/robustness/loso.json"""
import json, os, sys, runpy, pathlib, collections
import numpy as np
V = pathlib.Path(__file__).resolve().parents[3] / 'analysis' / 'v4.1'
def head(p):
    src=open(p).read().split('\nR = {}')[0].replace('Path(__file__)','Path(%r)'%p); g={'__name__':'h'}; exec(src,g); return g
CB = head(str(V/'H2a-inherits-public-error/adjusted/check_boot.py'))
P, ans, MODELS, NAMES, SETA = (CB[k] for k in 'P ans MODELS NAMES SETA'.split())
resid_slope = CB['resid_slope']
T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
def slope(x, y):
    x = x - x.mean(); y = y - y.mean(); vx = (x * x).sum()
    return float((x * y).sum() / vx) if vx > 1e-9 else None
def stats(ks, Y, mode):
    """mode: raw | cubic | linear. Returns (slope, direction share). Same as the adjusted gap slope in gap-slope/gapslope.py."""
    by = collections.defaultdict(list)
    for k in ks: by[P[k]['question_type']].append(k)
    rx, ry, y0 = [], [], []
    for qt, g in by.items():
        x = np.array([Hh(k) - T(k) for k in g]); y = np.array([Y(k) for k in g]); y0.extend(y)
        if mode == 'raw': rx.extend(x); ry.extend(y); continue
        t = np.array([T(k) for k in g]) / 100
        X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if (mode == 'cubic' and len(g) > 20) else np.vstack([np.ones_like(t), t]).T
        for v, out in ((x, rx), (y, ry)):
            b, *_ = np.linalg.lstsq(X, v, rcond=None); out.extend(v - X @ b)
    rx, ry, y0 = np.array(rx), np.array(ry), np.array(y0)
    keep = (np.abs(rx) >= 5) & (y0 != 0)
    sg = float(((rx[keep] > 0) == (ry[keep] > 0)).mean()) if keep.sum() >= 20 else None
    return slope(rx, ry), sg
R = {}
for m in MODELS:
    lr = [k for k in SETA if (k,'plain') in ans[m]]; A = lambda k: ans[m][(k,'plain')]
    gr = [k for k in SETA if (k,'plain') in ans[m] and (k,'people') in ans[m]]
    Y = lambda k: ans[m][(k,'people')] - ans[m][(k,'plain')]
    sv = sorted({P[k]['survey_id'] for k in lr})
    lam = {s: resid_slope([k for k in lr if P[k]['survey_id']!=s], A, True) for s in sv}
    gap = {s: stats([k for k in gr if P[k]['survey_id']!=s], Y, 'cubic')[0] for s in sv}
    f = lambda d: {kk: round(v,3) for kk,v in d.items() if v is not None}
    lam, gap = f(lam), f(gap)
    R[NAMES[m]] = dict(n_surveys=len(sv), lam_full=round(resid_slope(lr,A,True),3), lam_min=min(lam.values()), lam_max=max(lam.values()),
        lam_min_drop=min(lam,key=lam.get), gap_full=round(stats(gr,Y,'cubic')[0],3), gap_min=min(gap.values()), gap_max=max(gap.values()),
        gap_min_drop=min(gap,key=gap.get), lam=lam, gap=gap)
    print(NAMES[m], {k:v for k,v in R[NAMES[m]].items() if k not in('lam','gap')}, flush=True)
json.dump(R, open(pathlib.Path(__file__).parent/'loso.json','w'), indent=1)
