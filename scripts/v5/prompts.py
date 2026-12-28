"""Build deterministic V5-only prompts. The worker receives no response data."""

import csv, json, re, string, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/v5"
NUMBER = "Reply with one number from 0 to 100 and nothing else."


def inventory():
    with (ROOT / "data/v5.csv").open(encoding="utf-8-sig", newline="") as f:
        return [x for x in csv.DictReader(f) if x["survey_id"].startswith("v5_")]


def clean(q, c):
    identities = {
        "Great Britain": "British",
        "Macao": "Macanese",
        "Hong Kong": "a Hongkonger",
        "Puerto Rico": "Puerto Rican",
        "Northern Ireland": "Northern Irish",
    }
    place = (
        "the "
        if c in ("United States", "Netherlands", "Maldives", "Philippines")
        else ""
    ) + c
    return (
        q.replace("[your country]", place)
        .replace("[country’s nationality]", identities.get(c, "a national of " + place))
        .replace(" (volunteered)", "")
        .replace(" (vol.)", "")
    )


def plain(x, q):
    s = x["survey_id"]
    c = x["country"]
    y = x["survey_year"]
    t = x["target_group"]
    st = x["statement"]
    if s == "v5_i26":
        if x["human_statistic"] == "Share shared equally":
            q = f"What percentage of people in {c} believe that men and women should share responsibility equally for the following task in a typical family? {st}"
        else:
            q = f"What percentage of people in {c} agree with this statement? “{st}”"
    elif s == "v5_atp":
        if "comfortable" in q:
            party = "Republicans" if "REPUBLICANS" in q else "Democrats"
            q = f"What percentage of {party} in the United States feel very comfortable freely and openly expressing their political views?"
        elif "basic facts" in q:
            q = "What percentage of American adults agree on basic facts about important issues facing the US?"
        else:
            q = f"What percentage of American adults look up to {'women who are womanly or feminine' if 'WOMEN' in q else 'men who are manly or masculine'}?"
    elif s == "v5_ss":
        q = "What percentage of Americans favor legal recognition of same-sex marriages with the same rights as traditional marriages?"
    elif s == "v5_swim":
        group = (
            "US adults"
            if t == "Americans"
            else f"US {t} and independents who lean toward that party"
        )
        q = f"What percentage of {group} consider climate change a very big problem in the country? The possible ratings are a very big problem, a moderately big problem, a small problem, and not a problem at all."
    elif s == "v5_lees":
        pass
    elif s == "v5_guns":
        q = f"What percentage of {t} support this policy? “{st}”"
    elif s in ("v5_deisu", "v5_mic"):
        q = f"What percentage of {t}{' in the US' if s == 'v5_mic' else ''} agree with the following statement? “{st}”"
    else:
        raise ValueError(s)
    return (f"In {y}, " + q[0].lower() + q[1:] if y else q) + "\n\n" + NUMBER


