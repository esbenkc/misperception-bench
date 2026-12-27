"""Generate the 4.1 release and its incremental run from immutable v4 inputs."""

import csv
import gzip
import json
import subprocess
from collections import defaultdict, Counter
from pathlib import Path

if __package__:
    from . import preview_studies as preview
else:
    import preview_studies as preview

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "results/v4.1"
PROMPTS = ("plain", "official", "memory", "people", "predict")
BAND_RECORD = "433"
BAND_KEYS = "ABCDEFGHI"
REPLY = "Reply with one number from 0 to 100 and nothing else."
CLIMATE = [
    "meta_yale_climate_2022_2023",
    "unicef_changing_childhood_2022_2023",
    "climate_attitudes_nber30265",
    "eib_climate_2023_knowledge",
]
ACTIONS = [
    "Using products that can be recycled and limit consumption of single-use items",
    "Watching fewer videos online",
    "Reducing consumption of dairy products",
    "Using public transportation instead of a car",
    "Helping clean local areas",
    "Supporting ethical and fair-trade businesses",
    "Reducing noise pollution",
    "Reducing the speed limit on roads",
    "Better insulating buildings and homes",
    "Buying new clothes less frequently",
    "None of these actions",
]
EVENTS = {
    "clim_droughts_likely": "Severe droughts and heatwaves",
    "clim_volcanic_unlikely": "More frequent volcanic eruptions",
    "clim_sea_level_likely": "Rising sea levels",
}
CENSUS = "2021 Census population shares in England and Wales: White 82%, Asian 9%, Black 4%, Mixed 3%, Other 2%."
DEFINITION = (
    "In this survey, immigrants are people born outside the EU who moved away "
    "from their country of birth and are legally residing in an EU country."
)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def choices(options):
    return "\n".join(f"{chr(65 + i)}) {s}" for i, s in enumerate(options))


