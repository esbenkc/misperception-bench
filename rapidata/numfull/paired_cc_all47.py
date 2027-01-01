"""All-47 extension of paired_cc.py. Paired check per country ( , post hoc, $0): d = |model people answer - H| - |T - H| per unit.
Below 0 = model beats 'people say T'. Also d vs other-country mean. Bootstrap over the units of a country (22 questions),
1000 draws, seed 10285. Sensitivity: BR and DE without units under 35 valid answers. Reads results_cut.json + out/peoplenum."""
import json,numpy as np
R=json.load(open("results_cut.json")); hum=R["human"]; CC=["US","GB","DE","BR","IN"]
H={u:h["H"] for u,h in hum.items() if h["scored"]}; T={u:h["T"] for u,h in hum.items()}; nv={u:h["n_valid"] for u,h in hum.items()}
def load(p):
    o={}
    for l in open(p):
        x=json.loads(l)
        if x.get("rep",1)!=1 or x["id"] in o: continue
        v=x.get("values") or []; o[x["id"]]=float(v[0]) if len(v)==1 and 0<=v[0]<=100 else None
    return o
top=sorted(R["models"],key=lambda s:R["models"][s]["all"]["guess_err"])
oc={u:np.mean([H[v] for v in H if v[:3]==u[:3] and v!=u]) for u in H}
rng=np.random.default_rng(10285); out={"top5":top,"rule":"d<0 favours the model; CI over units within country","models":{}}
def ci(d):
    d=np.array(d); bs=[d[rng.integers(len(d),size=len(d))].mean() for _ in range(1000)]
    return dict(mean=float(d.mean()),ci=[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))],n=len(d))
for s in top:
    pp=load(f"out/peoplenum/{s}.jsonl"); m={}
    for cc in CC:
        us=[u for u in H if u.endswith(cc) and pp.get(u) is not None]
        m[cc]=dict(vs_T=ci([abs(pp[u]-H[u])-abs(T[u]-H[u]) for u in us]),
                   vs_other=ci([abs(pp[u]-H[u])-abs(oc[u]-H[u]) for u in us]))
        if cc in("BR","DE"):
            u35=[u for u in us if nv[u]>=35]
            m[cc+"_ge35"]=dict(vs_T=ci([abs(pp[u]-H[u])-abs(T[u]-H[u]) for u in u35]))
    m["countries_beating_T"]=sum(1 for cc in CC if m[cc]["vs_T"]["ci"][1]<0)
    out["models"][s]=m
out["units_ge35"]={cc:sum(1 for u in H if u.endswith(cc) and nv[u]>=35) for cc in ("BR","DE")}
json.dump(out,open("recomputed_paired_cc_all47.json","w"),indent=1)
