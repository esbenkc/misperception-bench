import json, os, sys, glob, random, collections, bisect, statistics as st
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(os.path.dirname(H))
sys.path.insert(0, os.path.join(W, 'clean')); sys.path.insert(0, W); os.environ['SET'] = 'all'
from features import rows, people, MAIN
import modelset as MS
#  : partial unless run.log holds FULL DONE2 (the 04.24 FULL DONE line is from the failed first start)
_RL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'run.log')
PARTIAL = os.environ.get('PARTIAL') == '1' or not (os.path.exists(_RL) and 'FULL DONE2' in open(_RL).read())
# ---------- human answers and levels (copy of clean/run.py lines 10-27) ----------
R = list(rows()); P = people(R); N = len(R)
base = lambda r: r['unit'].replace('_asc', '').replace('_rev', '')
F1 = {u for u, p in P.items() if len(p['job_ccs']) > 1}
F2 = {u for u, p in P.items() if p['n'] >= 10 and (p['first'] >= .9*p['n'] or p['last'] >= .9*p['n'])}
F6 = {u for u, p in P.items() if p['n'] > 40}
g = collections.defaultdict(list)
for i, r in enumerate(R): g[(r['uid'], r['block'], r['side'], base(r))].append(i)
rng = random.Random(1001); F3drop = set()
for k in sorted(g):
    v = g[k]
    if len(v) > 1: keep = rng.choice(v); F3drop |= {i for i in v if i != keep}
f12 = np.array([r['uid'] in F1 or r['uid'] in F2 for r in R]); f3 = np.array([i in F3drop for i in range(N)])
f4 = np.array([r['lang'] != MAIN[r['job_cc']] for r in R]); f5 = np.array([r['score'] < 0.5 for r in R]); f6 = np.array([r['uid'] in F6 for r in R])
L1 = ~f12 & ~f3
LV = {'L0': np.ones(N, bool), 'L1': L1, 'L2': L1 & ~f4, 'L3': L1 & ~f4 & ~f5 & ~f6}
CL = json.load(open(os.path.join(W, 'clean/results.json')))
for lv, m in LV.items():  # same masks as the cleaning run
    nb1 = {c: int(sum(1 for i in np.where(m)[0] if R[i]['block'] == 'b1' and R[i]['unit'].endswith(c))) for c in MAIN}
    assert nb1 == CL['levels'][lv]['n_b1'], (lv, nb1)
# ---------- tasks ----------
TP = {t['id']: t for t in json.load(open(os.path.join(H, 'tasks_people.json')))}
TS = {t['id']: t for t in json.load(open(os.path.join(H, 'tasks_stance.json')))}
TL = {t['id']: t for t in json.load(open(os.path.join(H, 'tasks_plain.json')))}
Q = {q['unit_id']: q for q in json.load(open(os.path.join(W, 'questions.json')))}
def hkey(r): return base(r)  # b1: q01_US ; b2: P1own_US
OPT = {k: t['options'] for k, t in TP.items()}
# human band shares per unit per level
HS = {}
for lv, m in LV.items():
    cnt = collections.defaultdict(lambda: None)
    c = {}
    for i in np.where(m)[0]:
        r = R[i]; k = hkey(r)
        if k not in OPT: continue
        c.setdefault(k, np.zeros(len(OPT[k])))[OPT[k].index(r['choice'])] += 1
    HS[lv] = {k: 100*v/v.sum() for k, v in c.items()}
assert set(HS['L0']) == set(TP), 'human units != people tasks'
json.dump({lv:{u:h.tolist() for u,h in v.items()} for lv,v in HS.items()},open('shares.json','w'))
