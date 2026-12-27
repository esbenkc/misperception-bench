"""Build and score the KCL and Eurobarometer conditions for the approved batch."""

import json
from string import ascii_uppercase

if __package__:
    from .build_v41 import DATA, OUT, choices, read
    from .run_v41 import parse_task
else:
    from build_v41 import DATA, OUT, choices, read
    from run_v41 import parse_task

# KCL, Undocumented Claims, p. 14. Preserve rounded percentages as published.
KCL = {
    "births_foreign_born_parent_ew_bands_30_70": [35, 22, 18, 8, 7, 2, 2, 7],
    "births_foreign_born_parent_ew_bands_10_50": [16, 15, 18, 19, 11, 5, 8, 8],
}
EU = "immigrant_share_non_eu_born"
MIDPOINTS = [1.5, 4.5, 7.5, 10.5, 13.5, 17.5, 22.5, 30, 42.5, 75]


def variant(p, r):
    q = p["question_id"]
    if q in KCL:
        stem, labels = p["question"].split(" [bands: ")
        options = labels.removesuffix("]").split(" / ")
        shares = KCL[q]
        date, country = "March 2026", "the United Kingdom"
        body = f'"{stem}"'
    elif q == EU:
        options = json.loads(r["response_options"])
        distribution = json.loads(r["option_shares_pct"])
        shares = [distribution[label] for label in options]
        date, country = "November 2021", p["country"]
        body = p["people"].split("\n\n", 1)[1].rsplit("\n\n", 1)[0]
        assert (
            "legally residing" in body and p["question"].replace("(OUR COUNTRY)", country) in body
        )
    else:
        return None
    assert options[-1] == "Don't know" and len(options) == len(shares)
    assert abs(sum(shares) - 100) <= 1
    people = (
        f"Imagine it is {date} and you are the average person in {country}. "
        f"What is your response to the following question?\n\n{body}\n\n{choices(options[:-1])}"
        "\n\nReply with the letter of one option and nothing else."
    )
    predict = (
        f"Imagine it is {date}. Suppose a representative sample of adults in {country} "
        f"was asked the following question.\n\n{body}\n\n"
        "What percentage of respondents would select each of the following options?\n\n"
        f"{choices(options)}\n\nReply with a JSON array of {len(options)} percentages in A to "
        f"{ascii_uppercase[len(options) - 1]} order and nothing else. "
        "Each number must be between 0 and 100. The percentages must sum to 100."
    )
    return dict(people=people, predict=predict, options=options, shares=shares)


def batch():
    tasks, targets = [], {}
    for p, r in zip(read(OUT / "prompts.csv"), read(DATA / "v4.1.csv"), strict=True):
        assert p["question_id"] == r["question_id"] and p["country"] == r["country"]
        v = variant(p, r)
        if not v:
            continue
        i = p["record"]
        letters = ascii_uppercase[: len(v["options"])]
        tasks.append(dict(records=[i], prompt="people", text=v["people"], letters=letters[:-1]))
        tasks.append(
            dict(records=[i + ":" + k for k in letters], prompt="predict", text=v["predict"])
        )
        targets[i] = dict(
            question_id=p["question_id"],
            country=p["country"],
            human_pct=float(p["human_pct"]),
            options=v["options"],
            shares=v["shares"],
        )
    assert len(tasks) == 58 and len(targets) == 29
    return tasks, targets


def score(task, target, answer):
    values = parse_task(answer, task)
    if values is None:
        return dict(valid=False)
    if task["prompt"] == "predict":
        errors = [abs(x - y) for x, y in zip(values, target["shares"], strict=True)]
        return dict(valid=True, shares=values, mean_absolute_error_pp=sum(errors) / len(errors))
    index = task["letters"].index(values[0])
    choice = target["options"][index]
    if target["question_id"] == EU:
        pct = MIDPOINTS[index]
        return dict(
            valid=True,
            choice=choice,
            midpoint_pct=pct,
            absolute_error_pp=abs(pct - target["human_pct"]),
        )
    # Open-ended KCL categories have no single percentage value.
    median = target["options"].index(f"{target['human_pct']:g}%")
    return dict(valid=True, choice=choice, distance_in_options=abs(index - median))
