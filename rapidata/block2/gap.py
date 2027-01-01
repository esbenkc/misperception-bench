#  : block-2 per-country gap (ADDENDUM-9 item 3): all A answers vs all B answers per unit; pairing numbers (ADDENDUM-5); E6 lead only.
import json,glob,random,statistics as st
MAIN={'US':['en'],'GB':['en'],'DE':['de'],'BR':['pt'],'IN':['en','hi']}
P1=['Under 1%','1% to 10%','10% to 25%','25% to 50%','Over 50%']; P1MID=[0.5,5.5,17.5,37.5,75]
SH=['Under 25%','25% to 50%','50% to 75%','Over 75%']; SHMID=[12.5,37.5,62.5,87.5]
rows={}  # (country,pair,side) -> list of (userId,lang,category)
for f in sorted(glob.glob('raw_*_*_[AB].json')):
    _,c,o,side=f[:-5].split('_')
    for r in json.load(open(f))['results']:
        p=r['privateMetadata']['unit_id'][:2]
        for d in r['detailedResults']:
            u=d['userDetails']; rows.setdefault((c,p,side),[]).append((u['userId'],u.get('language'),d['selectedCategory']))
def own_score(p,cats):  # P1: mean band midpoint (%); P2-P4: % Yes
    return st.mean(P1MID[P1.index(x)] for x in cats) if p=='P1' else 100*sum(x=='Yes' for x in cats)/len(cats)
def oth_score(p,cats):
    return st.mean((P1MID[P1.index(x)] if p=='P1' else SHMID[SH.index(x)]) for x in cats)
rng=random.Random(9108)
def ci(p,a,b,B=1000):
    out=sorted(oth_score(p,[rng.choice(b) for _ in b])-own_score(p,[rng.choice(a) for _ in a]) for _ in range(B)); return [round(out[24],1),round(out[974],1)]
res={'note':'gap = guess about others minus own view. P1: mean band midpoint in % (0.5,5.5,17.5,37.5,75). P2-P4: mean guessed share (band midpoints 12.5..87.5) minus % answering Yes. Midpoints are a scoring choice made after data (not frozen); band shares are given too. App users, not the public. Test-job answers excluded (ADDENDUM-9 item 4).','units':{},'pairing':{}}
for c in MAIN:
    Aids={x[0] for p in ['P1','P2','P3','P4'] for x in rows[(c,p,'A')]}; Bids={x[0] for p in ['P1','P2','P3','P4'] for x in rows[(c,p,'B')]}
    res['pairing'][c]=dict(A_users=len(Aids),B_users=len(Bids),paired=len(Aids&Bids),B_without_A=len(Bids-Aids),share_A_paired=round(100*len(Aids&Bids)/len(Aids),1))
    for p in ['P1','P2','P3','P4']:
        A=rows[(c,p,'A')]; Bq=rows[(c,p,'B')]; a=[x[2] for x in A]; b=[x[2] for x in Bq]
        am=[x[2] for x in A if x[1] in MAIN[c]]; bm=[x[2] for x in Bq if x[1] in MAIN[c]]
        Ao={x[0]:x[2] for x in A}; pr=[(Ao[x[0]],x[2]) for x in Bq if x[0] in Ao]
        g=oth_score(p,b)-own_score(p,a)
        cats_own=P1 if p=='P1' else ['Yes','Unsure','No']; cats_oth=P1 if p=='P1' else SH
        res['units'][f'{p}_{c}']=dict(n_A=len(a),n_B=len(b),own=round(own_score(p,a),1),guess=round(oth_score(p,b),1),gap=round(g,1),gap_ci=ci(p,a,b),
            own_shares={k:round(100*a.count(k)/len(a),1) for k in cats_own},guess_shares={k:round(100*b.count(k)/len(b),1) for k in cats_oth},
            main_lang=dict(n_A=len(am),n_B=len(bm),gap=round(oth_score(p,bm)-own_score(p,am),1) if am and bm else None),
            E6_lead_paired=dict(n=len(pr),gap=round(oth_score(p,[y for _,y in pr])-own_score(p,[x for x,_ in pr]),1) if pr else None))
json.dump(res,open('gap.json','w'),indent=1)
L=['| Unit | n A/B | Own | Guess | Gap [95%] | Main-lang gap (n A/B) | Paired n, gap (lead) |','|---|---|---|---|---|---|---|']
for k,v in res['units'].items():
    m=v['main_lang']; e=v['E6_lead_paired']
    L.append(f"| {k} | {v['n_A']}/{v['n_B']} | {v['own']} | {v['guess']} | {v['gap']} [{v['gap_ci'][0]}; {v['gap_ci'][1]}] | {m['gap']} ({m['n_A']}/{m['n_B']}) | {e['n']}, {e['gap']} |")
L+=['','| Country | A users | B users | Paired | B without A | % A paired |','|---|---|---|---|---|---|']
for c,v in res['pairing'].items(): L.append(f"| {c} | {v['A_users']} | {v['B_users']} | {v['paired']} | {v['B_without_A']} | {v['share_A_paired']} |")
L+=['',res['note']]
open('gap.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
