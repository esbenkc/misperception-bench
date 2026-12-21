"""Read flushed checkpoints without taking a model lock or making inference requests."""
import argparse
from collections import defaultdict, Counter
import csv
import json
from pathlib import Path
import sys
import time

BASE=Path(__file__).resolve().parents[2]
OUT=BASE/"runs/quality-1"


def scan(path,offset):
    if not path.exists(): return
    with path.open("rb") as f:
        f.seek(offset)
        while True:
            raw=f.readline()
            if not raw.endswith(b"\n"): break
            key,response=json.loads(raw)
            yield f.tell(),key,response


def watch(part,version):
    gpu=part!="hosted"
    folder="combined-study" if not gpu else "v3-study" if version=="v3" else "study"
    sys.path.insert(0,str(BASE/folder/"scripts"))
    if gpu:
        import run_gguf as q
        if version=="v3":
            import v3_pod
            models=v3_pod.configure(part)
        else:
            models=[q.model_for("qwen4-35b-a3b",json.loads((BASE/"models/manifest.json").read_text()))]
        sources = {q.OUT/(m["model_id"]+"-"+t+".checkpoint"):q.cells_for(m,t)[1] for m in models for t in q.TRACKS}
        finish=q.OUT/"SHA256SUMS"
    else:
        import hosted_continuous as h
        if version=="v3": h.select_v3()
        sources={h.OUT/"answers.checkpoint":{k:c for _,_,_,calls,_ in h.grid() for k,c in calls.items()}}
        finish=h.OUT/"SHA256SUMS"
    import quality_retry as quality
    target=OUT/("live-"+version+"-"+part+".csv")
    offsets=Counter()
    totals=defaultdict(Counter)
    messages={}
    limit=time.monotonic()+6*3600
    while time.monotonic()<limit:
        complete=finish.exists()
        changed=False
        for path,grid in sources.items():
            for offset,k,r in scan(path,offsets[path]):
                c=grid[k]
                pair=c["pair"]
                kind="option" if pair["track"]=="categorical" and c["prompt_type"] in ("plain","official") else "number"
                stub={"answer_kind":kind,"kind":pair.get("kind"),"choices":c["extras"].get("choices",[])}
                state,value=quality.classify(stub,r["text"],r.get("finish_reason"))
                counts=totals[c["model"]["model_id"],pair["track"],c["prompt_type"]]
                counts["calls"]+=1
                counts["valid"]+=state=="ok"
                counts["zero"]+=value==0
                counts["truncated"]+=r.get("finish_reason")=="length"
                counts["declined"]+=state=="declined"
                offsets[path]=offset
                changed=True
        if changed:
            tmp=target.with_suffix(".tmp")
            with tmp.open("w",newline="") as f:
                w=csv.writer(f)
                fields=["calls","valid","zero","truncated","declined"]
                w.writerow(["model","track","prompt",*fields,"flags"])
                for key,g in sorted(totals.items()):
                    flags=quality.alerts(g)
                    w.writerow([*key,*(g[k] for k in fields)," | ".join(flags)])
                    if flags!=messages.get(key,[]):
                        print(time.strftime("%FT%TZ",time.gmtime()),version,*key,flags,dict(g),flush=True)
                    messages[key]=flags
            tmp.replace(target)
        if complete:
            if sum(g["calls"] for g in totals.values()) != sum(len(grid) for grid in sources.values()):
                raise RuntimeError("Missing checkpoint responses")
            print("Monitoring complete",version,part,flush=True)
            return
        time.sleep(45)
    raise TimeoutError("Monitoring window expired. The study itself is independent.")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("part",choices=["primary","gpt","qwen4","nemotron","hosted"])
    ap.add_argument("version",choices=["v2.1","v3"])
    args=ap.parse_args()
    watch(args.part,args.version)
