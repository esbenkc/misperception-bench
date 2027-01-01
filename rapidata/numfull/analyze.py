"""Numeric full run, analysis on the cut in cut1354/ (ADDENDUM-1). Rules: PREREG.md (d0943cfd), REPORT-NOTES.md.
Numeric analysis. Items marked post_hoc were set after data."""
import json,re,glob,os,collections as C,numpy as np
CUT="cut1354"; CC=["US","GB","DE","BR","IN"]; MAIN={"US":"en","GB":"en","IN":"en","DE":"de","BR":"pt"}
Q={o["unit_id"]:o for o in json.load(open("../questions.json"))}
UNITS=[u for cc in CC for u in json.load(open("units.json"))[cc]["units"]]

data=json.load(open("cut1354/aggregates.json"))
hum=data["human"]; Hm=data["main"]; stats=data["countries"]; B=1000
H={u:h["H"] for u,h in hum.items() if h["scored"]}

def load(path):
    out={}
    for l in open(path):
        o=json.loads(l)
        if o.get("rep",1)!=1 or o["id"] in out: continue
        vs=o.get("values") or []
        out[o["id"]]=float(vs[0]) if len(vs)==1 and 0<=vs[0]<=100 else None
    return out
def slope(x,y): x=x-x.mean(); return float((x*(y-y.mean())).sum()/(x*x).sum())
def resid(z,T):
    X=np.vstack([np.ones_like(T),T,T**2,T**3]).T; b,*_=np.linalg.lstsq(X,z,rcond=None); return z-X@b
def gap(us,Href,pl,pp,rb):
    qs=sorted({u[:3] for u in us}); byq={q:[u for u in us if u[:3]==q] for q in qs}
    def stat(sel,cubic):
        T=np.array([Q[u]["T"] for u in sel]); x=np.array([Href[u]-Q[u]["T"] for u in sel]); y=np.array([pp[u]-pl[u] for u in sel])
        if cubic: x=resid(x,T); y=resid(y,T)
        return slope(x,y)
    res={}
    for cubic in (False,True):
        pt=stat(us,cubic); bs=[]
        for b in range(B):
            sel=[u for q in rb.choice(qs,len(qs)) for u in byq[q]]
            try: bs.append(stat(sel,cubic))
            except Exception: pass
        res["cubic" if cubic else "raw"]=dict(pt=pt,ci=[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))])
    return res
models={}; rb2=np.random.default_rng(1001)
for f in sorted(glob.glob("out/peoplenum/*.jsonl")):
    slug=os.path.basename(f)[:-6]; pf=f"../models/p3/out/plain/{slug}.jsonl"
    pp=load(f); pl=load(pf) if os.path.exists(pf) else {}
    m=dict(no_value_people=sum(1 for u in UNITS if pp.get(u) is None),no_value_plain=sum(1 for u in UNITS if pl.get(u) is None))
    own=[abs(pl[u]-Q[u]["T"]) for u in UNITS if pl.get(u) is not None]
    m["own_err"]=float(np.mean(own)) if own else None; m["n_own"]=len(own)
    for arm,Href in (("all",H),("main_lang",Hm)):
        us=[u for u in UNITS if u in Href and pp.get(u) is not None]
        g=[abs(pp[u]-Href[u]) for u in us]
        a=dict(n_units=len(us),guess_err=float(np.mean(g)) if g else None)
        both=[u for u in us if pl.get(u) is not None]
        for tag,sel in (("gap",both),("gap_no_q11",[u for u in both if not u.startswith("q11")])):
            a[tag]=gap(sel,Href,pl,pp,rb2) if len(sel)>=10 else None; a["n_"+tag]=len(sel)
        m[arm]=a
    models[slug]=m
# ---- references (post_hoc, set after data): people-answer = T; other-country mean of H
sc=[u for u in UNITS if u in H]
ref=dict(post_hoc=True,
  guess_T=float(np.mean([abs(Q[u]["T"]-H[u]) for u in sc])),
  other_country_mean=float(np.mean([abs(np.mean([H[v] for v in sc if v[:3]==u[:3] and v!=u])-H[u]) for u in sc if any(v[:3]==u[:3] and v!=u for v in sc)])),
  n_units=len(sc))
out=dict(cut=CUT,addendum="ADDENDUM-1.md",prereg="d0943cfd",countries=stats,users=data["users"],users_two_countries=data["users_two_countries"],
  units_scored=len(H),units_scored_main=len(Hm),units_not_scored=[(u,hum[u]["n_valid"]) for u in UNITS if u not in H],
  human=hum,models=models,reference=ref,
  note="gap slope: one sample per model over the scored units, exploratory; bootstrap over questions; 'the average person' prompt; app users the platform places in each country")
json.dump(out,open("recomputed.json","w"),indent=1)
