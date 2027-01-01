"""Numeric full run, analysis on the cut in cut1354/ (ADDENDUM-1). Rules: PREREG.md (d0943cfd), REPORT-NOTES.md.
Numeric analysis. Items marked post_hoc were set after data."""
import json,re,glob,os,collections as C,numpy as np
CUT="cut1354"; CC=["US","GB","DE","BR","IN"]; MAIN={"US":"en","GB":"en","IN":"en","DE":"de","BR":"pt"}
Q={o["unit_id"]:o for o in json.load(open("../questions.json"))}
UNITS=[u for cc in CC for u in json.load(open("units.json"))[cc]["units"]]
def parse(s):
    s=re.sub(r"\s+","",s or ""); inner=False; pct=False
    if s.endswith("%"): s=s[:-1]; pct=True
    ok=bool(re.fullmatch(r"[0-9]{1,3}",s)) and int(s)<=100
    return (int(s) if ok else None), pct
# ---- human side
ans=C.defaultdict(list); stats={}; seen=C.defaultdict(set); rng=np.random.default_rng(1001)
for cc in CC:
    f,=glob.glob(f"{CUT}/*_{cc}.json"); d=json.load(open(f))
    tot=inv=pctn=repair=0; lang=C.Counter(); per={}
    for r in d["results"]:
        u=r["privateMetadata"]["unit_id"]; rows=[]
        for x in r.get("detailedResults",[]):
            raw=x.get("answerText") or ""; ud=x["userDetails"]; v,p=parse(raw)
            if re.search(r"\S\s+\S",raw.strip()) and v is not None: repair+=1
            tot+=1; lang[ud.get("language")]+=1; pctn+=p; seen[ud["userId"]].add(cc)
            if v is None: inv+=1
            rows.append((ud["userId"],v,ud.get("language"),p))
        per[u]=rows
    dups=0
    for u in sorted(per):
        by=C.defaultdict(list)
        for row in per[u]: by[row[0]].append(row)
        for uid,rs in by.items():
            if len(rs)>1: dups+=len(rs)-1
            ans[u].append(rs[int(rng.integers(len(rs)))])
    stats[cc]=dict(source=f,answers=tot,invalid=inv,invalid_share=inv/tot,pct_flag_share=pctn/tot,inner_space_repairs=repair,
                   repeats_dropped=dups,main_lang_share=lang[MAIN[cc]]/tot,lang_top=lang.most_common(4))
def H_of(rows):
    v=[r[1] for r in rows if r[1] is not None]
    return v
H={};Hm={};hum={}
for u in UNITS:
    v=H_of(ans[u]); vm=[r[1] for r in ans[u] if r[1] is not None and r[2]==MAIN[u[-2:]]]
    a=np.array(v,float); T=Q[u]["T"]
    hum[u]=dict(n_answers=len(ans[u]),n_valid=len(v),n_valid_main=len(vm),T=T,scored=len(v)>=30,
        H=float(a.mean()) if len(v) else None,median=float(np.median(a)) if len(v) else None,
        share0=float((a==0).mean()) if len(v) else None,share100=float((a==100).mean()) if len(v) else None,
        x10=float((a%10==0).mean()) if len(v) else None,at50=float((a==50).mean()) if len(v) else None)
    if len(v)>=30: H[u]=float(a.mean())
    if len(vm)>=30: Hm[u]=float(np.mean(vm))
# person bootstrap for H CI (resample userIds within country)
B=1000; rb=np.random.default_rng(1001)
for cc in CC:
    us=[u for u in UNITS if u.endswith(cc) and u in H]
    ids=sorted({r[0] for u in us for r in ans[u]}); idx={k:i for i,k in enumerate(ids)}
    draws={u:[] for u in us}
    for b in range(B):
        w=np.bincount(rb.integers(len(ids),size=len(ids)),minlength=len(ids))
        for u in us:
            num=den=0.0
            for uid,v,_,_ in ans[u]:
                if v is not None: k=w[idx[uid]]; num+=k*v; den+=k
            draws[u].append(num/den if den else np.nan)
    for u in us: hum[u]["H_ci"]=[float(np.nanpercentile(draws[u],2.5)),float(np.nanpercentile(draws[u],97.5))]

for c in stats.values():
    c.pop("lang_top")
    c.pop("source")
json.dump(dict(human=hum,main=Hm,countries=stats,users=len(seen),users_two_countries=sum(len(v)>1 for v in seen.values())),open("aggregates.json","w"))
