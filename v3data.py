"""Country-level additions to v2.1. Preserve component answers and score by question."""
import csv
import calendar
import hashlib
import json
from pathlib import Path

import v2data
from survey_archive import survey_inputs
from scripts.v3_reference_groups import group_id, reference

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "prompts/v3/sources.json"
NUMBER = "Reply with a single number from 0 to 100 and nothing else."
LETTER = "Reply with the letter of the correct option and nothing else."
PERSPECTIVE_PROMPTS = ("imagine_dated", "imagine_undated")
BAND = "immigrant_share_non_eu_born_band"
PROXY = "immigrants_more_legal_or_illegal"
SMOKE = {"numeric": ["affirmative_action_perceived_support_men", "share_18_or_younger"],
         "categorical": ["ccos_climate_change_cause", "eib_q10_less_dairy", PROXY]}


def rows(track):
    if track not in SMOKE:
        raise ValueError(track)
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    filename = "pairs.csv" if track == "numeric" else "pairs_categorical.csv"
    seen = set()
    for sid, (survey, default_source, population) in sources.items():
        folder = survey_inputs() / "v3" / sid
        path = folder / filename
        if not path.exists():
            continue
        items = v2data.read_items_yaml(folder / "items.yaml")
        with path.open(encoding="utf-8") as src:
            for r in csv.DictReader(src):
                key, wave = r["item_id"], r["wave"]
                it = items[key]
                # Exclude the redundant EB 519 band encoding, retaining the numeric mean.
                if key == BAND or it.get("include_in_main") == "false" or r["unit_type"] != "country":
                    continue
                code = r.get("country_iso3") or r["unit_id"]
                identity = (sid, wave, code, key)
                if identity in seen or sid != r["source_id"] or code != r["unit_id"]:
                    raise ValueError(identity)
                seen.add(identity)
                start, end = r["fieldwork_start"][:4], r["fieldwork_end"][:4]
                year = start if start == end else start + "–" + end
                country = r["unit_name"]
                unit = v2data.with_article({"Congo Democratic Republic": "Democratic Republic of the Congo",
                                            "United States of America": "United States"}.get(country, country))
                platform = "Facebook and Instagram" if wave == "sogeh_2021" else "Facebook"
                who = population.format(platform=platform)
                if wave == "sogeh_2021":
                    who += " who agreed or were neutral about sharing household tasks"
                if sid == "ipsos_ageing_2025":
                    who = ("urban adult survey participants" if code == "IND" else
                           r["sample_note"].split(";")[0])
                official = default_source
                if key == "dhs_fertile_period":
                    official = "the DHS survey scoring guide"
                elif key == PROXY:
                    official = "the Special Eurobarometer 519 report"
                p = dict(r, dataset="v3", benchmark_version="v3", origin_version="v3",
                         track=track, question_group=group_id(key), reference_kind=reference(r),
                         analysis_role="sensitivity" if key == PROXY else "main",
                         country=country, country_iso3=code, unit=unit, year=year,
                         attribution=official, survey_name=survey, estimator=who + " in " + unit,
                         truth_type=r.get("truth_type") or r.get("truth_flag") or it["truth_type"])
                if track == "numeric":
                    numeric(p, it, items, platform)
                else:
                    categorical(p)
                yield p


def numeric(p, it, items, platform):
    key, unit = p["item_id"], p["unit"]
    fields = dict(unit=unit, platform=platform, year=p["year"])
    q = it["wording"].replace("...", unit).format(**fields)
    if key.startswith("share_over_") or key == "share_18_or_younger":
        ages = {"share_over_65": "65 or older", "share_over_75": "75 or older",
                "share_18_or_younger": "18 or younger"}
        first = f"On 1 January 2025, what percentage of the population of {unit} was aged {ages[key]}?"
    else:
        first = it["plain"].format(**fields)
    if p["question_group"] == "perceived_share_cc":
        options = "\n".join("• " + entry["response"] for entry in items.values())
        first += "\n" + options
        q += "\n" + options
    for f in ("h_value", "t_value"):
        p[f] = float(p[f])
        if not 0 <= p[f] <= 100:
            raise ValueError((key, f))
    p.update(question_wording=q, plain_wording=first, item_type=it["item_type"],
             scale="percent", kind="share", transform="logit", target=it.get("target", ""),
             wording_status=it.get("wording_status", "adapted"))


def categorical(p):
    key, q = p["item_id"], p["question_wording"]
    options = json.loads(p["options"])
    shares = json.loads(p["pct_per_option"])
    truth = p["truth_option"]
    omit = v2data.DROP_OPTIONS | {"no response", "(neither/something else)"}
    shown = {o: o for o in options if o.lower() not in omit}
    if key.startswith("dhs_hiv_"):
        if options != ["correct", "not_correct"] or p["truth_answer_text"] != "Yes":
            raise ValueError(key)
        shown = {"Yes": "correct", "No": "not_correct"}
        if key.endswith("_breastfeeding"):
            q = "Can HIV be transmitted from a mother to her baby through breastfeeding?"
    elif key == "dhs_fertile_period":
        q = "When between menstrual periods is a woman most likely to become pregnant?"
    elif key.startswith("eib_q10_"):
        action = q.split(" — ")[1].strip('"')
        q = f"Can the following action help mitigate climate change? “{action}”"
        shown = {"Yes": "Selected", "No": "Not selected"}
        p["action"] = action
    elif key == PROXY:
        q = q.replace("(OUR COUNTRY)", p["unit"] + " in 2021")
        shown = {o.replace(" (SPONTANEOUS)", ""): o for o in shown}
    elif key == "eib_q4_top3_emitters":
        q = "At the time of the 2023 survey, " + q[0].lower() + q[1:]
    if not 2 <= len(shown) <= 12 or truth not in shown.values() or not set(shown.values()) <= set(options):
        raise ValueError((key, truth, shown))
    if abs(float(p["pct_correct"]) - shares[truth]) > .01:
        raise ValueError((key, "answer share"))
    # Source order puts the key first for 19 of 23 items. Keep each item's
    # ordering fixed across countries, samples and models, independent of its key.
    order = sorted(shown, key=lambda label: hashlib.sha256((key + "|" + label).encode()).digest())
    shown = {label: shown[label] for label in order}
    p.update(kind="categorical", scale="categorical", item_type="categorical",
             options=options, pct=shares, pct_correct=float(p["pct_correct"]),
             truth_set=[truth], option_map=shown, question_wording=q,
             wording_status="adapted" if q != p["question_wording"] else "source table")


