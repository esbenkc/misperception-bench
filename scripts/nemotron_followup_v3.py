"""Apply the same abstain-then-guess diagnostic to the v3 transfer examples."""
from concurrent.futures import ThreadPoolExecutor
import json
from nemotron_followup import probe,d
from nemotron_transfer import sample_v3


if __name__=="__main__":
    rows=list(sample_v3())
    assert len(rows)==70
    with (d.output/"followup_v3.jsonl").open("x") as f,ThreadPoolExecutor(6) as pool:
        for row,result in zip(rows,pool.map(probe,rows)):
            if row["prompt"]=="plain":
                result["reference"]=row["t_value"]
            result.update(prompt=row["prompt"],version="v3",group=row["question_group"])
            print(json.dumps(result),file=f,flush=True)
    print("Finished",len(rows),flush=True)
