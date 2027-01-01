"""Gap slope (cubic-adjusted, as in Table 3) per model, baseline vs arm, paired on rows and bootstrap draws. Writes results.json next to this file."""
import json, sys, pathlib, os
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import collections, numpy as np
import base as B
P, ans, NAMES, AD, unit_of = B.P, B.ans, B.NAMES, B.AD, B.unit_of
H = pathlib.Path(__file__).parent; T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
def slope(x, y):
    x = x - x.mean(); y = y - y.mean(); vx = (x * x).sum(); return float((x * y).sum() / vx) if vx > 1e-9 else None
def adj(ks, Y):
    by = collections.defaultdict(list); rx, ry = [], []
    for k in ks: by[P[k]['question_type']].append(k)
    for g in by.values():
        x = np.array([Hh(k) - T(k) for k in g]); y = np.array([Y[k] for k in g]); t = np.array([T(k) for k in g]) / 100
        X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if len(g) > 20 else np.vstack([np.ones_like(t), t]).T
        for v, out in ((x, rx), (y, ry)): b, *_ = np.linalg.lstsq(X, v, rcond=None); out.extend(v - X @ b)
    return slope(np.array(rx), np.array(ry))
ci = lambda v: [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]
MS = ['opus-5.5', 'astra-6.3', 'argon-4', 'carbon-4', 'or-glm-5.3-flash', 'or-deepseek-v4.1-flash', 'or-gpt-oss-120b']
def load(m, arm):
    f = H / 'out' / f'{m}.{arm}.jsonl'; o = {}
    if f.exists():
        for l in open(f):
            r = json.loads(l)
            if r.get('values'): o[r['record']] = r['values'][0] * B.sc(r['record'])
    return o, (sum(1 for _ in open(f)) if f.exists() else 0)
R = {}
for m in MS:
    for arm in ['truth', 'truthT', 'expert', 'expert2', 'cue', 'noctx', 'reason']:
        if arm == 'reason':
            pe, n1 = load(m, 'reason-people'); pl, n2 = load(m, 'reason-plain'); asked = min(n1, n2)
            A = {k: pe[k] - pl[k] for k in pe if k in pl}
        else:
            pe, asked = load(m, 'truth' if arm == 'truthT' else arm)
            A = {k: pe[k] - (T(k) if arm == 'truthT' else ans[m][(k, 'plain')]) for k in pe if (k, 'plain') in ans[m]}
        rows = [k for k in A if (k, 'plain') in ans[m] and (k, 'people') in ans[m]]
        if len(rows) < 100: continue
        Bz = {k: ans[m][(k, 'people')] - ans[m][(k, 'plain')] for k in rows}
        bu = collections.defaultdict(list)
        for k in rows: bu[unit_of(k)].append(k)
        da, db = [], []
        for d in AD:
            ks = [k for u in d if u in bu for k in bu[u]]
            if len(ks) < 50: continue
            a, b = adj(ks, A), adj(ks, Bz)
            if a is not None and b is not None: da.append(a); db.append(b)
        da, db = np.array(da), np.array(db); dd = ci(da - db)
        R[f'{NAMES[m]}|{arm}'] = r = dict(n=len(rows), questions=len(bu), asked=asked, parsed=len(pe), base=round(adj(rows, Bz), 3), base_ci=ci(db),
                                         arm=round(adj(rows, A), 3), arm_ci=ci(da), diff=round(adj(rows, A) - adj(rows, Bz), 3), diff_ci=dd, moved=bool(dd[0] > 0 or dd[1] < 0))
        print(NAMES[m], arm, json.dumps(r), flush=True)
json.dump(R, open(H / 'results.json', 'w'), indent=1)
