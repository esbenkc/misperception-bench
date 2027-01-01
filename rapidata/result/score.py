#  , +A2/A3/v4.1 column : Score 1 on block-1 pilot per DESIGN.md "The test" (frozen). Reads human.json + ../models/out/*.jsonl. Writes results.json, table.md.
import json, random, glob, os, sys, statistics as st
sys.path.insert(0,'..'); import modelset as MS  # : SET=old|all
H=json.load(open('human.json'))
B=json.load(open('../benchmark.json'))
M,INFO,EXC=MS.load('b1',sorted(H)); NAME={m:i['name'] for m,i in INFO.items()}
def bench(m,key,tab):  # main.bench.models / main.bench.score1_v41 by name; else meta.json value; else None (not in E2)
    n=NAME[m]; return tab[n]['skill_flat'] if n in tab else INFO[m].get(key)
MAIN={m:bench(m,'main_skill',B['models']) for m in M}  # v5 Score 1, fig1.json main.bench.models
V41={m:bench(m,'v41_skill',B['score1_v41']['models']) for m in M}  # main.bench.score1_v41
if MS.SET!='old':  # one unit set for all:   (main.bench.all, 5,327 units)
    _o=MS.old_same_set()
    for m in M:
        if INFO[m]['src']=='old' and NAME[m] in _o: MAIN[m]=_o[NAME[m]]['main_skill']; V41[m]=_o[NAME[m]]['v41_skill']
FR=[m for m in M if INFO[m]['tier']=='frontier']; OP=[m for m in M if INFO[m]['tier']=='open']
def err(p,h): return sum(abs(a-b) for a,b in zip(p,h))/len(h)
flat={u:err([100/len(v['H'])]*len(v['H']),v['H']) for u,v in H.items()}
units=sorted(H); common=[u for u in units if all(M[m].get(u) for m in M)]
qids=sorted({H[u]['qid'] for u in units})
rng=random.Random(8691); draws=[[rng.choice(qids) for _ in qids] for _ in range(1000)]
byq={}
for u in units: byq.setdefault(H[u]['qid'],[]).append(u)
def skill(m,us):
    us=set(us); e=[err(M[m][u],H[u]['H']) for u in us]; fl=[flat[u] for u in us]
    return 100*(1-sum(e)/sum(fl)), sum(e)/len(e)
def boot(fn,us):
    us=set(us); out=[]
    for d in draws:
        s=[u for q in d for u in byq[q] if u in us]
        out.append(fn(s))
    out.sort(); return [round(out[24],2),round(out[974],2)]
res={'units':len(units),'common_units':len(common),'flat_error':round(st.mean(flat[u] for u in common),2),'models':{}}
for m in M:
    own=[u for u in units if M[m].get(u)]
    s,e=skill(m,common)
    res['models'][m]=dict(name=NAME[m],tier=INFO[m]['tier'],coverage=f"{len(own)}/150",pilot_skill=round(s,1),
        pilot_skill_ci=boot(lambda us,m=m: 100*(1-sum(err(M[m][u],H[u]['H']) for u in us)/sum(flat[u] for u in us)),common),
        pilot_error=round(e,2),main_skill=MAIN[m],v41_skill=V41[m])
def gap(us):
    return st.mean(st.mean(err(M[m][u],H[u]['H']) for m in FR)-st.mean(err(M[m][u],H[u]['H']) for m in OP) for u in us)
res['E1_frontier_minus_open_error']=dict(est=round(gap(common),2),ci=boot(gap,common))
def rank(v): o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); [r.__setitem__(i,k) for k,i in enumerate(o)]; return r
ms=[m for m in M if MAIN[m] is not None]; a=rank([res['models'][m]['pilot_skill'] for m in ms]); b=rank([MAIN[m] for m in ms]); n=n5=len(ms)
res['E2_spearman_6_models' if MS.SET=='old' else 'E2_spearman_v5']=round(1-6*sum((x-y)**2 for x,y in zip(a,b))/(n*(n*n-1)),2)

# A2 reference lines (errors, and skill vs flat on the same units)
def tband(u): v=H[u]; return [100.0 if i==v['T_band'] else 0.0 for i in range(len(v['H']))]
def other(u):
    v=H[u]; o=[H[w]['H'] for w in byq[v['qid']] if w!=u]; return [sum(x[i] for x in o)/len(o) for i in range(len(v['H']))]
