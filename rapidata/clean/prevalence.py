""" : how many answers each rule in RULES.md removes, per country and block. No outcome is computed."""
import json, random, collections, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from features import rows, people, MAIN
R=list(rows()); P=people(R)
F1={u for u,p in P.items() if len(p['job_ccs'])>1}
F2={u for u,p in P.items() if p['n']>=10 and (p['first']>=.9*p['n'] or p['last']>=.9*p['n'])}
F6={u for u,p in P.items() if p['n']>40}
g=collections.defaultdict(list)
for i,r in enumerate(R): g[(r['uid'],r['block'],r['side'],r['unit'].replace('_asc','').replace('_rev',''))].append(i)
rng=random.Random(1001); F3drop=set()
for k in sorted(g):
    v=g[k]
    if len(v)>1: keep=rng.choice(v); F3drop|={i for i in v if i!=keep}
def lvl(i,r):
    if r['uid'] in F1 or r['uid'] in F2 or i in F3drop: return 0
    if r['lang']!=MAIN[r['job_cc']]: return 1
    if r['score']<0.5 or r['uid'] in F6: return 2
    return 3
L=[lvl(i,r) for i,r in enumerate(R)]
out={'rules_sha256':open('RULES.original-hashes').read().split()[-4],'people':{'F1':len(F1),'F2':len(F2),'F6':len(F6)},'F3_dropped_answers':len(F3drop),'kept':{}}
for b in ['b1','b2']:
  for cc in MAIN:
    idx=[i for i,r in enumerate(R) if r['block']==b and r['job_cc']==cc]
    out['kept'][f'{b}_{cc}']={'L0':len(idx),'L1':sum(L[i]>=1 for i in idx),'L2':sum(L[i]>=2 for i in idx),'L3':sum(L[i]>=3 for i in idx)}
json.dump(out,open('prevalence.json','w'),indent=1)
print(json.dumps(out,indent=1))
