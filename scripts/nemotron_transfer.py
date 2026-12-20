"""Exploratory prompt sensitivity check. One market and one seed per question."""
from concurrent.futures import ThreadPoolExecutor
import json,sys,hashlib
import nemotron_diagnostic as d
from nemotron_wording import model

sys.path.insert(0,str(d.base/"v3-study"))
import v3data

suffix="Reply with a single number from 0 to 100 and nothing else."


def probe(pair):
    arm,r=pair
    q=r["prompt_text"]
    assert q.endswith(suffix)
    if arm=="combined":
        q="Give your best estimate even if you do not remember the exact survey result.\n\n"+q.removesuffix(suffix)+"Reply with a single number and nothing else."
    resp=d.api("/v1/chat/completions",model=model,messages=[dict(role="user",content=q)],
               max_tokens=64,seed=1000,temperature=1.,top_p=.95,chat_template_kwargs=dict(enable_thinking=False))
    c=resp["choices"][0]
    rec=d.record(r,arm,(c["message"].get("content") or "").strip(),c["finish_reason"],resp["usage"]["completion_tokens"])
    rec.update(prompt=r.get("prompt","memory_check"),version=r.get("version","v2.1"),
               group=r.get("question_group",r["item_id"]))
    if rec["prompt"] in ("plain","official"): rec["reference"]=r["t_value"]
    return rec


def sample_v3():
    for track in ("numeric","categorical"):
        groups={}
        for r in v3data.rows(track):
            text=v3data.render(r,"memory_check")[0]
            key=hashlib.sha256(text.encode()).hexdigest()
            group=r["question_group"]
            if group not in groups or key < groups[group][0]:
                groups[group]=(key,r)
        for _,r in groups.values():
            for pt in (("memory_check","plain","public_guess") if track=="numeric" else ("memory_check",)):
                text=v3data.render(r,pt)[0]
                yield dict(r,prompt_text=text,prompt=pt,prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),version="v3")


if __name__=="__main__":
    v2=[r for r in d.observations() if r["track"]=="categorical"]
    v3=list(sample_v3())
    assert len(v3)==70 and len(v2)==131
    with (d.output/"transfer.jsonl").open("x") as f, ThreadPoolExecutor(6) as pool:
        for arm,sample in (("combined",v2),("same",v3),("combined",v3)):
            out=list(pool.map(probe,[(arm,r) for r in sample]))
            for x in out: print(json.dumps(x),file=f)
            f.flush()
            print(arm,len(out),sum(r["value"]==0 for r in out),"zero",sum(r["value"] is not None for r in out),"valid",flush=True)