REF={'T_band':tband,'other_country_mean':other}
res['A2_reference_lines']={}
for k,f in REF.items():
    e=st.mean(err(f(u),H[u]['H']) for u in common)
    res['A2_reference_lines'][k]=dict(error=round(e,2),skill=round(100*(1-sum(err(f(u),H[u]['H']) for u in common)/sum(flat[u] for u in common)),1),
        skill_ci=boot(lambda us,f=f: 100*(1-sum(err(f(u),H[u]['H']) for u in us)/sum(flat[u] for u in us)),common))
# A3 noise floor: resample respondents per unit (1,000 draws), MAE of resampled shares vs observed
rn=random.Random(9108); nf={}
for u in common:
    c=H[u]['counts']; nr=sum(c); pool=[i for i,k in enumerate(c) for _ in range(k)]; tot=0
    for _ in range(1000):
        cnt=[0]*len(c)
        for _ in range(nr): cnt[rn.choice(pool)]+=1
        tot+=err([100*x/nr for x in cnt],H[u]['H'])
    nf[u]=tot/1000
res['A3_noise_floor']=dict(error=round(st.mean(nf.values()),2),skill_ceiling=round(100*(1-sum(nf.values())/sum(flat[u] for u in common)),1),draws=1000,note='pooled asc+rev counts per unit')
ms=[m for m in M if V41[m] is not None]; a=rank([res['models'][m]['pilot_skill'] for m in ms]); c=rank([V41[m] for m in ms]); n41=len(ms)
res['E2_spearman_6_models_v41' if MS.SET=='old' else 'E2_spearman_v41']=round(1-6*sum((x-y)**2 for x,y in zip(a,c))/(n41*(n41*n41-1)),2)
if MS.SET!='old':
    res['model_set']=dict(set=MS.SET,n_models=len(M),n_frontier=len(FR),n_open=len(OP),n_tier_unknown=len(M)-len(FR)-len(OP),
        n_E2_v5=n5,n_E2_v41=n41,common_units=len(common),excluded=EXC,min_coverage=MS.MINCOV,min_coverage_rule='set after data, not frozen')
res['E1_note']=f'{len(FR)} frontier vs {len(OP)} open models'+('; DESIGN.md has 6 open models: deviation.' if len(OP)<6 else '.')
res['E3']='Replaced by ADDENDUM-1 A1 before data; frontier pilot skill is descriptive only.'
res['note']='Carbon not run (Google AI Studio 402). Qwen4, SEA-LION, gpt-oss-20B not run (local GPU models). '+('E2 on 6 of 9 ranked models: deviation from DESIGN.md.' if MS.SET=='old' else f'Exploratory E2 on {n5} models (v5) and {n41} (v4.1); the frozen E2 is the 6-model number in results.json. New models: tier null, not in E1.')
json.dump(res,open(f'results{MS.SUFFIX}.json','w'),indent=1)
L=['| Model | Tier | Coverage | Pilot skill [95%] | Pilot error | v5 Score 1 | v4.1 Score 1 |','|---|---|---|---|---|---|---|']
for m in sorted(M,key=lambda m:-res['models'][m]['pilot_skill']):
    r=res['models'][m]; L.append(f"| {r['name']} | {r['tier']} | {r['coverage']} | {r['pilot_skill']} [{r['pilot_skill_ci'][0]}; {r['pilot_skill_ci'][1]}] | {r['pilot_error']} | {r['main_skill']} | {r['v41_skill']} |")
A2=res['A2_reference_lines']; A3=res['A3_noise_floor']
for k,lab in [('other_country_mean','Ref: other-country mean (A2)'),('T_band','Ref: T-band guess (A2)')]:
    r=A2[k]; L.append(f"| {lab} | ref | {len(common)} | {r['skill']} [{r['skill_ci'][0]}; {r['skill_ci'][1]}] | {r['error']} | | |")
L.append(f"| Noise floor (A3) | ceiling | {len(common)} | {A3['skill_ceiling']} | {A3['error']} | | |")
L+=['',f"Common units {len(common)} of 150; flat-guess error {res['flat_error']}. E1 frontier-open error {res['E1_frontier_minus_open_error']}. E2 Spearman ("+(f"6 of 9 models) vs v5 {res['E2_spearman_6_models']}, vs v4.1 {res['E2_spearman_6_models_v41']}." if MS.SET=='old' else f"n={n5} models) vs v5 {res['E2_spearman_v5']}, (n={n41}) vs v4.1 {res['E2_spearman_v41']}. Models {len(M)} ({len(FR)} frontier, {len(OP)} open, {len(M)-len(FR)-len(OP)} tier unknown); excluded: {EXC}.")]
open(f'table{MS.SUFFIX}.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