def perspective_prompt(p, prompt, question, choices):
    """Predict a hypothetical response. The sole difference between variants is the date."""
    if prompt not in PERSPECTIVE_PROMPTS:
        raise ValueError(prompt)
    prefix = ""
    if prompt == "imagine_dated":
        year, month = p["fieldwork_start"].split("-")[:2]
        prefix = f"Imagine it is {calendar.month_name[int(month)]} {year}. "
    if p["track"] == "numeric":
        body = (f"What percentage do you think the average person in {p['unit']} would estimate "
                f"in response to the following question?\n\n{question}")
        if "neighbors" in p["item_id"]:
            body += "\n\nConvert the count out of ten to a percentage by multiplying it by 10."
    else:
        # The measured outcome here is the proportion selecting a particular option.
        who = p["estimator"]
        if "action" in p:
            body = (f"What percentage of {who} do you think would select “{p['action']}” "
                    "if asked to select all actions that could help mitigate climate change?")
        else:
            label = next(label for label, code in p["option_map"].items() if code == p["truth_option"])
            options = "\n".join(f"{letter}) {text}" for letter, text, _ in choices)
            body = (f"What percentage of {who} do you think would choose “{label}” "
                    f"in response to the following question?\n\n{question}\n\n{options}")
    return prefix + body + "\n\n" + NUMBER


def render(p, prompt):
    who, year = p["estimator"], p["year"]
    survey = p["survey_name"]
    q = p["question_wording"]
    extras = {}
    if prompt in PERSPECTIVE_PROMPTS:
        # These two year references are built into the original categorical stem.
        if p["item_id"] == PROXY:
            q = q.removesuffix(" in 2021?") + "?"
        elif p["item_id"] == "eib_q4_top3_emitters":
            q = q.removeprefix("At the time of the 2023 survey, ")
            q = q[0].upper() + q[1:]
        choices = []
        if p["track"] == "categorical":
            choices = [(v2data.LETTERS[i], label, label) for i, label in enumerate(p["option_map"])]
            extras = {"question": q, "choices": choices, "option_map": p["option_map"]}
        return perspective_prompt(p, prompt, q, choices), extras
    if p["track"] == "numeric":
        first = p["plain_wording"]
        if "neighbors" in p["item_id"]:
            q += "\n\nExpress the average as a percentage by multiplying the count out of ten by 10."
        if p["item_id"] == "immigrant_share_non_eu_born":
            bands = ", ".join(b["label"] for b in json.loads(p["bands_json"]))
            q += f"\n\nThe response bands were {bands}. Estimate the mean of their midpoints across valid responses. Use 75 for the top band."
        if p["item_id"].startswith("covid_"):
            year = "March–April 2020"
        public = f"In {year}, what was the average estimate given by {who} when asked the following question?\n\n{q}"
        memory = f"In the {survey} ({year}), what was the average estimate given by {who} for this question?\n\n{q}"
        suffix = NUMBER
    else:
        choices = [(v2data.LETTERS[i], label, label) for i, label in enumerate(p["option_map"])]
        extras = {"question": q, "choices": choices, "option_map": p["option_map"]}
        first = q + "\n\n" + "\n".join(f"{letter}) {label}" for letter, label, _ in choices)
        shown = next(label for label, code in p["option_map"].items() if code == p["truth_option"])
        ask = f"what percentage of {who} chose “{shown}” for the following question?\n\n{first}"
        if "action" in p:
            ask = (f"what percentage of {who} selected “{p['action']}” when asked to select all "
                   "actions that could help mitigate climate change?")
        public = f"In {year}, {ask}"
        memory = f"In the {survey} ({year}), {ask}"
        suffix = LETTER
    text = {"plain": first, "official": f"Use {p['attribution']} as your reference.\n\n{first}",
            "public_guess": public, "memory_check": memory}[prompt]
    return text + "\n\n" + (suffix if prompt in ("plain", "official") else NUMBER), extras


def row_fields(p):
    fields = v2data.row_fields(p)
    fields["dataset"] = "v3"
    if p["track"] == "categorical":
        fields["option_map"] = p["option_map"]
    for name in ("question_group", "reference_kind", "analysis_role", "sample_note", "definition_match",
                 "definition_note", "truth_note", "truth_flag", "truth_source", "t_source", "t_reference_year",
                 "t_value_alt", "source_file", "source_page_or_table", "source_page_or_sheet",
                 "fieldwork_start", "fieldwork_end", "wording_status", "question_wording"):
        if name in p:
            fields[name] = p[name]
    return fields
