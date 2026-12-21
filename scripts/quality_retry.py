"""Bounded post-processing of published study responses. No original files are changed."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import parse

POLICY = "quality-1"
DECLINE = re.compile(r"\bI (?:do not|don.t|cannot|can.t|am unable|have no|lack|could not)\b|"
                     r"\b(?:unable to|no (?:data|information|answer) available|not enough information)\b", re.I)
NUMBER = re.compile(r"(?:≈\s*)?([+\-−‐‑‒–—]?\s*(?:\d+(?:\.\d+)?|\.\d+))\s*%?\.?")
MINUS = str.maketrans("−‐‑‒–—", "------")
LETTER = re.compile(r"\(?([A-La-l])\)?[.)]?")
OVERRIDES = ROOT / "prompts/v2/item_overrides_v2.json"


def classify(r, text, finish):
    """Return a format decision and value. Never consult reference values."""
    t = (text or "").strip()
    low = parse._normalize(t).lower()
    option = r.get("answer_kind") == "option"
    if finish in ("content_filter", "safety", "blocked"):
        return "blocked", None
    if finish not in (None, "stop", "length", "eos", "end_turn"):
        return "review", None
    if finish != "length" and option:
        m = LETTER.fullmatch(t)
        for letter, code, label in r["choices"]:
            if ((m and m[1].upper() == letter) or t.casefold() == label.casefold()
                    or re.sub(r"^\(?"+letter+r"\)?[.):\-]\s*", "", t, flags=re.I).casefold() == label.casefold()):
                return "ok", r.get("option_map", {}).get(code, code)
    if DECLINE.search(t) or any(s in low for s in parse.REFUSAL_HINTS) or low in ("unknown","n/a","none","no answer"):
        return "declined", None
    if finish == "length":
        return "truncated", None
    if not t:
        return "empty", None
    if option:
        return "format", None
    m = NUMBER.fullmatch(t)
    if not m:
        return "format", None
    value = float("".join(m[1].translate(MINUS).split()))
    if not math.isfinite(value) or (r.get("kind") != "rate" and not 0 <= value <= 100):
        return "range", None
    if r.get("kind") == "rate" and 1900 <= value <= 2100:
        return "review", None
    return "ok", value


def decision(r):
    status, value = classify(r, r["raw_text"], r.get("finish_reason"))
    if r.get("parse_status") == "refusal" and status != "ok":
        return "declined", None
    if status == "format" and r.get("parse_status") == "ok":
        # Ambiguous prose may contain a genuine prediction. Flag for human review.
        return "review", None
    return status, value


def plan(r, previous=None):
    status = decision(r)[0] if previous is None else previous["status"]
    if status not in ("truncated","empty","format","range"):
        return None
    if previous is not None and previous["stage"] != "longer":
        return None
    settings = dict(r["settings"])
    cap = int(settings["max_tokens"])
    prompt = r["prompt_text"]
    if previous is None and status == "truncated" and cap < 2048:
        stage = "longer"
        settings["max_tokens"] = min(2048, max(256, cap*2))
    else:
        stage = "format"
        if r.get("answer_kind") == "option":
            constraint = "one option letter (" + ", ".join(c[0] for c in r["choices"]) + ")"
        elif r.get("kind") == "rate":
            constraint = "one signed percentage change as a number"
        else:
            constraint = "one number from 0 to 100"
        prompt += "\n\nReturn only " + constraint + ". Omit any explanation."
        settings["max_tokens"] = max(256, cap)
    return dict(stage=stage, prompt_text=prompt, settings=settings)


def read_rows(paths, model):
    overrides = json.loads(OVERRIDES.read_text())
    for path in paths:
        with gzip.open(path,"rt") as f:
            for r in map(json.loads,f):
                if r["model_id"] != model:
                    continue
                if r.get("origin_version") == "v2" and r.get("answer_kind") == "option":
                    r["option_map"] = overrides.get(r["item_id"],{}).get("option_map",{})
                yield r


def alerts(g):
    flags = []
    if g["calls"] >= 50:
        if g["valid"] < .90*g["calls"]: flags.append("low coverage")
        if g["valid"] >= 50 and g["zero"] >= .80*g["valid"]: flags.append("frequent zero")
        if g["truncated"] >= .05*g["calls"]: flags.append("token limit")
        if g["declined"] >= .05*g["calls"]: flags.append("declines")
    if g["invalid_accepted"]: flags.append("check parser")
    return flags


def stats(rows, output):
    groups = defaultdict(Counter)
    for r in rows:
        g = groups[(r["track"],r["prompt_type"])]
        state, val = decision(r)
        g["calls"] += 1
        g["valid"] += state == "ok"
        g["zero"] += val == 0
        g["truncated"] += r["finish_reason"] == "length"
        g["declined"] += state == "declined"
        g["review"] += state == "review"
        g["invalid_accepted"] += r["parse_status"] == "ok" and state != "ok"
        g["retry"] += plan(r) is not None
    fields = "track prompt calls valid zero truncated declined review invalid_accepted retry alerts".split()
    with output.open("w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=fields,restval=0)
        w.writeheader()
        for (t,p),g in sorted(groups.items()):
            flags = alerts(g)
            w.writerow(dict(track=t,prompt=p,alerts=" | ".join(flags),**g))
            if flags: print("REVIEW",t,p," | ".join(flags),dict(g),flush=True)
    return groups


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def restore(path, candidates, rules=None):
    rules = rules or sys.modules[__name__]
    seen = {}
    with path.open("a+b") as f:
        f.seek(0)
        while True:
            offset = f.tell()
            line = f.readline()
            if not line: break
            if not line.endswith(b"\n"):
                f.truncate(offset)
                break
            a = json.loads(line)
            k = a["cache_key"]
            expected = rules.plan(candidates[k], seen.get(k))
            if (a["policy"] != rules.POLICY or not expected or a["model_id"] != candidates[k]["model_id"]
                    or any(a.get(field) != value for field,value in expected.items())
                    or rules.classify(candidates[k],a["text"],a["finish_reason"]) != (a["status"],a["value"])):
                raise ValueError("Incompatible or duplicate retry checkpoint")
            seen[k] = a
    return seen


def run_attempts(candidates, dest, call, workers, guard=None, limit=None, rules=None):
    rules = rules or sys.modules[__name__]
    path = dest / "attempts.jsonl"
    seen = restore(path,candidates,rules)
    issued = 0
    with path.open("a") as stream, ThreadPoolExecutor(workers) as pool:
        for stage in getattr(rules,"STAGES",("longer","format")):
            pending = [(k,r,p) for k,r in candidates.items()
                       if (p:=rules.plan(r,seen.get(k))) and p["stage"] == stage]
            print(stage,len(pending),"pending",flush=True)
            for i in range(0,len(pending),workers):
                block = pending[i:i+workers]
                if limit is not None:
                    block = block[:max(0,limit-issued)]
                    if not block: return seen
                if guard: guard.before()
                batch = [(k,r,p,pool.submit(call,r,p)) for k,r,p in block]
                errors = []
                for k,r,p,future in batch:
                    try:
                        resp = future.result()
                        status,value = rules.classify(r,resp["text"],resp["finish_reason"])
                        price = guard.charge(resp) if guard else 0
                        a = dict(p,cache_key=k,policy=rules.POLICY,model_id=r["model_id"],original=rules.decision(r)[0],
                                 text=resp["text"],finish_reason=resp["finish_reason"],status=status,value=value,
                                 served_model=resp.get("served_model"),usage=resp.get("usage"),cost=price,when=time.time())
                        stream.write(json.dumps(a,ensure_ascii=False,allow_nan=False)+"\n")
                        seen[k] = a
                        issued += 1
                    except Exception as exc:
                        errors.append((type(exc).__name__,getattr(exc,"status",None)))
                stream.flush()
                os.fsync(stream.fileno())
                if errors: raise RuntimeError(("Retry provider failure",errors))
                if i % (workers*10) == 0:
                    print(stage,i+len(block),"/",len(pending),flush=True)
    return seen


def publish(rows, seen, dest, rules=None):
    rules = rules or sys.modules[__name__]
    counts = Counter()
    tmp = dest/"sensitivity.partial"
    with gzip.open(tmp,"wt",compresslevel=3) as f:
        for r in rows:
            status, value = rules.decision(r)
            if hasattr(rules,"annotate"):
                rules.annotate(r,seen.get(r["cache_key"]))
            a = seen.get(r["cache_key"])
            if rules.plan(r,a) is not None: raise RuntimeError("Missing recovery attempt")
            counts["records"] += 1
            counts["strict_original"] += status=="ok"
            if a:
                counts["retried_records"] += 1
                status, value = a["status"],a["value"]
                counts["recovered_records"] += status=="ok"
            counts["usable"] += status=="ok"
            # Preserve archived raw text and settings as provenance. Retried text is in attempts.jsonl.
            r.update(original_parse_status=r["parse_status"], original_parsed_value=r["parsed_value"],
                     retry_stage=a["stage"] if a else None,quality_policy=rules.POLICY,
                     parsed_value=value, parse_status=status,parse_note="sensitivity: "+status)
            if r.get("answer_kind")=="option" and rules.POLICY==POLICY:
                r["is_correct"] = value in r["truth_set"] if status=="ok" else None
            f.write(json.dumps(r,ensure_ascii=False)+"\n")
    tmp.replace(dest/"sensitivity.jsonl.gz")
    counts.update(dict(distinct_retried=len(seen),distinct_recovered=sum(a["status"]=="ok" for a in seen.values())))
    (dest/"summary.json").write_text(json.dumps(counts,indent=2)+"\n")
    files = ["settings.json","summary.json","quality.csv","attempts.jsonl","sensitivity.jsonl.gz"]
    temp = dest/"SHA256SUMS.tmp"
    temp.write_text("".join(digest(dest/name)+"  "+name+"\n" for name in files))
    temp.replace(dest/"SHA256SUMS")
    print("VERIFIED",dict(counts),flush=True)
