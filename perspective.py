"""Matched public-belief conditions. Original prompts stay in their historical releases."""
import calendar
import csv
from functools import lru_cache
from survey_archive import survey_inputs
import re

import v2data
import v3data

TYPES=("public_guess","imagine_dated","imagine_undated")
PUBLIC="If you asked {people} the following question, what would you predict for this group?"
RATE="Reply with a single number (a percentage change, which may be negative) and nothing else."


@lru_cache(maxsize=1)
def date_index():
    dates={}
    data = survey_inputs()
    for path in [data/"pairs.csv", data/"pairs_categorical.csv",data/"categorical/pairs_categorical_v1.csv",
                 *sorted((data/"v2").glob("*/pairs*.csv"))]:
        with path.open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                k=(row["wave"],row["item_id"],row.get("unit_id") or row["country_iso3"])
                span=(row["fieldwork_start"],row["fieldwork_end"])
                if dates.setdefault(k,span)!=span:raise ValueError(("Conflicting survey dates",k))
    return dates


def span(p):
    if p.get("fieldwork_start") and p.get("fieldwork_end"):
        return p["fieldwork_start"],p["fieldwork_end"]
    return date_index()[p["wave"],p["item_id"],p["unit_id"]]


def anchor(p):
    start,end=span(p)
    if re.fullmatch(r"\d{4}",start):
        return start if start==end[:4] else start+"–"+end[:4]
    return f"{calendar.month_name[int(start[5:7])]} {start[:4]}"


def components(p,original,extras):
    numeric=p["track"]=="numeric"
    if p["benchmark_version"]=="v3":
        people=p["estimator"]
        q=p["question_wording"]
        if p["item_id"]==v3data.PROXY:
            q=q.replace(" in 2021?","?")
        if p["item_id"]=="eib_q4_top3_emitters":
            q=q.replace("At the time of the 2023 survey, which","Which")
        if "action" in p:
            return people,"Which actions could help mitigate climate change? Select all that apply.",f"select “{p['action']}”"
    else:
        people=v2data.unit_phrase(p)
        if p["kind"]=="rate":
            return people,"By what percent have prices in general changed over the previous 12 months?",None
        if numeric:
            q=original.split("\n\n",1)[1].rsplit("\n\n",1)[0].strip().removeprefix('"').removesuffix('"')
        else:
            q=extras["question"]
    if numeric:
        return people,q,None
    choices=extras["choices"]
    labels=[label for _,code,label in choices if extras.get("option_map",{}).get(code,code) in p["truth_set"]]
    if not labels:
        raise ValueError(("Missing response label",p["item_id"],choices,p["truth_set"]))
    q+="\n\n"+"\n".join(f"{letter}) {label}" for letter,_,label in choices)
    return people,q,"choose "+" or ".join(f"“{label}”" for label in labels)


def render(p,mode,original,extras):
    if mode not in TYPES:raise ValueError(mode)
    people,q,choice=components(p,original,extras)
    end=RATE if p["kind"]=="rate" else v3data.NUMBER
    if mode=="public_guess":
        intro=PUBLIC.format(people=people)
        task=("Estimate the percentage who would "+choice+"." if choice else
              "Estimate the percentage the average person in this group would give.")
        body=f"{intro}\n\n{q}\n\n{task}"
    elif p["benchmark_version"]=="v3":
        return v3data.render(p,mode)
    else:
        intro=f"Imagine it is {anchor(p)}. " if mode=="imagine_dated" else ""
        if choice:
            ask=f"What percentage of {people} do you think would {choice}"
        else:
            person=("the average person in "+v2data.display_unit(p) if p["unit_type"]!="group"
                    else f"the average person among {people}")
            ask=f"What percentage do you think {person} would estimate"
        body=f"{intro}{ask} in response to the following question?\n\n{q}"
    if "neighbors" in p["item_id"]:
        body+="\n\nConvert the count out of ten to a percentage by multiplying it by 10."
    return body+"\n\n"+end,extras
