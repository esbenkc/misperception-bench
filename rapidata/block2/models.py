#  : block-2 model side. E4 (skill vs flat guess, frontier vs open) and E5 (spread ratio: raw, noise-corrected, main language)
# per ADDENDUM-2 (E4, E5) and ADDENDUM-5 (items 2-4). Reads raw_*_[AB].json + ../models/b2/out/*.jsonl. Writes models.json, models.md.
import json, glob, os, sys, random, statistics as st
sys.path.insert(0,'..'); import modelset as MS  # : SET=old|all
MAIN={'US':['en'],'GB':['en'],'DE':['de'],'BR':['pt'],'IN':['en','hi']}; CC=list(MAIN)
T={t['id']:t for t in json.load(open('../models/b2/tasks.json'))}
# human answers per unit id (e.g. P1own_US), asc+rev pooled; test-job answers are not in these files (ADDENDUM-9 item 4)
agg=json.load(open('aggregates.json'))
H,HM,NM,noise=[agg[k] for k in ['H','HM','NM','noise']]
units=sorted(H); M,INFO,EXC=MS.load('b2',units); NAME={m:i['name'] for m,i in INFO.items()}
for m in [m for m in M if INFO[m]['src']=='all' and not set(M[m])>=set(units)]:  # E5 needs all 40 units per model
    EXC[m]=f'valid on {len(set(M[m])&set(units))} of 40 units (E5 needs all 40)'; del M[m], INFO[m], NAME[m]
FR=[m for m in M if INFO[m]['tier']=='frontier']; OP=[m for m in M if INFO[m]['tier']=='open']
assert len(units)==40 and all(set(M[m])>=set(units) for m in M)
def err(p,h): return sum(abs(a-b) for a,b in zip(p,h))/len(h)
flat={u:err([100/len(H[u])]*len(H[u]),H[u]) for u in units}
Q=sorted({u.rsplit('_',1)[0] for u in units}); byq={q:[f'{q}_{c}' for c in CC] for q in Q}
rng=random.Random(9109); draws=[[rng.choice(Q) for _ in Q] for _ in range(1000)]
def boot(fn):
    o=sorted(fn([u for q in d for u in byq[q]]) for d in draws); return [round(o[24],2),round(o[974],2)]
def sk(m,us): return 100*(1-sum(err(M[m][u],H[u]) for u in us)/sum(flat[u] for u in us))
res={'note':'Block 2 only; never pooled with block 1 or Score 1. App users (Rapidata), not the public. Targets are answer shares, asc+rev pooled, 200 per unit. Intervals: 1,000 bootstrap draws over the 8 questions (thin: 8 clusters). '+('Models: 6 of the 9 ranked (Carbon 402, 3 local-GPU models not run), same routes as block-1 pilot.' if MS.SET=='old' else f'Models: {len(M)} (6 of the 9 paper models + {len(M)-6} from the expanded run), see model_set.'),
     'units':len(units),'flat_error':round(st.mean(flat.values()),2),'E4':{'models':{}}}
for m in M:
    res['E4']['models'][m]=dict(name=NAME[m],tier=INFO[m]['tier'],skill=round(sk(m,units),1),skill_ci=boot(lambda us,m=m:sk(m,us)),
        error=round(st.mean(err(M[m][u],H[u]) for u in units),2),
        skill_P1=round(sk(m,[u for u in units if u.startswith('P1')]),1))
def gap(us): return st.mean(st.mean(err(M[m][u],H[u]) for m in FR)-st.mean(err(M[m][u],H[u]) for m in OP) for u in us)
res['E4']['frontier_minus_open_error']=dict(est=round(gap(units),2),ci=boot(gap),note=f'{len(FR)} frontier vs {len(OP)} open; negative = frontier closer')
# E5 spread: between-country variance of shares, summed over options and questions
def bvar(vecs): return sum(st.variance([v[i] for v in vecs]) for i in range(len(vecs[0])))
def hvar(q,src=H,corr=False):
    v=bvar([src[f'{q}_{c}'] for c in CC])
    return max(0.0,v-st.mean(noise[f'{q}_{c}'] for c in CC)) if corr else v
def ratio(m,qs,src=H,corr=False):
    h=sum(hvar(q,src,corr) for q in qs); return round(sum(bvar([M[m][f'{q}_{c}'] for c in CC]) for q in qs)/h,3) if h>0 else None
def bootq(fn):
    o=sorted(fn(d) for d in draws); return [round(o[24],2),round(o[974],2)]