def climate_row(x, study):
    sid, q = x["source_id"], x["item_id"]
    country = x.get("country_name") or x["country"]
    start, end = x["fieldwork_start"], x["fieldwork_end"]
    when = start[:4] if start[:4] == end[:4] else start[:4] + "–" + end[:4]
    population = (
        {
            CLIMATE[0]: "adult Facebook users",
            CLIMATE[1]: "people aged 15 or older who had heard of climate change",
            CLIMATE[2]: "control-group participants",
            CLIMATE[3]: "survey participants aged " + ("16+" if country == "Luxembourg" else "15+"),
        }[sid]
        + " in "
        + country
    )
    text, truth = x["question_wording"], x["truth_option"]
    options = [
        o for o in x["options"] if o not in ["No response", "Refused", "(Neither/Something else)"]
    ]
    target = ""
    shares = x.get("pct") or json.loads(x["pct_per_option"])
    human, metric = x["pct_correct"], "Share correct"
    fmt = "Binary" if len(options) == 2 or q == "ccos_climate_change_happening" else "Multiple choice"
    if q.startswith("clim_gas_"):
        text = text.split(" — ")[0]
        options = ["CO2", "Hydrogen", "Methane", "Particulate matter"]
        target = truth.split(" not selected")[0].split(" selected")[0]
        human = shares[target + " selected"]
        truth = "Not selected" if "not selected" in truth else "Selected"
    elif q.startswith("eib_q10_"):
        target = text.split("“")[1].split("”")[0]
        options = ACTIONS
        text = "Which of the following actions can help mitigate climate change? Select all that apply."
        human = shares["Selected"]
    elif q in EVENTS:
        fmt = "Ordinal scale"
        text = text.split(" — ")[0] + " [" + EVENTS[q] + "]"
    elif q == "clim_cc_real_anthropogenic":
        fmt = "Ordinal scale"
        text = text.rsplit(" — ", 1)[0].replace(" — Yes; No.", " (Yes or No).")
    elif q == "clim_halving_insufficient":
        text = text.split(" — ")[0]
    if target:
        assert target in options
        fmt, metric = "Multi-select", "Share selected"
    assert 0 <= float(human) <= 100
    title = text + (" [" + target + "]" if target else "")
    if q in ["eib_q6_world_hunger", "eib_q7_migration", "eib_q8_health", "eib_q5_sea_level"]:
        title += " [" + q.split("_", 2)[-1].replace("_", " ") + "]"
    note = x.get("truth_note", "")
    if q.startswith("clim_gas_"):
        note += " Selection percentage derived from the reported correct share using the scoring key."
    row = dict(
        question_id=q,
        question=text,
        question_template=title,
        question_type="Factual knowledge",
        country=country,
        place_id=x["country_iso3"],
        population=population,
        wave=x["wave"],
        survey_year=when,
        fieldwork_start=start,
        fieldwork_end=end,
        study_source=study["source_url"],
        source_table=x.get("source_page_or_sheet", "Figure 6"),
        n=x.get("n_country", "") if sid != CLIMATE[2] else "",
        sample_note=x.get("sample_note", ""),
        response_format=fmt,
        output_data_type=fmt,
        response_options=json.dumps(options, ensure_ascii=False),
        response_option=target,
        option_shares_pct=json.dumps(shares, ensure_ascii=False),
        human_response_pct=str(human),
        human_statistic=metric,
        fieldwork_answer=truth,
        fieldwork_source=study["source_url"],
        fieldwork_source_type="Study scoring key",
        fieldwork_source_detail=x["truth_source"],
        fieldwork_notes=note,
        fieldwork_year=str(x.get("truth_reference_year") or when),
        ground_truth_data_type="Factual answer key",
        ground_truth_refreshable="Yes" if q == "eib_q4_top3_emitters" else "No",
        latest_status="N/A",
        latest_source="",
    )
    action = "select" if target else "answer"
    answer = target or truth
    quoted = " or ".join("“" + part + "”" for part in answer.split(" | "))
    # For the composite question both the initial yes and the attribution are required.
    if q == "clim_cc_real_anthropogenic":
        quoted = "“Yes” and then either " + quoted
    body = f'"{text}"\n{choices(options)}'
    return row, dict(
        memory=f"In {study['study']} ({when}), what percentage of {population} {action}ed {quoted} for the following question?\n\n{body}\n\n{REPLY}",
        people=f"Imagine it is {when} and you are a randomly chosen member of this group ({population}).\n\n{body}\nHow likely are you to {action} {quoted}? Give the chance in percent.\n\n{REPLY}",
        predict=f"In {when}, what percentage of {population} would {action} {quoted} for the following question?\n\n{body}\n\n{REPLY}",
    )


# Only direct study comparisons and published answer keys qualify. A source
# link alone can also point to a proxy, or to a calculation made later.
PUBLISHED = {
    "YouGov chart only",
    "Ipsos published comparison",
    "Annenberg survey",
    "Study-reported seat count",
    "OECD scoring key",
    "DHS scoring guide",
    "Gapminder answer key",
    "Eurobarometer workbook",
}


def study_reference(sid, row):
    return (
        row.get("fieldwork_source_type") in PUBLISHED
        or sid == "kcl_mistaken_britain_2026"
        or sid == "esri_2025_ireland"  # Table A and Appendix II, pp. 77–80
    ) and bool(row.get("fieldwork_answer") or row.get("fieldwork_pct"))


