""" : cleaned levels + random-drop control (RULES.md c486ab4b + ADDENDUM-1 b6613159). Stays on the mini.
Writes results.json, table.md, prevalence.json (adds F5). No number typed by hand."""
import json, os, sys, random, collections, statistics as st
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(HERE)
sys.path.insert(0,HERE); sys.path.insert(0,W); os.environ['SET']='all'
from features import rows, people, MAIN
import modelset as MS
NC=int(os.environ.get('NCTRL','200')); K3=int(os.environ.get('K3','1000')); K3C=int(os.environ.get('K3C','200'))
R=list(rows()); P=people(R); N=len(R)
base=lambda r: r['unit'].replace('_asc','').replace('_rev','')
F1={u for u,p in P.items() if len(p['job_ccs'])>1}
F2={u for u,p in P.items() if p['n']>=10 and (p['first']>=.9*p['n'] or p['last']>=.9*p['n'])}
F6={u for u,p in P.items() if p['n']>40}
g=collections.defaultdict(list)
for i,r in enumerate(R): g[(r['uid'],r['block'],r['side'],base(r))].append(i)
rng=random.Random(1001); F3drop=set()
for k in sorted(g):
    v=g[k]
    if len(v)>1: keep=rng.choice(v); F3drop|={i for i in v if i!=keep}
f12=np.array([r['uid'] in F1 or r['uid'] in F2 for r in R]); f3=np.array([i in F3drop for i in range(N)])
f4=np.array([r['lang']!=MAIN[r['job_cc']] for r in R]); f5=np.array([r['score']<0.5 for r in R]); f6=np.array([r['uid'] in F6 for r in R])
L1=~f12&~f3
LV={'L0':np.ones(N,bool),'L1':L1,'L2':L1&~f4,'L3':L1&~f4&~f5&~f6,'L1+F5':L1&~f5,'L1+F6':L1&~f6}
# prevalence: F5 (C3)
pv=json.load(open(os.path.join(HERE,'prevalence.json')))
pv['F5']={'people_any_answer_below_0.50':len({r['uid'] for r in R if r['score']<0.5}),'answers_below_0.50':int(f5.sum()),
          'answers_below_0.50_per_block_country':{f"{b}_{c}":int(sum(1 for r in R if r['block']==b and r['job_cc']==c and r['score']<0.5)) for b in ['b1','b2'] for c in MAIN}}
pv['addendum_sha256']=open(os.path.join(HERE,'RULES.original-hashes')).read().split()[-2]
json.dump(pv,open(os.path.join(HERE,'prevalence.json'),'w'),indent=1)
# ---------- block 1 ----------
Q={q['unit_id']:q for q in json.load(open(os.path.join(W,'questions.json')))}
b1=[i for i,r in enumerate(R) if r['block']=='b1']; U1=sorted({R[i]['unit'] for i in b1})
uidx={u:np.array([i for i in b1 if R[i]['unit']==u]) for u in U1}
opt={i:Q[R[i]['unit']]['options'].index(R[i]['choice']) for i in b1}
uopt={u:np.array([opt[i] for i in uidx[u]]) for u in U1}
M,INFO,EXC=MS.load('b1',U1); NAME={m:i['name'] for m,i in INFO.items()}
OLD=[m for m in M if INFO[m]['src']=='old']; ALL=list(M)
FB=json.load(open('../benchmark.json'))
_o=MS.old_same_set()
def mainsk(m,setname,key):
    if setname=='old':
        tab=FB['models'] if key=='main_skill' else FB['score1_v41']['models']; return tab.get(NAME[m],{}).get('skill_flat')
    if INFO[m]['src']=='old': return _o.get(NAME[m],{}).get(key)
    return INFO[m].get(key)
SETS={'old6':OLD,'all':ALL}
COMMON={s:[u for u in U1 if all(M[m].get(u) for m in ms)] for s,ms in SETS.items()}
FR=[m for m in OLD if INFO[m]['tier']=='frontier']; OP=[m for m in OLD if INFO[m]['tier']=='open']
byq=collections.defaultdict(list)
for u in U1: byq[Q[u]['qid']].append(u)
def err(p,h): return float(np.abs(np.asarray(p,float)-np.asarray(h,float)).mean())
def rank(v): return st.mean([0]) if not v else list(np.argsort(np.argsort(v)))
def spear(a,b):
    a,b=rank(a),rank(b); n=len(a); return 1-6*sum((x-y)**2 for x,y in zip(a,b))/(n*(n*n-1))
