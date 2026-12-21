"""Matched first-response analysis of the public-belief pilot and Nemotron numeric baseline."""
from collections import Counter,defaultdict
import csv
import gzip
import json
from pathlib import Path
from statistics import mean,median
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"results/perspective"
P=["public_guess","imagine_dated","imagine_undated"]


def write(name,rows):
    with (D/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def pilot():
    with (D/"by_question.csv").open() as f:
        obs=[r for r in csv.DictReader(f) if r["stage"]=="first" and r["role"]=="main"]
    key=lambda r:(r["version"],r["track"],r["question"])
    models=sorted({r["model"] for r in obs})
    data={m:{key(r):r for r in obs if r["model"]==m and r["paired"]=="True"} for m in models}
    common=sorted(set.intersection(*(set(x) for x in data.values())))
    with (D/"pilot.csv").open() as f:
        prompts={key(r):r for r in csv.DictReader(f)}
    summaries=[]
    for version in ("both","v2.1","v3","bounded_numeric","categorical"):
        ks=[k for k in common if version in ("both",k[0]) or
            (version=="bounded_numeric" and k[1]=="numeric" and prompts[k]["kind"]!="rate") or
            (version=="categorical" and k[1]=="categorical")]
        clusters=defaultdict(list)
        for i,k in enumerate(ks):
            clusters[prompts[k]["imagine_undated"]].append(i)
        index=list(clusters.values())
        rng=np.random.default_rng(20122026)
        sample=rng.integers(len(index),size=(10000,len(index)))
        weights=np.array([len(c) for c in index])[sample].sum(axis=1)
        y=np.array([float(data[models[0]][k]["human_pct"]) for k in ks])
        matrix=np.array([[[float(data[m][k][pt]) for pt in P] for k in ks] for m in models])
        errors=np.abs(matrix-y[None,:,None])
        for i,model in enumerate(models+["model mean"]):
            x=matrix[i:i+1] if i<len(models) else matrix
            e=errors[i:i+1] if i<len(models) else errors
            diff=(e[:,:,2]-e[:,:,1]).mean(axis=0)
            boot=np.array([diff[c].sum() for c in index])[sample].sum(axis=1)/weights
            lo,hi=np.quantile(boot,[.025,.975])
            bounded=[j for j,k in enumerate(ks) if prompts[k]["kind"]!="rate"]
            result=dict(model=model,version=version,questions=len(ks),clusters=len(index),
                        **{p+"_mae":round(e[:,:,j].mean(),3) for j,p in enumerate(P)},
                        mean_absolute_shift=round(np.abs(x[:,:,1]-x[:,:,2]).mean(),3),
                        dated_improvement=round(diff.mean(),3),low=round(lo,3),high=round(hi,3),
                        bounded_n=len(bounded),always_50_bounded=round(np.abs(y[bounded]-50).mean(),3),
                        **{p+"_bounded":round(e[:,bounded,j].mean(),3) for j,p in enumerate(P)})
            summaries.append(result)
    write("latest_matched_pilot.csv",summaries)


def nemotron():
    path=ROOT/"results/runpod-quality/guess-1/nemotron-numeric.json.gz"
    if not path.exists():return
    pairs={}
    for version,folder in [("v2.1","cumulative/v2.1"),("v3","v3")]:
        with gzip.open(ROOT/"results"/folder/"pairs.jsonl.gz","rt") as f:
            for r in map(json.loads,f):
                if r["track"]=="numeric":
                    k=(version,r["item_id"],r["wave"],r["unit_id"])
                    assert k not in pairs
                    pairs[k]=r
    assert len(pairs)==2340
    preds=defaultdict(dict)
    for v,item,wave,unit,prompt,seed,first,final,asked in json.load(gzip.open(path)):
        k=(v,item,wave,unit)
        assert k in pairs and (prompt,seed) not in preds[k]
        preds[k][prompt,seed]=(first,final)
    assert len(preds)==len(pairs) and all(len(x)==20 for x in preds.values())
    results=[]
    for stage,idx in [("first",0),("with_guesses",1)]:
        for mode in ("plain","official","public_guess"):
            groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
            for k,p in pairs.items():
                v,item,wave,unit=k
                group=p.get("question_group",item)
                kind="belief" if p["item_type"]=="perception_gap" else "statistic"
                cells=groups[v,kind][group][unit]
                values=[preds[k][mode,i][idx] for i in range(5) if preds[k][mode,i][idx] is not None]
                if not values:continue
                y=median(values)
                h=float(p["h_value"])
                t=float(p["t_value"])
                gap=h-t
                err=y-t
                cells.append(dict(model_ref_mae=abs(err),human_ref_mae=abs(gap),model_human_mae=abs(y-h),
                                  zero=float(y==0),same_direction=float(err*gap>0) if abs(gap)>=3 else None,
                                  amplified=float(err*gap>0 and abs(err)>abs(gap)) if abs(gap)>=3 else None,
                                  amplified_with_zero=float(y==0 and err*gap>0 and abs(err)>abs(gap)) if abs(gap)>=3 else None))
            def summarize(items):
                rows=[r for r in items if r]
                return {key:mean(xs) if (xs:=[r[key] for r in rows if r[key] is not None]) else None
                        for key in rows[0]} if rows else {}
            for (v,kind),questions in groups.items():
                q=[summarize(summarize(cells) for cells in units.values()) for units in questions.values()]
                results.append(dict(version=v,kind=kind,prompt=mode,stage=stage,total=len(q),
                                    scored=sum(bool(r) for r in q),
                                    gap_3pp_questions=sum(r.get("amplified") is not None for r in q),
                                    **{k:round(x,4) for k,x in summarize(q).items()}))
    write("nemotron_full_numeric.csv",results)


if __name__=="__main__":
    pilot()
    nemotron()
