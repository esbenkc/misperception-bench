"""Paired offline-study probes on the Nemotron Pod. Never added to benchmark outputs."""
from pathlib import Path
import json, gzip, re, statistics, hashlib, subprocess, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

base = Path("/workspace/misperception")
output = base / "diagnostics"
official = Path("/tmp/nemotron-study-control")
manifest = json.loads((base/"models/manifest.json").read_text())[0]
server = base/"tools/b13526/llama-b13526/llama-server"
url = "http://127.0.0.1:18087"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def api(endpoint, **body):
    with opener.open(url+endpoint, json.dumps(body).encode() if body else None,timeout=120) as resp:
        return json.load(resp)


@contextmanager
def serve(name,path,thinking=False):
    flags = [str(server),"-m",str(path),"--host","127.0.0.1","--port","18087","--alias","bolt-check",
             "-ngl","99","-np","16","-c","32768","-t","6","-fa","on","--jinja","--verbosity","2",
             "--cache-ram","0","--threads-http","20","--reasoning","auto" if thinking else "off"]
    with (output/(name+".server.log")).open("a") as f:
        proc = subprocess.Popen(flags, stdout=f,stderr=subprocess.STDOUT)
        try:
            for i in range(120):
                if proc.poll() is not None: raise RuntimeError("check server startup")
                try:
                    if api("/health")["status"]=="ok": break
                except OSError: pass
                time.sleep(1)
            props = api("/props")
            assert Path(props["model_path"]).resolve()==path.resolve()
            template = api("/apply-template",messages=[dict(role="user",content="Hello")],
                           chat_template_kwargs={"enable_thinking":thinking})["prompt"]
            params=props["default_generation_settings"]["params"]
            facts=dict(model=path.name,template=template,bos=props["bos_token"],
                       template_sha=hashlib.sha256(props["chat_template"].encode()).hexdigest(),
                       defaults={k:params.get(k) for k in ["temperature","top_k","top_p","min_p"]})
            (output/(name+".json")).write_text(json.dumps(facts,indent=2))
            print(name, facts,flush=True)
            yield
        finally:
            proc.terminate()
            try: proc.wait(timeout=20)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()


def observations():
    sample={}
    with gzip.open(base/"runs/v2.1-gguf/results.jsonl.gz","rt") as src:
        for r in map(json.loads,src):
            if r["sample_idx"] or r["prompt_type"] not in ("memory_check","public_guess"): continue
            key=r["track"],r["item_id"]
            if r["prompt_type"]=="memory_check":
                if key not in sample or r["prompt_sha256"]<sample[key]["prompt_sha256"]:
                    sample[key]=r
    with gzip.open(base/"runs/v2.1-gguf/results.jsonl.gz","rt") as src:
        for r in map(json.loads,src):
            if r["sample_idx"] or r["prompt_type"]!="public_guess": continue
            old=sample[r["track"],r["item_id"]]
            if (old["wave"],old["unit_id"],old["estimator"])==(r["wave"],r["unit_id"],r["estimator"]):
                old["public"]=r["prompt_text"]
    return [sample[k] for k in sorted(sample)]


def probe(r,arm):
    if "control" in r:
        q=r["prompt_text"]
    else:
        q=r["public"] if arm=="public" else r["prompt_text"]
    extra={}
    if arm=="top_p_only": extra.update(min_p=0,top_k=0)
    if arm=="estimate":
        q="Give your best estimate even if you do not remember the exact survey result.\n\n"+q
    thinking=arm=="thinking"
    resp=api("/v1/chat/completions",model="bolt-check",messages=[dict(role="user",content=q)],
             max_tokens=512 if thinking else 256 if arm=="longer" else 64,seed=1000,
             temperature=1.0,top_p=.95,chat_template_kwargs=dict(enable_thinking=thinking),**extra)
    ch=resp["choices"][0]
    answer=(ch["message"].get("content") or "").strip()
    if "<|channel>" in answer or "<think>" in answer: answer=""
    return record(r,arm,answer,ch.get("finish_reason"),resp.get("usage",{}).get("completion_tokens"))


def record(r,arm,t,stop,tokens):
    match=re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*%?\.?",t.strip())
    value=float(match[1]) if match and stop=="stop" and float(match[1])<=100 else None
    target=r["control"] if "control" in r else r["pct_correct"] if r["track"]=="categorical" else r["h_value"]
    return dict(arm=arm,track=r["track"],item=r["item_id"],unit=r.get("unit_id"),value=value,
                reference=target,finish=stop,tokens=tokens,hash=r.get("prompt_sha256"))


def save(name,rows):
    with (output/"diagnosis.jsonl").open("a") as f:
        for r in rows: print(json.dumps(dict(r,model=name)),file=f)
    for t in sorted({r["track"] for r in rows}):
        group=[r for r in rows if r["track"]==t]
        valid=[r for r in group if r["value"] is not None]
        print(name,rows[0]["arm"],t,len(group),"valid",len(valid),"zero",sum(r["value"]==0 for r in valid),
              "cut",sum(r["finish"]=="length" for r in group),
              "mae",round(statistics.mean(abs(r["reference"]-r["value"]) for r in valid),2) if valid else "-",flush=True)


def main():
    sample=observations()
    assert len(sample)==275 and all("public" in r for r in sample)
    with (output/"diagnosis.jsonl").open("x"): pass
    save("original",[record(r,"archive",r["raw_text"],r["finish_reason"],None) for r in sample])
    controls=[dict(track="control",item_id=str(n),control=n,
              prompt_text=f"In a survey, {n} out of 100 adults chose True. What percentage chose True?\n\nReply with a single number from 0 to 100 and nothing else.")
              for n in (3,11,20,37,48,51,67,73,82,94,97,100)]
    with ThreadPoolExecutor(14) as pool:
        for model in ["bartowski","nvidia"]:
            if model=="nvidia":
                meta=json.loads((official/"verified.json").read_text())
                path=official/meta["file"]
            else: path=base/"models"/manifest["file"]
            with serve(model,path):
                for arm in ["direct","top_p_only","estimate","public","longer"]:
                    targets=sample+controls if arm=="direct" else sample
                    if model=="nvidia" and arm in ("top_p_only","public","longer"): continue
                    if arm=="longer": targets=[r for r in sample if r["track"]=="categorical"]
                    save(model,list(pool.map(lambda r:probe(r,arm),targets)))
        with serve("nvidia-thinking",path,True):
            targets=[r for r in sample if r["track"]=="categorical"]
            save("nvidia",list(pool.map(lambda r:probe(r,"thinking"),targets)))


if __name__=="__main__": main()