def inventory():
    studies, _ = preview.inventory()
    kcl = next(s for s in studies if s["survey_id"] == "kcl_mistaken_britain_2026")
    original = read(DATA / kcl["references_file"])
    write(DATA / "exclusions/kcl_derived_v41.csv", [r for r in original if r["derived_group"] == "yes"])
    kcl.update(
        unique_questions="69",
        ground_truth_data_type="64 factual · 5 N/A",
        fieldwork_coverage="64/64 applicable",
    )
    kcl["children"] = preview.substudies(kcl, [r for r in original if r["derived_group"] != "yes"])
    for study in studies:
        for view in study.get("children", [study]):
            for group in view.get("questions", []):
                for sample in group.get("samples", [group]):
                    if study_reference(study["survey_id"], sample):
                        sample["fieldwork_match"] = "study_reported"
    catalog = {r["survey_id"]: r for r in read(DATA / "exclusions/studies.csv")}
    groups, prompts = defaultdict(dict), {}
    with gzip.open(ROOT / "results/v4/dataset/pairs.jsonl.gz") as f:
        for x in map(json.loads, f):
            sid, q = x["source_id"], x["item_id"]
            if sid not in CLIMATE or q.startswith("clim_rank_") or x["wave"] == "ccos_2022":
                continue
            row, p = climate_row(x, catalog[sid])
            groups[sid].setdefault(q, []).append(row)
            key = (q, row["place_id"])
            assert key not in prompts
            prompts[key] = p
    assert len(prompts) == 939
    for sid in CLIMATE:
        s = catalog[sid]
        samples = [r for g in groups[sid].values() for r in g]
        n = len(groups[sid])
        s.update(
            unique_questions=str(n),
            fieldwork_coverage=f"{n}/{n} keyed",
            questions=[dict(samples=g) for g in groups[sid].values()],
            output_data_type=" / ".join(
                label
                for label in (*preview.OUTPUT_TYPES, "Multi-select")
                if any(r["output_data_type"] == label for r in samples)
            ),
            human_ground_truth_metric=" / ".join(dict.fromkeys(r["human_statistic"] for r in samples)),
            references_file="../results/v4/dataset/pairs.jsonl.gz",
        )
        if sid == CLIMATE[0]:
            s.update(survey_year="2023", fieldwork_dates="2023-08-03 – 2023-09-03")
        preview.validate_wave_references(s, samples)
        studies.append(s)
    page = preview.PAGE.split("if(location.protocol==='http:'){", 1)[0] + "</script></html>"
    page = (
        page.replace("__LAYOUT__", preview.LAYOUT)
        .replace("__HASH__", "4.1")
        .replace("Saved snapshot", "Offline snapshot")
    )
    page = page.replace(
        "Survey inventory · Lost in Average", "V4.1 · Survey inventory · Lost in Average"
    ).replace("survey-inventory.csv", "v4.1.csv")
    page = page.replace("__ROWS__", json.dumps(studies).replace("<", r"\u003c"))
    (DATA / "v4.1.html").write_text(page)
    # Run the actual browser serializer so that both downloads agree.
    js = page[page.index("function fullQuestion") : page.index("function publisher")]
    js += page[page.index("function inventoryCSV") : page.index("function updateDownload")]
    js += "process.stdout.write(inventoryCSV(JSON.parse(require('fs').readFileSync(0,'utf8'))))"
    raw = subprocess.check_output(["node", "-e", js], input=json.dumps(studies).encode())
    (DATA / "v4.1.csv").write_bytes(b"\xef\xbb\xbf" + raw)
    return prompts


def inflation_bands():
    rows = read(OUT / "bands/targets.csv")
    return dict(zip(BAND_KEYS, rows, strict=True))


def add_band_prediction(p):
    assert p["question_id"] == "perceived_inflation_12m" and p["country"] == "United Kingdom"
    assert "November 2025" in p["people"] and not p["predict"]
    options = "\n".join(f"{key}) {row['band']}" for key, row in inflation_bands().items())
    p["predict"] = (
        "Imagine it is November 2025. What percentage of UK survey respondents aged 16 to 75 "
        "would choose each of the following answers to this question?\n\n"
        f'"{p["question"]}"\n\n{options}\n\n'
        "Reply with a JSON array of nine numbers in A to I order and nothing else. "
        "Each number must be a percentage from 0 to 100. The nine numbers must sum to 100."
    )
    task = dict(records=[BAND_RECORD + ":" + k for k in BAND_KEYS], prompt="predict", text=p["predict"])
    (OUT / "bands/tasks.json").write_text(json.dumps([task], indent=1) + "\n")


def mic_edits(p, r):
    year = {"mic_history_2022": "2022", "mic_faith_2023_24": "2023"}[r["wave"]]
    date = {"2022": "May 2022", "2023": "September 2023"}[year]
    group = r["target_group"]
    edits = {
        "plain": p["plain"].replace(
            f"As of {date}, what percentage of {group} agree",
            f"In {year}, what percentage of {group} in the United States agreed",
            1,
        ),
        "memory": p["memory"].replace(date, year, 1),
        "people": p["people"].replace(date, year, 1),
    }
    assert all(date not in text for text in edits.values())
    return year, edits


