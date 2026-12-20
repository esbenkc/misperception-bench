"""Run bounded sensitivity retries on verified results, using the original study Pods."""
import argparse
from collections import deque
import fcntl
import getpass
import json
import os
from pathlib import Path
import signal
import sys
import time
import warnings
import quality_retry as qr
import hosted as h
import v3_pod as v
import run_gguf as q

BASE = q.BASE
RUNS = BASE / "runs"
DEST = RUNS / "quality-1"
rules = qr


def wait_ready(folder, names, filename="SHA256SUMS"):
    deadline = time.monotonic()+24*3600
    path=folder/filename
    print("Waiting for",path,flush=True)
    while not path.is_file():
        if time.monotonic()>deadline: raise TimeoutError(path)
        time.sleep(20)
    marked={name:d for d,name in (l.split() for l in path.read_text().splitlines())}
    paths=[]
    for name in names:
        if marked.get(name)!=qr.digest(folder/name): raise ValueError(name)
        paths.append(folder/name)
    return paths


def prepare(version,model,paths):
    dest=DEST/version/model
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/"SHA256SUMS").is_file():
        print("Complete",version,model,flush=True)
        return dest, None
    setup=dict(model_id=model,version=version,policy=rules.POLICY,inputs={p.name:qr.digest(p) for p in paths})
    settings=dest/"settings.json"
    if settings.exists() and json.loads(settings.read_text())!=setup: raise ValueError("Changed inputs")
    settings.write_text(json.dumps(setup,indent=2))
    unique={}
    size=0
    for r in qr.read_rows(paths,model):
        if r["benchmark_version"]!=version or r["settings"]["seed"] != 1000+r["sample_idx"]:
            raise ValueError("Wrong baseline rows")
        k=r["cache_key"]
        size+=1
        if k in unique:
            if (r["prompt_text"],r["raw_text"]) != (unique[k]["prompt_text"],unique[k]["raw_text"]):
                raise ValueError("Inconsistent replay")
        else: unique[k]=r
    if (size,len(unique))!={"v2.1":(53780,35795),"v3":(43280,33160)}[version]:
        raise ValueError((size,len(unique)))
    qr.stats(unique.values(),dest/"quality.csv")
    candidates={k:r for k,r in unique.items() if rules.plan(r)}
    print(version,model,len(candidates),"eligible distinct calls",flush=True)
    return dest,candidates


def process(ver,m,paths,attach=False):
    name=m["model_id"]
    dest,c=prepare(ver,name,paths)
    if c is None: return
    if any(r["settings"]["revision"]!=m["revision"] or r["settings"]["engine"]!=q.ENGINE for r in c.values()):
        raise ValueError("Mismatched revision or engine")
    def call(r,p):
        return q.request(dict(p,model=m))
    recorded=qr.restore(dest/"attempts.jsonl",c,rules)
    pending=any(rules.plan(r,recorded.get(k)) for k,r in c.items())
    if pending and attach:
        q.providers.check_pod(m)
        seen=qr.run_attempts(c,dest,call,1,limit=8,rules=rules)
        if any(rules.plan(r,seen.get(k)) for k,r in c.items()): return
    elif pending:
        q.OUT = dest
        slots=min(16,m["slots"])
        with q.serve(m,slots):
            seen=qr.run_attempts(c,dest,call,slots,rules=rules)
    else: seen=recorded
    qr.publish(qr.read_rows(paths,name),seen,dest,rules)


def gpu(part,attach):
    models=v.configure(part)
    if attach:
        if part!="nemotron": raise ValueError("Only attach to the matching Nemotron server")
        paths=wait_ready(RUNS/"v2.1-gguf",["results.jsonl.gz"],"REPORTS.sha256")
        process("v2.1",models[0],paths,True)
        return
    previous=None
    if part!="gpt":
        previous=wait_ready(RUNS/"v2.1-gguf",["results.jsonl.gz"],"REPORTS.sha256")
        for m in models: prepare("v2.1",m["model_id"],previous)
    # Each partition owns an independently verified output and a dedicated server port.
    inputs=[]
    for m in models:
        files=[m["model_id"]+"-"+track+".jsonl.gz" for track in v.TRACKS]
        inputs.append(wait_ready(RUNS/"v3-gguf"/part,files))
    if rules is not qr:
        for m in models:
            for ver in (["v2.1","v3"] if previous else ["v3"]):
                wait_ready(RUNS/qr.POLICY/ver/m["model_id"],["summary.json"])
            m["context"]=4096
    with (BASE/("v3-gpt.lock" if part=="gpt" else "job.lock")).open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for m,paths in zip(models,inputs):
            if previous: process("v2.1",m,previous)
            process("v3",m,paths)


