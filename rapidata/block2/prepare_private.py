#  : block-2 model side. E4 (skill vs flat guess, frontier vs open) and E5 (spread ratio: raw, noise-corrected, main language)
# per ADDENDUM-2 (E4, E5) and ADDENDUM-5 (items 2-4). Reads raw_*_[AB].json + ../models/b2/out/*.jsonl. Writes models.json, models.md.
import json, glob, os, sys, random, statistics as st
sys.path.insert(0,'..'); import modelset as MS  # : SET=old|all
MAIN={'US':['en'],'GB':['en'],'DE':['de'],'BR':['pt'],'IN':['en','hi']}; CC=list(MAIN)
T={t['id']:t for t in json.load(open('../models/b2/tasks.json'))}
# human answers per unit id (e.g. P1own_US), asc+rev pooled; test-job answers are not in these files (ADDENDUM-9 item 4)
ans={}
for f in sorted(glob.glob('raw_*_*_[AB].json')):
    for r in json.load(open(f))['results']:
        uid=r['privateMetadata']['unit_id']; k=uid.rsplit('_',1)[0]  # P1own_US
        for d in r['detailedResults']: ans.setdefault(k,[]).append((d['userDetails'].get('language'),d['selectedCategory']))
def shares(cats,opts): return [100*cats.count(o)/len(cats) for o in opts]
H={k:shares([c for _,c in v],T[k]['options']) for k,v in ans.items()}
HM={k:shares([c for l,c in v if l in MAIN[k[-2:]]],T[k]['options']) for k,v in ans.items()}
NM={k:sum(l in MAIN[k[-2:]] for l,_ in v) for k,v in ans.items()}
rn=random.Random(9110); noise={}
for u in units:  # ADDENDUM-5 item 2: resample respondents within unit, variance of each share
    cats=[c for _,c in ans[u]]; o=T[u]['options']; S=[shares(rn.choices(cats,k=len(cats)),o) for _ in range(1000)]
    noise[u]=sum(st.variance([s[i] for s in S]) for i in range(len(o)))
json.dump(dict(H=H,HM=HM,NM=NM,noise=noise,n={u:len(v) for u,v in ans.items()}),open('aggregates.json','w'))
