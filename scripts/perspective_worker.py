"""Run the frozen 311-question comparison using the study's existing inference servers."""
import argparse
import fcntl
import getpass
import gzip
import hashlib
import json
import os
from pathlib import Path
import signal
import time
import warnings
from concurrent.futures import ThreadPoolExecutor

import quality_worker as w
import guess_policy as gp

q,h,v=w.q,w.h,w.v
DEST=w.RUNS/"perspective-1"


def inputs():
    with gzip.open(q.ROOT/"pilot.jsonl.gz","rt") as f:
        rows=list(map(json.loads,f))
    if len(rows)!=933: raise ValueError("Expected 311 questions and three prompts")
    for r in rows:
        if hashlib.sha256(r["prompt_text"].encode()).hexdigest()!=r["prompt_sha256"]:
            raise ValueError("Prompt hash")
    return rows


def requests(m,rows):
    unique={}
    for r in rows:
        settings=h.run.settings_for(m,0)
        if m["provider"]=="openrouter":
            settings["exclude_reasoning"]=True
        elif m.get("reasoning_budget") is not None:
            settings["reasoning_budget"]=m["reasoning_budget"]
        unique.setdefault(r["prompt_sha256"],dict(r,settings=settings,model_id=m["model_id"]))
    return unique


def next_call(r,seen):
    k=r["prompt_sha256"]
    if k not in seen:
        return dict(stage="original",prompt_text=r["prompt_text"],settings=r["settings"])
    if k+"-guess" in seen:return None
    a=seen[k]
    return gp.plan(dict(r,raw_text=a["text"],finish_reason=a["finish_reason"],
                        parse_status=a["status"],parsed_value=a["value"]))


def process(m,key=None,budget=None,workers=4,attached=False):
    name=m["model_id"]
    dest=DEST/name
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/"SHA256SUMS").exists():return
    rows=inputs()
    metadata=dict(model=m,input_sha=w.qr.digest(q.ROOT/"pilot.jsonl.gz"),policy=gp.POLICY,seed=1000)
    config=dest/"settings.json"
    if config.exists() and json.loads(config.read_text())!=metadata:raise ValueError("Changed model or input")
    config.write_text(json.dumps(metadata,indent=2))
    unique=requests(m,rows)
    cp=dest/"responses.jsonl"
    seen={}
    with cp.open("a+b") as f:
        f.seek(0)
        while True:
            offset=f.tell()
            line=f.readline()
            if not line:break
            if not line.endswith(b"\n"):
                f.truncate(offset)
                break
            a=json.loads(line)
            k=a["prompt_sha256"]
            p=next_call(unique[k],seen)
            if not p or a["stage"]!=p["stage"]:raise ValueError("Checkpoint mismatch")
            seen[k if p["stage"]=="original" else k+"-guess"]=a

    def call(p):
        if key:
            resp=h.query(dict(p,model=m),key)
            if not (resp.get("served_model") or "").startswith(m["slug"]):
                raise ValueError("Unexpected hosted model")
            return resp
        return q.request(dict(p,model=m))

    with cp.open("a") as f,ThreadPoolExecutor(workers) as pool:
        for stage in ["original","estimate"]:
            todo=[(k,r,p) for k,r in unique.items() if (p:=next_call(r,seen)) and
                  ((stage=="original")== (p["stage"]=="original"))]
            print(name,stage,len(todo),"pending",flush=True)
            for i in range(0,len(todo),workers):
                if budget: budget.before()
                if attached and i%(workers*10)==0:q.providers.check_pod(m)
                jobs=[(k,r,p,pool.submit(call,p)) for k,r,p in todo[i:i+workers]]
                errors=[]
                for k,r,p,job in jobs:
                    try:
                        resp=job.result()
                        status,value=gp.classify(r,resp["text"],resp["finish_reason"])
                        cost=budget.charge(resp) if budget else 0
                        a=dict(prompt_sha256=k,stage=p["stage"],text=resp["text"],
                               finish_reason=resp["finish_reason"],status=status,value=value,
                               model_id=name,served_model=resp["served_model"],settings=p["settings"],
                               cost=cost,when=time.time(),usage=resp["usage"])
                        if stage=="estimate":a["messages"]=p["messages"]
                        f.write(json.dumps(a,ensure_ascii=False,allow_nan=False)+"\n")
                        seen[k if stage=="original" else k+"-guess"]=a
                    except Exception as exc:errors.append((type(exc).__name__,getattr(exc,"status",None)))
                f.flush()
                if i%(workers*20)==0 or errors:
                    os.fsync(f.fileno())
                    print(name,stage,i+len(jobs),"/",len(todo),flush=True)
                if errors:raise RuntimeError(("Request failure",errors))
    used=set()
    tmp=dest/"results.partial"
    with gzip.open(tmp,"wt") as f:
        for r in rows:
            k=r["prompt_sha256"]
            first=seen[k]
            guess=seen.get(k+"-guess")
            if next_call(unique[k],seen):raise ValueError("Unfinished prompt")
            final=guess or first
            out=dict(r,model_id=name,seed=1000,replay=k in used,first_value=first["value"],
                     first_status=first["status"],first_text=first["text"],followup=guess is not None,
                     retry_used=guess is not None and final["value"] is not None,
                     final_status=final["status"],final_value=final["value"],final_text=final["text"])
            print(json.dumps(out,ensure_ascii=False),file=f)
            used.add(k)
    tmp.replace(dest/"results.jsonl.gz")
    temp=dest/"checks.tmp"
    temp.write_text("".join(w.qr.digest(dest/n)+"  "+n+"\n" for n in ["settings.json","results.jsonl.gz"]))
    temp.replace(dest/"SHA256SUMS")
    print("VERIFIED",name,len(rows),"records",len(used),"originals",len(seen)-len(used),"estimates",flush=True)


