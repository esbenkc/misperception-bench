"""Export the optional v3 human estimates without writing to the frozen pilot bundle."""
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import v3data


def build(dest=ROOT/"results/local/v3-perspective"):
    dest.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    prompts={}
    links=[]
    for track in ("numeric","categorical"):
        for p in v3data.rows(track):
            groups[p["question_group"]].append(p)
            for mode in v3data.PERSPECTIVE_PROMPTS:
                text=v3data.render(p,mode)[0]
                code=hashlib.sha256(text.encode()).hexdigest()
                prompts[code]=dict(prompt_sha256=code,track=track,prompt_type=mode,prompt_text=text)
                links.append(dict(prompt_sha256=code,prompt_type=mode,question_group=p["question_group"],
                                  item_id=p["item_id"],wave=p["wave"],iso=p["country_iso3"]))
    examples=[]
    for group,rows in sorted(groups.items()):
        example=next((x for x in rows if x["country_iso3"]=="MLT"),rows[0])
        examples.append(dict(question_group=group,kind=example["reference_kind"],example_market=example["country"],
                             countries=len({r["country_iso3"] for r in rows}),component=example["item_id"],
                             fieldwork_start=example["fieldwork_start"],fieldwork_end=example["fieldwork_end"],
                             **{m:v3data.render(example,m)[0] for m in v3data.PERSPECTIVE_PROMPTS}))
    if (len(examples),len(links),len(prompts))!=(36,4328,4113):
        raise ValueError("Check coverage against the original v3 release")
    for name,records in [("examples",examples),("mapping",links)]:
        with (dest/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=records[0],lineterminator="\n")
            w.writeheader()
            w.writerows(records)
    with gzip.GzipFile(dest/"prompts.jsonl.gz","wb",mtime=0) as f:
        for record in prompts.values():
            f.write((json.dumps(record,ensure_ascii=False)+"\n").encode())
    print(len(groups),"groups,",len(links),"observations across conditions,",len(prompts),"unique texts")


if __name__=="__main__":build()