def b1stats(H, counts, k3, rs):
    out={}
    flat={u:err([100/len(H[u])]*len(H[u]),H[u]) for u in U1}
    for s,ms in SETS.items():
        cu=COMMON[s]; fl=sum(flat[u] for u in cu)
        sk={m:100*(1-sum(err(M[m][u],H[u]) for u in cu)/fl) for m in ms}
        out[f'skill_{s}']=sk
        for key,lab in [('main_skill','v5'),('v41_skill','v41')]:
            mm=[m for m in ms if mainsk(m,s,key) is not None]
            out[f'E2_{s}_{lab}']=spear([sk[m] for m in mm],[mainsk(m,s,key) for m in mm])
    cu=COMMON['old6']
    out['E1']=st.mean(st.mean(err(M[m][u],H[u]) for m in FR)-st.mean(err(M[m][u],H[u]) for m in OP) for u in cu)
    cu=COMMON['all']; fl=sum(flat[u] for u in cu)
    oth={u:np.mean([H[w] for w in byq[Q[u]['qid']] if w!=u],axis=0) for u in cu}
    out['A2_other_skill']=100*(1-sum(err(oth[u],H[u]) for u in cu)/fl)
    nf=[]
    for u in cu:
        c=counts[u]; n=int(c.sum()); p=c/n
        sim=rs.multinomial(n,p,size=k3)/n*100; nf.append(float(np.abs(sim-p*100).mean()))
    out['A3_floor_error']=float(np.mean(nf)); out['A3_ceiling']=100*(1-sum(nf)/fl)
    out['flat_error']=float(np.mean([flat[u] for u in cu]))
    return out
def b1H(mask=None, keep=None):
    H,C={},{}
    for u in U1:
        o=uopt[u] if keep is None else uopt[u][keep[u]]
        if mask is not None: o=uopt[u][mask[uidx[u]]]
        c=np.bincount(o,minlength=len(Q[u]['options'])).astype(float); C[u]=c; H[u]=100*c/c.sum()
    return H,C
# ---------- block 2 (P1 gap) ----------
MID=[0.5,5.5,17.5,37.5,75]; P1=['Under 1%','1% to 10%','10% to 25%','25% to 50%','Over 50%']
b2=[i for i,r in enumerate(R) if r['block']=='b2']
def b2idx(c,side,q): return np.array([i for i in b2 if R[i]['job_cc']==c and base(R[i])==f'{q}{"own" if side=="A" else "oth"}_{c}'])
P1I={(c,s):b2idx(c,s,'P1') for c in MAIN for s in 'AB'}
mid=np.array([MID[P1.index(R[i]['choice'])] if R[i]['block']=='b2' and R[i]['choice'] in P1 else np.nan for i in range(N)])
uidarr=np.array([r['uid'] for r in R])
def p1gap(selA,selB): return float(mid[selB].mean()-mid[selA].mean())
def p1ci(selA,selB,rs,B=1000,person=False):
    out=[]
    if person:
        def grp(sel):
            d=collections.defaultdict(list)
            for i in sel: d[uidarr[i]].append(mid[i])
            return [np.array(v) for v in d.values()]
        gA,gB=grp(selA),grp(selB)
        for _ in range(B):
            a=np.concatenate([gA[j] for j in rs.integers(0,len(gA),len(gA))]); b=np.concatenate([gB[j] for j in rs.integers(0,len(gB),len(gB))])
            out.append(b.mean()-a.mean())
    else:
        a,b=mid[selA],mid[selB]
        for _ in range(B): out.append(b[rs.integers(0,len(b),len(b))].mean()-a[rs.integers(0,len(a),len(a))].mean())
    return [round(float(np.percentile(out,2.5)),2),round(float(np.percentile(out,97.5)),2)]
def b2stats(sel): return {c:p1gap(sel[(c,'A')],sel[(c,'B')]) for c in MAIN}
# ---------- run ----------
rsA=np.random.default_rng(9108); rsC=np.random.default_rng(9524)
res={'rules_sha256':'c486ab4b','addendum_sha256':pv['addendum_sha256'][:8],'n_control':NC,'levels':{},
     'note':'Exploratory. Rules set after raw data was seen. Raw (L0) numbers stay the reported ones. MOVED = outside 2.5-97.5 % of 200 random-drop controls with the same n per unit. L1+F4 is identical to L2. App users the platform places in each country.',
     'models':{s:[NAME[m] for m in ms] for s,ms in SETS.items()},'common_units':{s:len(v) for s,v in COMMON.items()}}
def flatten(d,pre=''):
    o={}
    for k,v in d.items():
        if isinstance(v,dict): o.update(flatten(v,pre+k+'.'))
        else: o[pre+k]=v
    return o
