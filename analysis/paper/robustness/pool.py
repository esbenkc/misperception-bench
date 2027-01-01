"""Robustness check 2: adjusted gap slope (cubic, as gap-slope/gapslope.py) for frontier models, pooled over repeats 1-5, set A.
Cluster bootstrap over the same units (AD); a drawn unit brings all its rows from all repeats.
Run from the code root: python3 analysis/paper/robustness/pool.py  -> analysis/paper/robustness/pool.json"""
import json, os, sys, pathlib, collections
import numpy as np
D = pathlib.Path(__file__).resolve().parents[3] / 'analysis' / 'v4.1' / 'code'; sys.path.insert(0,str(D))
FR = ['opus-5.5','astra-6.3','argon-4','carbon-4']
src = open(D/'build.py').read()
def load(rep):
    os.environ['REP']=str(rep); g={'__name__':'b','__file__':str(D/'build.py')}
    try: exec(compile(src,str(D/'build.py'),'exec'),g)
    except SystemExit: pass
    return g
G1 = load(1); P, SETA, AD, unit_of, NAMES = (G1[k] for k in 'P SETA AD unit_of NAMES'.split())
reps = {1: G1['ans']}
for r in (2,3,4,5): reps[r] = load(r)['ans']
T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
def stats(rows):  # rows: list of (k, y)
    by = collections.defaultdict(list)
    for k,y in rows: by[P[k]['question_type']].append((k,y))
    rx, ry = [], []
    for g in by.values():
        t = np.array([T(k) for k,_ in g])/100
        X = np.vstack([np.ones_like(t),t,t**2,t**3]).T if len(g)>20 else np.vstack([np.ones_like(t),t]).T
        for v,out in ((np.array([Hh(k)-T(k) for k,_ in g]),rx),(np.array([y for _,y in g]),ry)):
            b,*_ = np.linalg.lstsq(X,v,rcond=None); out.extend(v-X@b)
    x=np.array(rx)-np.mean(rx); y=np.array(ry)-np.mean(ry); return float((x*y).sum()/(x*x).sum())
def ci(v): v=sorted(v); return [round(v[int(.025*len(v))],3), round(v[int(.975*len(v))-1],3)]
R={}
for m in FR:
    rows=[]; per={}
    for r,a in reps.items():
        rr=[(k, a[m][(k,'people')]-a[m][(k,'plain')]) for k in SETA if m in a and (k,'plain') in a[m] and (k,'people') in a[m]]
        per[r]=dict(n=len(rr), slope=round(stats(rr),3) if len(rr)>50 else None); rows+=rr
    bu=collections.defaultdict(list)
    for k,y in rows: bu[unit_of(k)].append((k,y))
    bs=[stats([p for u in d if u in bu for p in bu[u]]) for d in AD]
    c=ci(bs); R[NAMES[m]]=dict(pooled=round(stats(rows),3), ci=c, excludes0=c[0]>0, n_rows=len(rows), per_rep=per)
    print(NAMES[m], R[NAMES[m]], flush=True)
json.dump(R, open(pathlib.Path(__file__).parent/'pool.json','w'), indent=1)
