"""Summarize paired, one-item-one-vote diagnostic measurements."""
import csv
import json
from collections import defaultdict
from statistics import mean
from pathlib import Path

D=Path(__file__).resolve().parents[1]/"results/runpod-quality/nemotron"


def summarize():
    groups=defaultdict(dict)
    for name in ["diagnosis","wording","transfer","followup","followup_v3"]:
        with (D/(name+".jsonl")).open() as f:
            for r in map(json.loads,f):
                arm="two_turn" if name.startswith("followup") else r["arm"]
                prompt=r.get("prompt","memory_check")
                if arm=="public": prompt="public_guess"
                if r["track"]=="control": prompt="provided_count"
                k=(r.get("version","v2.1"),r["track"],prompt,r.get("model","live"),arm)
                item=r.get("group",r["item"])
                assert item not in groups[k]
                groups[k][item]=r
    summary=[]
    detail=[]
    turns=[]
    for (version,track,prompt,model,arm),items in groups.items():
        baseline=groups.get(("v2.1",track,"memory_check","original","archive"),{}) if version=="v2.1" else groups[(version,track,prompt,"live","same")]
        valid=[r for r in items.values() if r["value"] is not None]
        pairs=[]
        for item,r in items.items():
            b=baseline.get(item)
            if b:
                assert (b["unit"],b["reference"])==(r["unit"],r["reference"])
                if r["value"] is not None and b["value"] is not None:
                    pairs.append((abs(b["reference"]-b["value"]),abs(r["reference"]-r["value"])))
            detail.append(dict(version=version,track=track,prompt=prompt,model=model,arm=arm,
                               question=item,unit=r["unit"],reference=r["reference"],
                               original=b["value"] if b else None,answer=r["value"],unknown_first=r.get("unknown"),
                               finish=r["finish"],tokens=r["tokens"]))
            if arm=="two_turn":
                assert b and b["hash"]==r["hash"]
                assert r["unknown"] or r["initial_value"]==r["value"]
                turns.append(dict(version=version,track=track,prompt=prompt,question=item,unit=r["unit"],
                                  reference=r["reference"],original=b["value"],
                                  first_reply=r["prior"] if r["unknown"] else r["initial_value"],
                                  followup_asked=r["unknown"],guess=r["value"] if r["unknown"] else None,
                                  final_value=r["value"],absolute_error_pp=round(abs(r["reference"]-r["value"]),4)
                                  if r["value"] is not None else None))
        measure=lambda values: round(mean(values),2) if values else ""
        summary.append(dict(version=version,track=track,prompt=prompt,model=model,arm=arm,questions=len(items),
            valid=len(valid),zeros=sum(r["value"]==0 for r in valid),truncated=sum(r["finish"]=="length" for r in items.values()),
            initial_unknown=sum(r.get("unknown",False) for r in items.values()),
            recovered=sum(r.get("unknown",False) for r in valid) if arm=="two_turn" else "",
            guessed_zero=sum(r.get("unknown",False) and r["value"]==0 for r in valid) if arm=="two_turn" else "",
            always_zero_mae=measure([abs(r["reference"]) for r in valid]),
            always_50_mae=measure([abs(50-r["reference"]) for r in valid]),
            mae_pp=measure([abs(r["value"]-r["reference"]) for r in valid]),
            matched=len(pairs),matched_original_mae=measure([x for x,y in pairs]),matched_arm_mae=measure([y for x,y in pairs])))
    for filename,rows in [("summary",summary),("paired",detail),("turns",turns)]:
        with (D/(filename+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


if __name__=="__main__": summarize()
