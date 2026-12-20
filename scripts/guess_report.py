"""Count questions with missing percentages, keeping cache reuse separate from question coverage."""
import argparse
import csv
import gzip
import json
from collections import Counter,defaultdict
from pathlib import Path
import guess_policy as gp


def summarize(files,attempts=()):
    recorded={}
    for p in attempts:
        with p.open() as f:
            for line in f:
                if not line.endswith("\n"): break
                a=json.loads(line)
                assert a["policy"]==gp.POLICY and a["cache_key"] not in recorded
                recorded[a["cache_key"]]=a
    questions=defaultdict(Counter)
    models=defaultdict(Counter)
    answered=set()
    seen=set()
    question_keys=set()
    for path in files:
        with gzip.open(path,"rt") as f:
            for r in map(json.loads,f):
                if r.get("answer_kind")=="option" or not r.get("analysis_included",True):continue
                k=r["cache_key"]
                key=r["benchmark_version"],r["model_id"]
                item=(*key,r["track"],r.get("question_group") or r["item_id"])
                if (item,k) in question_keys: continue
                question_keys.add((item,k))
                status,value=gp.decision(r)
                p=gp.plan(r)
                a=recorded.get(k)
                if a:
                    assert p and all(a[field]==v for field,v in p.items())
                    assert a["model_id"]==r["model_id"] and value is None
                    assert gp.classify(r,a["text"],a["finish_reason"])==(a["status"],a["value"])
                    answered.add(k)
                c=Counter(calls=1,original_numbers=int(status=="ok"),zeros=int(value==0),
                          eligible=int(bool(p)),checked=int(bool(a)),
                          guessed_numbers=int(bool(a) and a["status"]=="ok"),
                          guessed_zeros=int(bool(a) and a["value"]==0))
                questions[item].update(c)
                if k not in seen:
                    models[key].update(c)
                    seen.add(k)
    assert answered==set(recorded)
    detail=[]
    for (version,model,track,question),c in sorted(questions.items()):
        detail.append(dict(version=version,model=model,track=track,question=question,**c))
        models[version,model].update(questions=1,questions_eligible=int(c["eligible"]>0),
                                     questions_with_guess=int(c["guessed_numbers"]>0))
    return [dict(version=v,model=m,**c) for (v,m),c in sorted(models.items())],detail


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files",type=Path,nargs="+")
    cli.add_argument("--attempts",type=Path,action="append",default=[])
    cli.add_argument("--out",type=Path,required=True)
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    s,d=summarize(args.files,args.attempts)
    for name,rows in [("models",s),("questions",d)]:
        with (args.out/(name+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    for r in s:print(r)