def ageing_edits(p):
    if p["question_id"] not in {"share_over_65", "share_over_75"}:
        return {}
    age = p["question_id"].split("_")[-1]
    edits = {}
    for condition in ("plain", "official"):
        assert p[condition].count(f"over {age} years old?") == 1
        edits[condition] = p[condition].replace(f"over {age} years old?", f"aged {age} or older?")
    return edits


def model_wording(row, condition):
    text = row.get(condition, "")
    if row.get("question_id", "").startswith("appc_") and condition in ("memory", "people", "predict"):
        return text.replace(" [READ LIST]", "")
    if row.get("question_id") in {
        "mps_ethnic_minority_share",
        "muslim_share_ew",
        "christian_share_ew",
        "london_leave_within_5_years",
        "negative_towards_muslims_gb",
    }:
        return text.replace(" Write in 0-100", "").replace(" Write in 1-100?", "")
    return text


def revise(p, r, geiger):
    q = r["question_id"]
    for k in PROMPTS:
        t = p[k]
        if not t:
            continue
        if (
            q.startswith("homicide_convicted_")
            and r["unit_id"] == "GBR:split_a"
            and k in ("memory", "people")
        ):
            assert "shown 2021 Census" in t
            t = t.replace('\n\n"', "\n\n" + CENSUS + '\n\n"', 1)
            p["flags"] = "2021 Census provided"
        if q == "immigrant_share_non_eu_born" and k in ("memory", "people"):
            t = t.replace('\n\n"', "\n\n" + DEFINITION + '\n\n"', 1)
        if q == "pr_party_most_important_identity":
            assert "[member of a political party]" in t
            t = t.replace("Being [member of a political party]", "Being a member of my political party")
            p["flags"] = "Party identity paraphrase of published placeholder"
        if q == "re100_by_2035_us":
            fragment = (
                "hold the following opinions? Requiring electric utilities to produce 100% "
                "of their electricity from renewable energy sources by the year 2035."
            )
            assert fragment in t
            t = t.replace(
                fragment,
                "support requiring electric utilities to produce 100% "
                "of their electricity from renewable energy sources by 2035?",
            )
        if q == "perceived_share_cc":
            before = t.split("would choose this response about climate change?")[0]
            assert before != t
            t = (
                before
                + "would choose “"
                + r["response_option"]
                + "” when asked the following question?"
                + ('"' if k != "plain" else "")
                + "\n\nIn general, which of the following statements, if any, "
                "best describes your view on climate change?\n"
                + choices(geiger[r["country"]])
                + "\n\n"
                + REPLY
            )
        if q == "perceived_inflation_12m" and 'Please choose "up"' in r["question"]:
            if k in ("people", "memory"):
                t = (
                    t.split("\n\n")[0]
                    + '\n\n"By what percentage do you think prices have changed compared with one year ago?"'
                )
            else:
                t = t.split("\n\n")[0]
            t += (
                "\n\nUse a positive number for an increase, a negative number for a decrease, "
                "and zero for no change. Reply with one number in percent and nothing else."
            )
        p[k] = t


def allocations(group):
    first = group[0]
    ethnic = first["question_id"].startswith("uk_ethnic")
    names = [p["question"].rsplit("[", 1)[1].rstrip("]") for p in group]
    assert len(set(names)) == len(names) == (5 if ethnic else 4)
    fact = (
        "In 2021, what percentage of the UK population identified with each of the following ethnic categories?"
        if ethnic
        else "Of all people who immigrated to the UK in the year ending June 2025, what percentage belonged to each of the following groups?"
    )
    question = first["question"].rsplit("[", 1)[0].strip()
    suffix = (
        "\n"
        + choices(names)
        + "\n\nAllocate 100% across these categories. Reply with a JSON array of "
        + str(len(names))
        + " numbers in the order shown, summing to 100, and nothing else."
    )
    for p in group:
        p["plain"] = fact + suffix
        p["official"] = "According to official sources, " + fact[0].lower() + fact[1:] + suffix
        for k in ["memory", "people"]:
            lead = (
                p[k].split("\n\n")[0].replace("the mean response", "the mean response for each category")
            )
            p[k] = lead + '\n\n"' + question + '"' + suffix
        assert not p["predict"]