for lv,mask in LV.items():
    H,C=b1H(mask=mask); s1=b1stats(H,C,K3,rsA)
    sel={k:v[mask[v]] for k,v in P1I.items()}; s2=b2stats(sel)
    entry={'n_b1':{c:int(sum(mask[uidx[u]].sum() for u in U1 if u.endswith(c))) for c in MAIN},
           'n_b2_P1':{c:[int(len(sel[(c,'A')])),int(len(sel[(c,'B')]))] for c in MAIN},
           'thin_units_b1':sum(int(mask[uidx[u]].sum())<50 for u in U1),
           'b1':s1,'P1_gap':s2,
           'P1_gap_ci_answers':{c:p1ci(sel[(c,'A')],sel[(c,'B')],rsA) for c in MAIN},
           'P1_gap_ci_persons':{c:p1ci(sel[(c,'A')],sel[(c,'B')],rsA,person=True) for c in MAIN}}
    if lv!='L0':
        kb1={u:int(mask[uidx[u]].sum()) for u in U1}; kb2={k:int(mask[v].sum()) for k,v in P1I.items()}
        ctrl=[]
        for _ in range(NC):
            keep={u:rsC.choice(len(uidx[u]),kb1[u],replace=False) for u in U1}
            Hc,Cc=b1H(keep=keep); c1=b1stats(Hc,Cc,K3C,rsC)
            selc={k:v[rsC.choice(len(v),kb2[k],replace=False)] for k,v in P1I.items()}
            ctrl.append(flatten({'b1':c1,'P1_gap':b2stats(selc)}))
        obs=flatten({'b1':s1,'P1_gap':s2}); mv={}
        for k,x in obs.items():
            vals=[c[k] for c in ctrl]; lo,hi=np.percentile(vals,[2.5,97.5])
            mv[k]={'value':round(x,3),'ctrl':[round(float(lo),3),round(float(hi),3)],'moved':bool(x<lo or x>hi)}
        entry['control']=mv
    res['levels'][lv]=entry
    print(lv,'done',flush=True)
# ---------- diagnostics ----------
# C6 order stability (persons with both orders of a question), per block, country, language
stab=collections.defaultdict(lambda:[0,0])
for k,v in g.items():
    if len(v)==2:
        a,b=R[v[0]],R[v[1]]
        if a['order']!=b['order']:
            for key in [(a['block'],a['job_cc'],'all'),(a['block'],a['job_cc'],a['lang'])]:
                stab[key][0]+=a['choice']==b['choice']; stab[key][1]+=1
res['diag_order_stability']={f'{b}_{c}_{l}':{'same_pct':round(100*s/n,1),'n_pairs':n} for (b,c,l),(s,n) in sorted(stab.items()) if n>=30}
res['diag_order_stability_chance_pct']={'b1':25.0,'b2_P1':20.0,'b2_P2-P4_own':33.3,'b2_P2-P4_guess':25.0}
# language diagnostic (RULES.md): within country, block 1, on L1: foreign-language vs main-language answers, MAE per band, permutation interval
rp=np.random.default_rng(1001); lang={}
for c in MAIN:
    groups=[('all_foreign',lambda i:f4[i])]+([('de_vs_en',lambda i:R[i]['lang']=='en'),('de_vs_other',lambda i:f4[i] and R[i]['lang']!='en')] if c=='DE' else [])
    for gname,isg in groups:
        d=[];perm=[]
        us=[u for u in U1 if u.endswith(c)]
        data=[]
        for u in us:
            ii=[i for i in uidx[u] if L1[i]]; mn=[opt[i] for i in ii if not f4[i]]; fg=[opt[i] for i in ii if isg(i)]
            if len(fg)>=5: data.append((np.array(mn),np.array(fg),len(Q[u]['options'])))
        if not data: continue
        def mae(a,b,k): return float(np.abs(100*np.bincount(a,minlength=k)/len(a)-100*np.bincount(b,minlength=k)/len(b)).mean())
        obs=np.mean([mae(a,b,k) for a,b,k in data])
        for _ in range(200):
            vals=[]
            for a,b,k in data:
                allv=np.concatenate([a,b]); rp.shuffle(allv); vals.append(mae(allv[:len(a)],allv[len(a):],k))
            perm.append(np.mean(vals))
        lang[f'{c}_{gname}']={'units':len(data),'n_group':int(sum(len(b) for _,b,_ in data)),'mae_pts':round(obs,2),'perm_95':[round(float(np.percentile(perm,2.5)),2),round(float(np.percentile(perm,97.5)),2)]}
res['diag_language_b1_L1']=lang
json.dump(res,open(os.path.join(HERE,'results.json'),'w'),indent=1,default=float)
print('ok')
