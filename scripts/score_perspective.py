"""Compare predictions on the same question, wave and market after validating the prompt set."""
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]/"results/v4/raw_runs/perspective"
MODES=("public_guess","imagine_dated","imagine_undated")


def write(path,rows,fields=None):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields or rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def score(path,bench):
    groups=defaultdict(list)
    answers={}
    with gzip.open(path,"rt") as f:
        for r in map(json.loads,f):
            key=(r["version"],r["track"],r["question"])
            p=bench[key]
            mode=r["prompt_type"]
            assert mode in MODES and r["prompt_text"]==p[mode]
            assert hashlib.sha256(p[mode].encode()).hexdigest()==r["prompt_sha256"]
            assert all(p[field]==r[field] for field in ("unit","wave","item")) and r["seed"]==1000
            assert (*key,mode) not in answers
            assert not r["followup"] or r["first_value"] is None
            assert r["retry_used"] == (r["followup"] and r["final_value"] is not None)
            answers[(*key,mode)]=r
    assert len(answers)==len(bench)*len(MODES)
    assert len({r["model_id"] for r in answers.values()})==1
    details=[]
    for key,p in bench.items():
        v,track,question=key
        targets={m:answers[(*key,m)] for m in MODES}
        human=float(p["human_value"])
        for stage in ("first","final"):
            values={m:r[stage+"_value"] for m,r in targets.items()}
            paired=all(val is not None for val in values.values())
            d=dict(model=targets["public_guess"]["model_id"],version=v,track=track,role=p["role"],
                   question=question,unit=p["unit"],wave=p["wave"],stage=stage,human_stat=p["human_stat"],
                   human_pct=human,paired=paired,**values)
            d["absolute_date_shift_pp"]=abs(values["imagine_dated"]-values["imagine_undated"]) if paired else None
            details.append(d)
            groups[v,track,p["role"],stage].append(d)
    summary=[]
    for (v,track,role,stage),rows in sorted(groups.items()):
        matched=[r for r in rows if r["paired"]]
        def avg(f):
            return round(mean(f(r) for r in matched),3) if matched else None
        summary.append(dict(model=rows[0]["model"],version=v,track=track,role=role,stage=stage,
                            questions=len(rows),matched=len(matched),
                            **{m+"_mae_pp":avg(lambda r:abs(r[m]-r["human_pct"])) for m in MODES},
                            mean_absolute_date_shift_pp=avg(lambda r:r["absolute_date_shift_pp"])))
    return details,summary,answers


def verify(folder):
    files = {name:digest for digest,name in
             (line.split() for line in (folder/"SHA256SUMS").read_text().splitlines())}
    if set(files) != {"settings.json","results.jsonl.gz"}:
        raise ValueError(f"Unexpected manifest in {folder}")
    for name,digest in files.items():
        if hashlib.sha256((folder/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {folder/name}")
    settings = json.loads((folder/"settings.json").read_text())
    if settings["input_sha"] != hashlib.sha256((ROOT/"pilot.jsonl.gz").read_bytes()).hexdigest():
        raise ValueError(f"Pilot input mismatch for {folder}")


def main():
    with (ROOT/"pilot.csv").open() as f:
        bench={(r["version"],r["track"],r["question"]):r for r in csv.DictReader(f)}
    assert len(bench)==311
    detail,summary,coverage,missing=[],[],[],[]
    fields=("model_id","version","track","question","unit","wave","prompt_type",
            "first_status","followup","final_status")
    for path in sorted((ROOT/"verified").glob("*/results.jsonl.gz")):
        verify(path.parent)
        d,s,answers=score(path,bench)
        assert d[0]["model"]==path.parent.name
        detail.extend(d)
        summary.extend(s)
        missing.extend({k:r[k] for k in fields} for r in answers.values() if r["final_value"] is None)
        for version in ("v2.1","v3"):
            subset=[r for r in d if r["version"]==version]
            n=len(subset)//2
            row=dict(model=path.parent.name,version=version,questions=n,attempted=n*len(MODES))
            for stage in ("first","final"):
                rows=[r for r in subset if r["stage"]==stage]
                row[stage+"_complete_questions"]=sum(r["paired"] for r in rows)
                for mode in MODES:
                    row[stage+"_"+mode]=sum(r[mode] is not None for r in rows)
            coverage.append(row)
    if not summary:raise SystemExit("No verified pilot responses yet")
    write(ROOT/"by_question.csv",detail)
    write(ROOT/"summary.csv",summary)
    write(ROOT/"coverage.csv",coverage)
    write(ROOT/"missing_answers.csv",missing,fields)
    print(len(summary),"summary rows from",len(detail)//622,"models")


if __name__=="__main__":main()
