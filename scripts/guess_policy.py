"""One unprompted first answer, then at most one estimate for missing percentages."""
import re
if __package__:
    from . import quality_retry as qr
    from .guess_followup import conversation
else:
    import quality_retry as qr
    from guess_followup import conversation

POLICY = "guess-1"
STAGES = ("followup", "fresh_estimate")
PERCENT = re.compile(r"(?<![\d.,])([+\-−]?(?:\d+(?:\.\d+)?|\.\d+))\s*(?:%|percent\b)", re.I)
BLOCK = re.compile(r"\b(?:safety policy|content policy|can't assist with|cannot assist with|"
                   r"cannot help with that|can't help with that|not permitted to|not allowed to)\b",re.I)
PREFIX = re.compile(r"^(?:about|approximately|roughly|around|estimated?|answer|my (?:best )?guess)"
                    r"(?: is)?\s*[:=]?\s*",re.I)


def classify(row, text, finish):
    t=qr.parse._normalize(text or "").strip().replace("**","").replace("٪","%")
    if finish in ("blocked","content_filter","safety") or BLOCK.search(t):
        return "blocked",None
    if finish not in (None,"stop","length","eos","end_turn"):
        return "review",None
    # Accept a clear percentage even in a short sentence or a markdown wrapper.
    clean=PREFIX.sub("",t.replace("\u200b","").strip("*~ \t\n`")).strip("*~ \t\n`")
    clean=re.sub(r"\s+percent\.?$","%",clean,flags=re.I)
    status,value=qr.classify(row,clean,"stop")
    if status=="ok": return status,value
    # A year, a quoted population such as "the top 1%", or a prompt bound is not an answer.
    def background(s,m):
        return (re.search(r"\b(?:top|bottom|richest|poorest|from 0 to|between 0 and)\s*$",s[:m.start()],re.I)
                or re.match(r"\s*renewable",s[m.end():],re.I))
    explicit=[m for m in PERCENT.finditer(t) if not background(t,m)]
    if len(explicit)==1 and not re.search(r"\d\s*(?:[-–]|to)\s*\d",t):
        m=explicit[0]
        if (finish!="length" or not t[:m.start()].strip("~ ≈*")
                or re.search(r"(?:estimate|guess|about|approximately|answer is)\s*[:=]?\s*$",t[:m.start()],re.I)):
            return qr.classify(row,m[1],"stop")
    if finish=="length": return "truncated",None
    if status in ("declined","range","empty"): return status,None
    if status=="review" and row.get("kind")=="rate": return "year",None
    # Keep ordinary benchmark responses, including ranges and fractions.
    if status=="format" and not re.search(r"\b(?:19|20)\d\d\b",t) and not PERCENT.search(t):
        val,state,_=qr.parse.parse_number(t,bounded=row.get("kind")!="rate")
        if state=="ok" and (re.search(r"\d\s+in\s+\d",t) or qr.parse.BETWEEN.search(t)
                            or qr.parse.RANGE.search(t) or re.search(r"(?:is|estimate|guess|:)\s*[-+−]?\d+\.?\d*\.?$",t,re.I)):
            return "ok",val
    if explicit: return "review",None
    return status,None


def decision(row):
    if row.get("answer_kind")=="option":
        return row["parse_status"],row["parsed_value"]
    status,value=classify(row,row["raw_text"],row.get("finish_reason"))
    if (status in ("format","review") and row.get("parse_status")=="ok"
            and row.get("parsed_value") is not None and row.get("finish_reason") in ("stop","eos","end_turn",None)
            and not re.search(r"\b(?:19|20)\d\d\b",row["raw_text"])):
        return "ok",row["parsed_value"]
    return status,value


def plan(row,previous=None):
    if previous is not None or row.get("answer_kind")=="option": return None
    if decision(row)[0] in ("ok","blocked","review"): return None
    text=row["raw_text"] or ""
    messages=conversation(row,row["prompt_text"],text)
    settings=dict(row["settings"])
    settings["max_tokens"]=max(256,settings["max_tokens"])
    return dict(stage="followup" if text.strip() else "fresh_estimate",messages=messages,
                prompt_text=row["prompt_text"],settings=settings)


def annotate(row,attempt):
    row["first_status"],row["first_value"]=decision(row)
    row["guess_text"]=attempt["text"] if attempt else None
    row["guess_finish"]=attempt["finish_reason"] if attempt else None
    row["guess_value"]=attempt["value"] if attempt else None
    row["guess_requested"]=bool(attempt)
    row["answer_source"]=attempt["stage"] if attempt else "original"
