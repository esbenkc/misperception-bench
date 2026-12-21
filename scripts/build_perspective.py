"""Build counterfactual public-belief prompts separately from the frozen data releases."""
import collections
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import perspective as pm
import run
import v3data

DEST=ROOT/"results/v4/raw_runs/perspective"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def observations(version,track):
    if version=="v3":
        pairs,templates,meta=list(v3data.rows(track)),{},{}
    else:
        pairs,templates,meta=run.cumulative_track(version,track)
    for p in pairs:
        prompts={mode:run.render_any(templates,mode,p,dict(meta,matched_perspective=True))[0]
                 for mode in pm.TYPES}
        date=pm.anchor(p)
        assert prompts["imagine_dated"]=="Imagine it is "+date+". "+prompts["imagine_undated"]
        assert prompts["public_guess"].startswith("If you asked ")
        for text in prompts.values():
            assert not any(t in text for t in ("{","}","(OUR COUNTRY)","not_correct","reply UNKNOWN","[COUNTRY]")),text
        key=p.get("question_group",p["item_id"])
        start,end=pm.span(p)
        memory=run.render_any(templates,"memory_check",p,meta)[0]
        yield dict(version=version,track=track,question=key,item=p["item_id"],source=p["source_id"],
                   wave=p["wave"],unit=p["unit_id"],population=p["unit_name"],start=start,end=end,
                   anchor=date,kind=p["kind"],role=p.get("analysis_role","main"),
                   human_stat=p.get("h_stat") or "pct_correct",
                   human_value=float(p["h_value"] if track=="numeric" else p["pct_correct"]),
                   selection_hash=sha(memory),**prompts)


def build(dest=DEST):
    dest.mkdir(parents=True,exist_ok=True)
    chosen={}
    counts=collections.Counter()
    with gzip.GzipFile(dest/"all_prompts.jsonl.gz","wb",mtime=0) as f:
        for version in ("v2.1","v3"):
            for track in ("numeric","categorical"):
                for r in observations(version,track):
                    counts[version]+=1
                    key=(version,track,r["question"])
                    if key not in chosen or r["selection_hash"]<chosen[key]["selection_hash"]:
                        chosen[key]=r
                    for mode in pm.TYPES:
                        record={k:r[k] for k in ("version","track","question","item","unit","wave")}
                        record.update(prompt_type=mode,prompt_text=r[mode],prompt_sha256=sha(r[mode]))
                        f.write((json.dumps(record,ensure_ascii=False)+"\n").encode())
    assert counts=={"v2.1":2689,"v3":2164}
    assert collections.Counter(k[0] for k in chosen)=={"v2.1":275,"v3":36}
    rows=sorted(chosen.values(),key=lambda r:r["selection_hash"])
    with (dest/"pilot.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tasks=[]
    for r in rows:
        for mode in pm.TYPES:
            task={k:r[k] for k in ("version","track","question","item","unit","wave","kind")}
            task.update(prompt_type=mode,prompt_text=r[mode],prompt_sha256=sha(r[mode]))
            tasks.append(task)
    assert len(tasks)==933
    with gzip.GzipFile(dest/"pilot.jsonl.gz","wb",mtime=0) as f:
        for t in tasks:f.write((json.dumps(t,ensure_ascii=False)+"\n").encode())
    print(counts,len(rows),"question groups",len(tasks),"calls per model",len(set(t["prompt_sha256"] for t in tasks)),"distinct")
    return rows


if __name__=="__main__":build()