class Budget:
    def __init__(self,history):
        self.spent=sum(v for _,v in history)
        self.window=deque(sorted((t,v) for t,v in history if t>time.time()-3600))
        self.rolling=sum(v for _,v in self.window)

    def before(self):
        if self.spent >= h.LIMIT-.03: raise RuntimeError("Combined study spending limit")
        while self.window:
            while self.window and self.window[0][0]<=time.time()-3600:
                self.rolling-=self.window.popleft()[1]
            if self.rolling<h.HOURLY-.03: break
            time.sleep(max(1,self.window[0][0]+3601-time.time()))

    def charge(self,response):
        value=h.cost(response)
        self.spent+=value
        self.rolling+=value
        self.window.append((time.time(),value))
        return value


def hosted(key):
    sources={}
    history=[]
    for version,n in [("v2.1",107385),("v3",99480)]:
        folder=RUNS/(version+"-openrouter")
        sources[version]=wait_ready(folder,["results.jsonl.gz"])
        with (folder/"answers.checkpoint").open() as f:
            entries=[(a["when"],h.cost(a)) for _,a in map(json.loads,f)]
        if len(entries)!=n: raise ValueError("Missing original billing data")
        history.extend(entries)
    models=[m for m in h.run.load_models(q.ROOT/"models_openrouter.yaml") if m["slug"] in h.SLUGS]
    if len(models)!=3: raise ValueError("Expected three hosted models")
    ready=[]
    for version,paths in sources.items():
        for m in models:
            name=m["model_id"]
            if rules is not qr:
                # Serialize hosted jobs and account for the entire prior retry spend.
                prior=wait_ready(RUNS/qr.POLICY/version/name,["attempts.jsonl"])[0]
                with prior.open() as f:
                    history.extend((a["when"],a["cost"]) for a in map(json.loads,f))
            dest,c=prepare(version,name,paths)
            cp=dest/"attempts.jsonl"
            if c is not None: qr.restore(cp,c,rules)
            with cp.open() as f:
                history.extend((a["when"],a["cost"]) for a in map(json.loads,f))
            if c is not None: ready.append((paths,m,c,dest))
    budget=Budget(history)
    for paths,m,c,dest in ready:
        def call(r,p):
            if r["model_key"]!=m["slug"]: raise ValueError("Model mismatch")
            a=h.query(dict(p,model=m),key)
            if not (a.get("served_model") or "").startswith(m["slug"]): raise ValueError("Unexpected provider response")
            return a
        seen=qr.run_attempts(c,dest,call,6,budget,rules=rules)
        qr.publish(qr.read_rows(paths,m["model_id"]),seen,dest,rules)
        print("Combined hosted cost",budget.spent,flush=True)


def main():
    global DEST,rules
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part",choices=[*v.PARTS,"hosted"])
    parser.add_argument("--attach",action="store_true")
    parser.add_argument("--guess",action="store_true",help="One separate estimate after a missing percentage")
    parser.add_argument("--start",action="store_true",required=True)
    args=parser.parse_args()
    if args.guess:
        import guess_policy
        rules=guess_policy
        DEST=RUNS/rules.POLICY
        if args.attach: parser.error("Use the verified original baseline for guesses")
    if BASE!=Path("/workspace/misperception") or not os.path.ismount("/workspace"):
        raise SystemExit("Run only on a prepared study Pod")
    os.umask(0o077)
    DEST.mkdir(exist_ok=True)
    with (DEST/(args.part+".lock")).open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if args.part!="hosted":
            gpu(args.part,args.attach)
            return
        with warnings.catch_warnings():
            warnings.simplefilter("error",getpass.GetPassWarning)
            key=getpass.getpass("OpenRouter key (hidden, use a $5 limited key): ").strip()
        if not key.startswith("sk-or-"): raise SystemExit("Invalid key")
        signal.signal(signal.SIGHUP,signal.SIG_IGN)
        pid=os.fork()
        if pid:
            print("Background worker",pid,flush=True)
            return
        os.setsid()
        with open(os.devnull) as null,(DEST/"hosted.log").open("a") as f:
            os.dup2(null.fileno(),0)
            os.dup2(f.fileno(),1)
            os.dup2(f.fileno(),2)
            hosted(key)


if __name__=="__main__": main()