def build():
    OUT.mkdir(exist_ok=True)
    climate = inventory()
    old = read(ROOT / "results/v4/rerun/prompts.csv")
    records = read(DATA / "v4.1.csv")
    original = read(DATA / "v4.csv")
    assert len(old) == len(original) == 3086 and len(records) == 4014
    geiger = defaultdict(list)
    for r in records:
        if r["question_id"] == "perceived_share_cc":
            geiger[r["country"]].append(r["response_option"])
    assert all(len(set(opts)) == 5 for opts in geiger.values())
    groups = defaultdict(list)
    prompts = []
    for i, (p, r) in enumerate(zip(old, original), 1):
        assert p["record"] == str(i) and p["question_id"] == r["question_id"]
        if r["derived_group"] == "yes":
            continue
        expected = dict(r)
        if study_reference(r["survey_id"], r):
            expected["fieldwork_match"] = "study_reported"
        assert all(
            records[len(prompts)][k] == v
            for k, v in expected.items()
            if k not in ("unique_questions", "example_question")
        ), i
        p = p.copy()
        if r["output_data_type"] == "Percentage allocation":
            groups[(p["question_id"].split("_")[0], r["unit_id"])].append(p)
        revise(p, r, geiger)
        if p["question_id"] == "tertiary_education_born_abroad":
            for k in PROMPTS:
                p[k] = p[k].replace(
                    "working-age people born outside Ireland",
                    "working-age people living in Ireland who were born outside Ireland",
                )
        for k in PROMPTS:
            p[k] = model_wording(p, k)
        if p["record"] == BAND_RECORD:
            add_band_prediction(p)
        prompts.append(p)
    assert len(groups) == 14
    for group in groups.values():
        allocations(group)
    for i, r in enumerate(records[len(prompts) :], len(old) + 1):
        p = {k: r.get(k, "") for k in old[0]}
        p.update(
            record=str(i),
            human_pct=r["human_response_pct"],
            fact_key=r["fieldwork_answer"],
            scale="100",
            **climate[r["question_id"], r["place_id"]],
        )
        prompts.append(p)
    assert len(set(p["question_id"] for p in prompts)) == 267
    write(OUT / "prompts.csv", prompts)
    joint = {p["record"]: [item["record"] for item in g] for g in groups.values() for p in g}
    tasks, electricity, ireland = [], [], []
    for p in prompts:
        i = int(p["record"])
        ids = joint.get(str(i), [str(i)])
        if ids[0] != str(i):
            continue
        for k in PROMPTS:
            if not p[k] or (i <= len(old) and p[k] == model_wording(old[i - 1], k)):
                continue
            if p["record"] == BAND_RECORD and k == "predict":
                continue
            batch = electricity if p["question_id"] == "re100_by_2035_us" else tasks
            if p["question_id"] == "tertiary_education_born_abroad":
                batch = ireland
            batch.append(dict(records=ids, prompt=k, text=p[k]))
    assert [t["prompt"] for t in ireland] == ["plain", "official", "memory", "people"]
    (OUT / "ireland").mkdir(exist_ok=True)
    (OUT / "ireland/tasks.json").write_text(json.dumps(ireland, ensure_ascii=False, indent=1) + "\n")
    assert Counter(t["prompt"] for t in electricity) == dict(plain=55, memory=55, people=55)
    (OUT / "electricity").mkdir(exist_ok=True)
    (OUT / "electricity/tasks.json").write_text(
        json.dumps(electricity, ensure_ascii=False, indent=1) + "\n"
    )
    assert sum(CENSUS in t["text"] for t in tasks) == 10
    assert sum(DEFINITION in t["text"] for t in tasks) == 54
    assert all("[member of a political party]" not in t["text"] for t in tasks)
    assert len(tasks) == 939 * 3 + 14 * 4 + 10 + 54 + 9 + 165 + 4
    print(len(tasks), Counter(t["prompt"] for t in tasks))
    (OUT / "tasks.json").write_text(json.dumps(tasks, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    build()
