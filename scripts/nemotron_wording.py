"""Isolate the response format constraint for the categorical recall sample."""
import json
from concurrent.futures import ThreadPoolExecutor
import nemotron_diagnostic as d

d.url="http://127.0.0.1:18080"
model=d.api("/props")["model_alias"]
assert model.startswith("nemotron-3.5-bolt-e4b-7a243bc11b80")
suffixes={
    "same":"Reply with a single number from 0 to 100 and nothing else.",
    "remove_range":"Reply with a single number and nothing else.",
    "words":"Reply with a single number from zero to one hundred and nothing else.",
    "abstention":"Reply with a single number from 0 to 100 and nothing else. If you do not know, reply UNKNOWN.",
}
def probe(pair):
    arm,r=pair
    q=r["prompt_text"]
    assert q.endswith(suffixes["same"])
    prompt=q.removesuffix(suffixes["same"])+suffixes[arm]
    resp=d.api("/v1/chat/completions",model=model,messages=[dict(role="user",content=prompt)],
               max_tokens=64,seed=1000,temperature=1.,top_p=.95,chat_template_kwargs=dict(enable_thinking=False))
    c=resp["choices"][0]
    t=(c["message"].get("content") or "").strip()
    rec=d.record(r,arm,t,c["finish_reason"],resp["usage"]["completion_tokens"])
    return dict(rec,model="live",unknown=t.upper().strip(".")=="UNKNOWN")

if __name__=="__main__":
    rows=[r for r in d.observations() if r["track"]=="categorical"]
    assert len(rows)==131
    with (d.output/"wording.jsonl").open("x") as f, ThreadPoolExecutor(6) as pool:
        for arm in suffixes:
            out=list(pool.map(probe,[(arm,r) for r in rows]))
            for x in out: print(json.dumps(x),file=f)
            f.flush()
            print(arm,len(out),sum(r["value"]==0 for r in out),"zero",sum(r["unknown"] for r in out),"unknown",
                  sum(r["value"] is not None for r in out),"valid",flush=True)