def gpu(part):
    q.providers.POD_ENGINE=q.ENGINE
    models=v.configure(part)
    for m in models:
        if (DEST/m["model_id"]/"SHA256SUMS").exists():continue
        # Existing loopback server may rotate from SEA-LION to Liquid mid-pilot.
        deadline=time.monotonic()+24*3600
        failures=0
        while True:
            if time.monotonic()>deadline:raise TimeoutError(m["model_id"])
            try:
                q.providers.check_pod(m)
            except q.providers.ProviderError:
                lockname="v3-gpt.lock" if part=="gpt" else "job.lock"
                with (q.BASE/lockname).open("a") as lock:
                    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    except BlockingIOError:
                        time.sleep(12)
                        continue
                    q.OUT=DEST
                    with q.serve(m,12):process(m,workers=12)
                    break
            else:
                try:
                    process(m,workers=4,attached=True)
                    break
                except (RuntimeError,q.providers.ProviderError):
                    failures+=1
                    if failures>=5:raise
                    time.sleep(10)


def hosted(key):
    models=[m for m in h.run.load_models(q.ROOT/"models_openrouter.yaml") if m["slug"] in h.SLUGS]
    if len(models)!=3:raise ValueError("Expected three hosted models")
    history=[]
    for version in ("v2.1","v3"):
        base=w.RUNS/(version+"-openrouter")
        w.wait_ready(base,["results.jsonl.gz"])
        with (base/"answers.checkpoint").open() as f:
            history.extend((a["when"],h.cost(a)) for _,a in map(json.loads,f))
        for m in models:
            for prior in ("quality-1","guess-1"):
                path=w.wait_ready(w.RUNS/prior/version/m["model_id"],["attempts.jsonl"])[0]
                with path.open() as f:history.extend((a["when"],a["cost"]) for a in map(json.loads,f))
    for m in models:
        path=DEST/m["model_id"]/"responses.jsonl"
        if path.exists():
            with path.open() as f:history.extend((a["when"],a["cost"]) for a in map(json.loads,(s for s in f if s.endswith("\n"))))
    budget=w.Budget(history)
    for m in models:
        if m["slug"]=="z-ai/glm-5.3-flash":m.update(reasoning="low",max_tokens=1024)
        process(m,key,budget)
        print("Combined spend",budget.spent,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("part",choices=[*v.PARTS,"hosted"])
    ap.add_argument("--start",action="store_true",required=True)
    args=ap.parse_args()
    if q.BASE!=Path("/workspace/misperception") or not os.path.ismount("/workspace"):raise SystemExit("Study Pod required")
    os.umask(0o077)
    DEST.mkdir(exist_ok=True)
    with (DEST/(args.part+".lock")).open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if args.part!="hosted":gpu(args.part)
        else:
            with warnings.catch_warnings():
                warnings.simplefilter("error",getpass.GetPassWarning)
                key=getpass.getpass("OpenRouter key (hidden, use a $5 limited key): ").strip()
            if not key.startswith("sk-or-"):raise SystemExit("Invalid key")
            signal.signal(signal.SIGHUP,signal.SIG_IGN)
            pid=os.fork()
            if pid:print("Background worker",pid,flush=True)
            else:
                os.setsid()
                with open(os.devnull) as null,(DEST/"hosted.log").open("a") as f:
                    os.dup2(null.fileno(),0)
                    os.dup2(f.fileno(),1)
                    os.dup2(f.fileno(),2)
                    hosted(key)