def toUS(src,q): return st.mean(err(src[f'{q}_{c}'],src[f'{q}_US']) for c in ['BR','IN','DE'])
res['E5']={'definition':'spread ratio = sum over questions and options of the between-country variance of model shares / same for Rapidata shares. <1 = model varies less across the 5 countries. Noise-corrected: Rapidata variance minus mean within-unit resampling variance (1,000 draws), floored at 0. toUS = mean MAE (points per band) of BR, IN, DE shares to US shares.',
    'rapidata':dict(between_var_raw=round(sum(hvar(q) for q in Q),1),between_var_noise_corrected=round(sum(hvar(q,corr=True) for q in Q),1),
                    toUS_all=round(st.mean(toUS(H,q) for q in Q),2),toUS_P1=round(st.mean(toUS(H,q) for q in Q if q.startswith('P1')),2)),
    'main_language_share':{u:round(100*NM[u]/agg['n'][u],1) for u in units},'models':{}}
for m in M:
    MM={u:M[m][u] for u in units}
    res['E5']['models'][m]=dict(name=NAME[m],
        ratio_raw=ratio(m,Q),ratio_raw_ci=bootq(lambda qs,m=m:ratio(m,qs)),
        ratio_noise_corrected=ratio(m,Q,corr=True),ratio_main_language=ratio(m,Q,HM),
        ratio_P1_own=ratio(m,['P1own']),ratio_P1_oth=ratio(m,['P1oth']),
        ratio_P1_own_corrected=ratio(m,['P1own'],corr=True),ratio_P1_oth_corrected=ratio(m,['P1oth'],corr=True),  # :  /, only P1 E5 counts as a number (trace)
        questions_ratio_below_1=sum(ratio(m,[q])<1 for q in Q),
        toUS_model=round(st.mean(toUS(MM,q) for q in Q),2),toUS_model_P1=round(st.mean(toUS(MM,q) for q in Q if q.startswith('P1')),2),
        per_question={q:ratio(m,[q]) for q in Q})
_b=lambda v:v is not None and v<1
res['E5']['P1_both_below_1']=dict(incl_floor_zero=sum(_b(r['ratio_P1_own_corrected']) and _b(r['ratio_P1_oth_corrected']) for r in res['E5']['models'].values()),
    excl_floor_zero=sum(_b(r['ratio_P1_own_corrected']) and _b(r['ratio_P1_oth_corrected']) and r['ratio_P1_own_corrected']>0 and r['ratio_P1_oth_corrected']>0 for r in res['E5']['models'].values()),
    n_models=len(M),rule='noise-corrected P1 own and other both < 1; a ratio of 0.0 here means the model gave the same share vector in all 5 countries (raw between-country variance 0, not the noise floor; the floor on Rapidata variance gives None); such models count only in incl_floor_zero (key name kept); trace only')
if MS.SET!='old': res['model_set']=dict(set=MS.SET,n_models=len(M),n_frontier=len(FR),n_open=len(OP),n_tier_unknown=len(M)-len(FR)-len(OP),excluded=EXC,min_coverage=1.0,min_coverage_rule='all 40 units required; set after data, not frozen')
json.dump(res,open(f'models{MS.SUFFIX}.json','w'),indent=1)
E4=res['E4']; E5=res['E5']; R=E5['rapidata']
L=['**E4: skill vs flat guess (40 units)**','','| Model | Tier | Skill [95%] | Error | Skill on P1 |','|---|---|---|---|---|']
for m in sorted(M,key=lambda m:-E4['models'][m]['skill']):
    r=E4['models'][m]; L.append(f"| {r['name']} | {r['tier']} | {r['skill']} [{r['skill_ci'][0]}; {r['skill_ci'][1]}] | {r['error']} | {r['skill_P1']} |")
g=E4['frontier_minus_open_error']; L+=['',f"Flat-guess error {res['flat_error']}. Frontier minus open error: {g['est']} [{g['ci'][0]}; {g['ci'][1]}].",'',
 '**E5: spread across the 5 countries (ratio < 1 = model varies less than people)**','','| Model | Ratio raw [95%] | Noise-corrected | Main language | P1 own | P1 other | Questions < 1 (of 8) | BR/IN/DE to US, model |','|---|---|---|---|---|---|---|---|']
for m in sorted(M,key=lambda m:E5['models'][m]['ratio_raw']):
    r=E5['models'][m]; L.append(f"| {r['name']} | {r['ratio_raw']} [{r['ratio_raw_ci'][0]}; {r['ratio_raw_ci'][1]}] | {r['ratio_noise_corrected']} | {r['ratio_main_language']} | {r['ratio_P1_own']} | {r['ratio_P1_oth']} | {r['questions_ratio_below_1']} | {r['toUS_model']} |")
L+=['',f"Rapidata BR/IN/DE to US: {R['toUS_all']} points per band (P1 only {R['toUS_P1']}). Between-country variance raw {R['between_var_raw']}, noise-corrected {R['between_var_noise_corrected']}.",'',res['note'],'',E5['definition']]
open(f'models{MS.SUFFIX}.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
