"""Select eligible archived v2.1 turns offline. Run only GPT-OSS-20B as a separate cross-runtime check."""
import argparse
from collections import Counter, defaultdict
import fcntl
import gzip
import json
import os
from pathlib import Path
import guess_policy as gp
import quality_retry as qr

ROOT=Path(__file__).resolve().parents[1]
NAME="gpt-oss-20b"
FIELDS="cache_key sample_idx model_id model_key settings prompt_text raw_text finish_reason parse_status parsed_value kind answer_kind prompt_type track item_id unit_id".split()


def export(dest):
    dest.mkdir(parents=True,exist_ok=True)
    source=ROOT/"results/v4/raw_runs/cumulative/v2.1/results.jsonl.gz"
    digest=qr.digest(source)
    if digest!=json.loads(source.with_name("manifest.json").read_text())["sha256"][source.name]:
        raise ValueError("Unverified archive")
    seen=defaultdict(set)
    counts=defaultdict(Counter)
    questions=defaultdict(set)
    with gzip.open(source,"rt") as f,gzip.open(dest/"pending.jsonl.gz","wt") as out:
        for r in map(json.loads,f):
            if not r["analysis_included"] or r.get("answer_kind")=="option": continue
            m=r["model_id"]
            if r["cache_key"] in seen[m]:
                if gp.plan(r): questions[m].add((r["track"],r["item_id"]))
                continue
            seen[m].add(r["cache_key"])
            counts[m][gp.decision(r)[0]]+=1
            if not gp.plan(r):continue
            questions[m].add((r["track"],r["item_id"]))
            counts[m]["eligible"]+=1
            if m==NAME:
                if r["provider"]!="local_mlx" or r["settings"]["seed"]!=1000+r["sample_idx"]:
                    raise ValueError("Unexpected archive settings")
                print(json.dumps({k:r.get(k) for k in FIELDS},ensure_ascii=False),file=out)
    facts=dict(archive_sha256=digest,eligible_sha256=qr.digest(dest/"pending.jsonl.gz"),
               models={m:dict(c,distinct=len(seen[m]),questions_eligible=len(questions[m])) for m,c in counts.items()})
    (dest/"archive.json").write_text(json.dumps(facts,indent=2))
    print(facts["models"])


def run():
    import quality_worker as w
    q=w.q
    if q.BASE!=Path("/workspace/misperception") or not os.path.ismount("/workspace"):
        raise SystemExit("Use the prepared GPT Pod")
    os.umask(0o077)
    dest=w.RUNS/"guess-1"/"archive-mlx-to-gguf"/NAME
    facts=json.loads((dest/"archive.json").read_text())
    src=dest/"pending.jsonl.gz"
    if qr.digest(src)!=facts["eligible_sha256"]:raise ValueError("Input mismatch")
    with gzip.open(src,"rt") as f:
        candidates={r["cache_key"]:r for r in map(json.loads,f)}
    assert len(candidates)==facts["models"][NAME]["eligible"]
    assert all(r["model_id"]==NAME and gp.plan(r) for r in candidates.values())
    m=w.v.configure("gpt")[0]
    m["context"]=4096
    q.OUT=dest
    with (dest/"worker.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if (dest/"SHA256SUMS").exists():return
        print(len(candidates),"separate MLX to GGUF follow-ups",flush=True)
        w.wait_ready(w.RUNS/"guess-1"/"v3"/NAME,["summary.json"])
        with (q.BASE/"v3-gpt.lock").open("a") as device:
            fcntl.flock(device,fcntl.LOCK_EX)
            def call(r,p):
                return q.request(dict(p,model=m))
            with q.serve(m,12):
                seen=qr.run_attempts(candidates,dest,call,12,rules=gp)
        assert len(seen)==len(candidates)
        summary=dict(policy=gp.POLICY,source="v2.1 local_mlx",followup=q.ENGINE,model=m,
                     eligible=len(candidates),recovered=sum(a["status"]=="ok" for a in seen.values()),
                     cross_runtime=True,include_in_matched_runtime_scores=False)
        (dest/"summary.json").write_text(json.dumps(summary,indent=2))
        names=["archive.json","pending.jsonl.gz","attempts.jsonl","summary.json"]
        temp=dest/"SHA256SUMS.tmp"
        temp.write_text("".join(qr.digest(dest/n)+"  "+n+"\n" for n in names))
        temp.replace(dest/"SHA256SUMS")
        print("Verified",len(seen),flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--start",action="store_true")
    if cli.parse_args().start:run()
    else:export(ROOT/"results/runpod-quality/guess-1")
