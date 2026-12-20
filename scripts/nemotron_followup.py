"""Paired two-turn experiment on the diagnostic subset. Output is never merged with the pilot."""
import json
from concurrent.futures import ThreadPoolExecutor
import nemotron_diagnostic as d
from nemotron_wording import model
from guess_followup import followup

# Historical prompted-abstention diagnostic only. Never used in the pilot fallback.
INVITATION = " If you do not know, reply UNKNOWN."


def ask(messages):
    data=d.api("/v1/chat/completions",model=model,messages=messages,
               max_tokens=64,seed=1000,temperature=1.,top_p=.95,chat_template_kwargs=dict(enable_thinking=False))
    choice=data["choices"][0]
    return choice["message"].get("content") or "", choice["finish_reason"],data["usage"]["completion_tokens"]


def probe(r):
    prompt=r["prompt_text"]+INVITATION
    text,finish,tokens=ask([{"role":"user","content":prompt}])
    first=d.record(r,"first",text,finish,tokens)
    messages=followup(r,prompt,text,finish)
    final=first
    if messages:
        answer,stop,n=ask(messages)
        final=d.record(r,"guess",answer,stop,n)
    return dict(final,unknown=bool(messages),prior=text if messages else None,
                initial_value=first["value"],first_finish=finish,first_tokens=tokens)


if __name__=="__main__":
    rows=d.observations()
    with (d.output/"followup.jsonl").open("x") as f,ThreadPoolExecutor(10) as pool:
        for track in ["categorical","numeric"]:
            out=list(pool.map(probe,[r for r in rows if r["track"]==track]))
            for rec in out: print(json.dumps(rec),file=f)
            f.flush()
            print(track,len(out),"abstentions",sum(r["unknown"] for r in out),
                  "recovered",sum(r["unknown"] and r["value"] is not None for r in out),
                  "guessed zero",sum(r["unknown"] and r["value"]==0 for r in out),flush=True)