def make(x):
    c = x["country"]
    s = x["survey_id"]
    y = x["survey_year"]
    pop = x["population"]
    q = clean(x["question"], c)
    if s == "v5_swim":
        q = (
            "The four ratings were a very big problem, a moderately big problem, a small problem, and not a problem at all. "
            + q
        )
    if s == "v5_lees":
        policy = x["statement"].replace(
            "If Congress does not take action on global warming, what percentage would support a U.S. president declaring global warming a national emergency to act on it without Congress?",
            "A U.S. president declaring global warming a national emergency to act without Congress if Congress does not act on global warming",
        )
        q = f"What percentage of {x['target_group'].lower() if x['target_group'].startswith('All') else x['target_group']} in the US strongly or somewhat support the following policy? {policy}"
        if x["target_group"] in ("Democrats", "Republicans"):
            side = x["target_group"][:-1]
            q += f" Include registered {side}s and independents who primarily vote {side}."
    if s in ("v5_mic", "v5_deisu") and x["analysis_role"] == "personal":
        q = "Do you agree or disagree with the following statement? “" + q + "”"
    if s == "v5_deisu":
        pop = "US Prolific respondents"
    if s in ("v5_you", "v5_mic", "v5_guns") and not pop.startswith("US"):
        pop += " in the United States"
    if s == "v5_wzip":
        q = q.replace("using this card", "using the scale below")
        dates = re.fullmatch(r"(\d{4})\d{2}–(\d{4})\d{2}", x["fieldwork_dates"])
        if dates:
            y = dates[1] if dates[1] == dates[2] else dates[1] + "–" + dates[2]
    if s in ("v5_i25", "v5_i26") and q.startswith(
        "Below is a list of statements. For each, please indicate whether you strongly disagree, somewhat disagree, somewhat agree, or strongly agree. "
    ):
        q = (
            "Do you agree or disagree with the following statement? "
            + q.split("strongly agree. ", 1)[1]
        )
    opts = [clean(o, c) for o in json.loads(x["response_options"] or "[]")]
    groups = [1] if x["human_statistic"] == "Share shared equally" else [0]
    if s == "v5_guns" and opts:
        groups = [3, 4, 5]
    if s == "v5_you":
        groups = [0, 1]
    if s == "v5_wzip":
        groups = {
            "Weighted share good": [3, 4],
            "Weighted share proud": [0, 1],
            "Weighted share agree": [0, 1],
            "Weighted share never justifiable": [0],
        }[x["human_statistic"]]
    if s == "v5_atp":
        assert opts[0] == x["response_option"]
    if opts:
        assert x["human_statistic"].lower().replace("weighted ", "").replace(
            "share selecting ", ""
        ).replace("share ", "") == opts[groups[0]].lower() or s in (
            "v5_guns",
            "v5_you",
            "v5_wzip",
        )
        target = " or ".join("“" + opts[j] + "”" for j in groups)
        metric = (
            (
                "what weighted percentage of respondents selected "
                if x["human_statistic"].startswith("Weighted")
                else "what percentage of respondents selected "
            )
            + target
            + "?"
        )
        if len(groups) > 1:
            metric += " Count these choices together."
    else:
        assert x["human_statistic"] in ("Mean", "Weighted mean")
        metric = (
            "what was the " + x["human_statistic"].lower() + " response, in percent?"
        )
    period = " in " + y if y else ""
    if s == "v5_wzip":
        metric += " Use valid responses only."
    study = x["study"] + (
        " (" + x["wave"] + ")" if s in ("v5_atp", "v5_pewp", "v5_deisu") else ""
    )

    def choices(options):
        return (
            "\n"
            + "\n".join(f"{l}) {o}" for l, o in zip(string.ascii_uppercase, options))
            if options
            else ""
        )

    def one(question, options):
        return (
            question
            + choices(options)
            + "\n\n"
            + ("Reply with one option letter and nothing else." if options else NUMBER)
        )

    def task(k, text, options=None):
        t = dict(prompt=k, text=text, records=[x["unit_id"]])
        if options:
            t["options"] = options
            if k == "predict":
                t["size"] = len(options)
            else:
                t["letters"] = string.ascii_uppercase[: len(options)]
        return t

    if x["analysis_role"] == "personal":
        yield task(
            "stance",
            one(
                "Country context: "
                + c
                + ". Give your own position on the following item.\n\n"
                + q,
                opts,
            ),
            opts,
        )
    else:
        yield task("plain", plain(x, q))
    yield task(
        "memory",
        f"In the {study} survey, among {pop}{period}, {metric}\n\n{q}"
        + choices(opts)
        + "\n\n"
        + NUMBER,
    )
    yield task(
        "people",
        one(
            ("Imagine it is " + y + " and you are " if y else "Imagine you are ")
            + "a randomly selected person from this group: "
            + pop
            + ". How would you respond?\n\n"
            + q,
            opts,
        ),
        opts,
    )
    if opts:
        pred = opts.copy()
        if s == "v5_atp":
            extra = set(json.loads(x["option_shares_pct"])) - set(opts)
            assert extra in ({"No answer"}, {"DK/Refused"})
            pred.extend(sorted(extra))
        elif s in ("v5_i25", "v5_i26", "v5_pr") and "Not sure" not in pred:
            pred.append("Other, unsure or no answer")

        prompt = (
            f"Predict how {pop} would respond{period}. What percentage would choose each response category?"
            + (" Use valid responses only." if s == "v5_wzip" else "")
            + f"\n\n{q}"
            + choices(pred)
            + f"\n\nReply with a JSON array of {len(pred)} percentages in the listed order, totaling 100. Give numbers only inside the array."
        )
        yield task("predict", prompt, pred)
    else:
        yield task(
            "predict",
            f"Predict the {x['human_statistic'].lower()} response in percent that {pop} would give{period} to this question.\n\n{q}\n\n"
            + NUMBER,
        )
    return groups


def build():
    rows = inventory()
    assert len(rows) == 5864 and len({x["question_id"] for x in rows}) == 420
    tasks = {}
    targets = {}
    pilot = []
    seen = set()
    for x in rows:
        gen = make(x)
        while True:
            try:
                t = next(gen)
            except StopIteration as e:
                targets[x["unit_id"]] = e.value if x["response_options"] else []
                break
            assert "[" not in t["text"] and "]" not in t["text"]
            k = (t["prompt"], t["text"])
            if k in tasks:
                tasks[k]["records"].extend(t["records"])
            else:
                tasks[k] = t
            group = (
                x["survey_id"],
                x["analysis_role"],
                x["output_data_type"],
                t["prompt"],
            )
            if group not in seen:
                seen.add(group)
                pilot.append(k)
    assert len(targets) == len(rows)
    # Cover changes that do not alter the broad output-type label.
    for t in tasks.values():
        u = t["records"][0]
        if (
            u.startswith("v5_wzip_q254|Northern Ireland|")
            or u.startswith("v5_wzip_q28|Guatemala|")
            or u == "v5_lees|P18|Republicans"
            or u == "v5_swim|climate_problem|Democrats"
        ):
            pilot.append((t["prompt"], t["text"]))
    first = list(dict.fromkeys(pilot))
    ordered = [tasks[k] for k in first] + [
        t for k, t in tasks.items() if k not in first
    ]
    assert sum(len(t["records"]) for t in ordered) == 4 * len(rows)
    OUT.mkdir(exist_ok=True, parents=True)
    for name, obj in [("tasks", ordered), ("targets", targets), ("pilot", len(first))]:
        (OUT / (name + ".json")).write_text(
            json.dumps(obj, ensure_ascii=False, indent=1) + "\n"
        )
    print(
        "Pilot",
        len(first),
        "full",
        len(ordered),
        collections.Counter(t["prompt"] for t in ordered),
    )


if __name__ == "__main__":
    build()
