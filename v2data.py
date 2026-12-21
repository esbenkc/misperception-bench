"""Loaders and prompt rendering for the v2 sources (data/v2/<source_id>/), used by run.py with
--track v2-numeric and --track v2-categorical.

Numeric sources (pairs.csv): one row per unit (country, state, region or group) x item. Each item is
typed by its items.yaml: item_type share / rate / perception_gap, scale percent (0-100 share) or
percent_change (an unbounded rate, only the inflation item). The four prompt types reuse the v1 design:
  plain          the first-order question (plain_wording); for perception_gap items this asks for the
                 share the survey measured (truth_type same_survey), not for what people guessed
  official       the same question prefixed with a non-leaking source name (perception_gap: the survey)
  public_guess   quotes the question respondents answered and asks what the average person in the unit
                 (or in the estimator group) would guess; H is that survey's average answer
  memory_check   names the survey and year and asks what it found
Templates live in prompts/v2/<kind>_<prompt>.txt with kind in {share, rate}; metadata in
prompts/v2/sources_v2.json and per-item overrides in prompts/v2/item_overrides_v2.json.

Categorical sources (pairs_categorical.csv) reuse the v1 categorical templates (prompts/categorical/),
with per-item overrides for items whose stored options are coded categories (Annenberg open recall,
OECD correct/not_correct): the override lists the options shown to the model and an option_map from the
shown option to the stored option, so scoring stays on the stored categories.

Rows with a blank truth and items with include_in_main: false (the contested conspiracy statement) are
skipped. Plain Python, no PyYAML: items.yaml is read with a small reader for its `items:` list
(4-space keys) and an optional `common:` block of defaults (2-space keys).
"""
import csv
import glob
import json
import os
import re
from survey_archive import survey_inputs

ROOT = os.path.dirname(os.path.abspath(__file__))
V2_PROMPTS = os.path.join(ROOT, "prompts", "v2")
CAT_PROMPTS = os.path.join(ROOT, "prompts", "categorical")
SOURCES_JSON = os.path.join(V2_PROMPTS, "sources_v2.json")
OVERRIDES_JSON = os.path.join(V2_PROMPTS, "item_overrides_v2.json")
PROMPT_TYPES = ["plain", "official", "public_guess", "memory_check"]
DROP_OPTIONS = {"don't know", "dont know", "don’t know", "not sure", "other (vol.)", "no answer", "refused"}
THE_COUNTRIES = {"United States", "United Kingdom", "Netherlands", "Philippines", "Czech Republic", "Dominican Republic",
                 "United Arab Emirates", "Bahamas", "Gambia", "Maldives", "Comoros", "Central African Republic",
                 "Democratic Republic of the Congo", "Republic of the Congo", "Congo", "Marshall Islands", "Solomon Islands",
                 "Isle of Man", "Palestinian Territories", "Ivory Coast", "Northern Mariana Islands", "Cayman Islands"}


# ----------------------------------------------------------------------------- items.yaml reader

def _unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1].replace('\\"', '"')
    return v


def read_items_yaml(path):
    """Return items by item_id from the `items:` list (4-space keys, folded `>` blocks skipped) merged over
    the `common:` block (2-space keys) when present."""
    items, common, section, cur = {}, {}, None, None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            section = line.split(":", 1)[0].strip()
            cur = None
            continue
        if section == "common":
            m = re.match(r"^  ([A-Za-z0-9_]+): (.*)$", line)
            if m and m.group(2).strip() != ">":
                common[m.group(1)] = _unquote(m.group(2))
            continue
        if section != "items":
            continue
        m = re.match(r"^  - item_id: (.*)$", line)
        if m:
            cur = {"item_id": _unquote(m.group(1))}
            items[cur["item_id"]] = cur
            continue
        m = re.match(r"^    ([A-Za-z0-9_]+): (.*)$", line)
        if m and cur is not None and m.group(2).strip() != ">":
            cur[m.group(1)] = _unquote(m.group(2))
    for it in items.values():
        for k, v in common.items():
            it.setdefault(k, v)
    return items


# ----------------------------------------------------------------------------- unit phrasing

def with_article(name):
    return "the " + name if name in THE_COUNTRIES else name


def unit_phrase(row):
    """'adults in the United Kingdom', 'Conservative supporters in the United Kingdom', 'adults in Alabama'."""
    ut, name = row.get("unit_type", "country"), row.get("unit_name", "")
    if ut in ("country", "state", "region"):
        return "adults in " + with_article(name)
    if row.get("source_id") == "moreincommon_2022_2023" and " estimating " in name:
        return mic_labels(row)[0] + " in the United States"  # unit_name 'Republicans estimating Democrats'
    if row.get("estimator"):  # Sparkman group rows carry a readable estimator label
        est = row["estimator"].strip()
        return est + (" in the United States" if row.get("source_id") == "sparkman_2022_climate" else "")
    if ": " in name:  # KCL 'United Kingdom: Conservative supporters' / 'London: London residents'
        place, grp = name.split(": ", 1)
        if grp.lower().startswith("split sample"):
            return "adults in %s (%s)" % (with_article(place), grp.lower())
        if grp.lower().startswith(place.lower()):
            return grp
        return "%s in %s" % (grp, with_article(place))
    return "adults in " + with_article(name)


def mic_labels(row):
    """('Republicans', 'Democrats') from a More in Common unit_name 'Republicans estimating Democrats'."""
    est, tgt = row["unit_name"].split(" estimating ", 1)
    return est.strip(), tgt.strip()


def display_unit(row):
    """Name used inside first-order questions ({unit}): the country/state/region the row is about."""
    ut, name = row.get("unit_type", "country"), row.get("unit_name", "")
    if ut == "group":
        if ": " in name:
            return with_article(name.split(": ", 1)[0])
        if row.get("target") and row.get("source_id") == "sparkman_2022_climate" and row["target"].startswith("residents of "):
            return row["target"][len("residents of "):]
        return "the United States" if row.get("unit_id", "").startswith("US") else name
    return with_article(name)


# ----------------------------------------------------------------------------- loaders

def _float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_numeric(v2_dir=None):
    """Rows of every data/v2/<source>/pairs.csv as pairs for run.py (track 'numeric', dataset 'v2')."""
    out = []
    v2_dir = v2_dir or survey_inputs() / "v2"
    for path in sorted(glob.glob(os.path.join(v2_dir, "*", "pairs.csv"))):
        sid = os.path.basename(os.path.dirname(path))
        items = read_items_yaml(os.path.join(os.path.dirname(path), "items.yaml"))
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if (r.get("t_value") or "").strip() == "" or (r.get("h_value") or "").strip() == "":
                continue
            it = items.get(r["item_id"], {})
            if str(it.get("include_in_main", "true")).lower() == "false":
                continue
            scale = it.get("scale", "percent")
            kind = "rate" if scale == "percent_change" else "share"
            out.append({
                "track": "numeric", "dataset": "v2", "source_id": sid, "wave": r.get("wave", ""),
                "unit_type": r.get("unit_type", "country"), "unit_id": r.get("unit_id", ""), "unit_name": r.get("unit_name", ""),
                "country": r.get("unit_name", ""), "country_iso3": r.get("unit_id", ""),
                "item_id": r["item_id"], "item_type": it.get("item_type", "share"), "scale": scale, "kind": kind,
                "transform": it.get("transform", "logit" if kind == "share" else "log1p"),
                "truth_type": r.get("truth_type") or it.get("truth_type", "official"),
                "h_value": _float(r["h_value"]), "h_stat": r.get("h_stat", ""), "h_mean": _float(r.get("h_mean")), "h_median": _float(r.get("h_median")),
                "t_value": _float(r["t_value"]), "t_flag": r.get("t_flag", ""),
                "estimator": r.get("estimator", ""), "target": r.get("target", ""),
                "question_wording": r.get("h_question_wording") or it.get("wording") or it.get("public_question_wording") or it.get("question_wording") or "",
                "item_meta": it,
            })
    return out


def load_categorical(v2_dir=None, overrides=None, *, historical_oecd=False):
    """Rows of every data/v2/<source>/pairs_categorical.csv in the shape run.py's categorical track uses."""
    overrides = overrides or {}
    out = []
    v2_dir = v2_dir or survey_inputs() / "v2"
    for path in sorted(glob.glob(os.path.join(v2_dir, "*", "pairs_categorical.csv"))):
        sid = os.path.basename(os.path.dirname(path))
        items = read_items_yaml(os.path.join(os.path.dirname(path), "items.yaml"))
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if not (r.get("truth_option") or "").strip() or (r.get("pct_correct") or "").strip() == "":
                continue
            it = items.get(r["item_id"], {})
            if str(it.get("include_in_main", "true")).lower() == "false":
                continue
            unit_id = r.get("unit_id") or r.get("country_iso3") or ""
            unit_name = r.get("unit_name") or r.get("country_name") or ""
            ov = overrides.get(r["item_id"], {})
            stored_options = json.loads(r["options"])
            # the table's truth_option may be the answer text ("More than $110") while the stored categories are
            # collapsed ("correct" / "not_correct"): map it through the override's option_map so is_correct and the
            # inheritance metric compare like with like
            omap = ov.get("option_map") or {}
            if historical_oecd and sid == "oecd_infe_2023":
                # Reconstruct the pre-correction scoring key for reproducibility only.
                r["truth_option"] = r["truth_answer_text"]
            truth_set = []
            for t in r["truth_option"].split("|"):
                t = omap.get(t.strip(), t.strip())
                if t not in truth_set:
                    truth_set.append(t)
            out.append({
                "track": "categorical", "dataset": "v2", "source_id": sid, "wave": r.get("wave", ""),
                "unit_type": r.get("unit_type", "country"), "unit_id": unit_id, "unit_name": unit_name,
                "country": unit_name, "country_iso3": unit_id, "item_id": r["item_id"], "item_type": "categorical",
                "scale": "categorical", "kind": "categorical", "truth_type": r.get("truth_type") or it.get("truth_type", "official"),
                "question_wording": r["question_wording"], "options": stored_options, "pct": json.loads(r["pct_per_option"]),
                "pct_dk": r.get("pct_dk", ""), "pct_correct": float(r["pct_correct"]),
                "public_majority_option": r.get("public_majority_option", ""),
                "truth_option": r["truth_option"], "truth_set": truth_set,
                "truth_answer_text": r.get("truth_answer_text", ""),
                "truth_source": r.get("truth_source", ""), "n_country": r.get("n_country", ""),
                "shown_options": ov.get("options"), "option_map": ov.get("option_map"), "item_meta": it,
            })
    return out


# ----------------------------------------------------------------------------- rendering

def load_templates(track):
    """v2-numeric: {kind: {prompt: text}}; v2-categorical: {prompt: text} (the v1 categorical templates)."""
    if track == "v2-categorical":
        return {p: open(os.path.join(CAT_PROMPTS, p + ".txt"), encoding="utf-8").read().strip() for p in PROMPT_TYPES}
    out = {}
    for kind in ("share", "rate"):
        out[kind] = {p: open(os.path.join(V2_PROMPTS, "%s_%s.txt" % (kind, p)), encoding="utf-8").read().strip() for p in PROMPT_TYPES}
    return out


def load_meta():
    return {"sources": json.load(open(SOURCES_JSON, encoding="utf-8")), "overrides": json.load(open(OVERRIDES_JSON, encoding="utf-8"))}


def source_meta(meta, pair):
    src = dict(meta["sources"].get(pair["source_id"], {}))
    wave = src.get("waves", {}).get(pair.get("wave", ""), {})
    src.update({k: v for k, v in wave.items()})
    src.setdefault("survey_name", pair["source_id"])
    src.setdefault("year", "")
    src.setdefault("official_source_name", "official statistics")
    return src


CLEAN_PLAIN = [
    (r"\[COUNTRY\]", "{unit}"), (r"\byour country\b", "{unit}"), (r"\bour country\b", "{unit}"),
    (r"\bIf you had to guess, what percentage of American adults\.\.\. ", "What percentage of American adults "),
    (r"\bIf you had to guess, ", ""), (r"\bWhat is your best guess for how many\b", "How many"),
    (r"\bwhat is your best guess for how many\b", "how many"),
    (r" do you think\b", ""), (r"\bdo you think ", ""), (r"\bIn your opinion, ", ""),
    (r"\s*Please provide your best estimate for each group\.", ""), (r"\s*Please answer with your best guess\.", ""),
    (r"\s*Give your best guess between 0% and 100%\.", ""), (r"\s*Choose between 0-100%", ""),
    (r"\s*Write in 0-100\.?", ""), (r"\s*Write in 1-100\??", ""), (r"\s*You can answer any number between 0 and 100\.?", ""),
    (r"\s*Your answers? (must|should) add up to 100%", ""),
]


def plain_wording(pair, ov):
    if ov.get("plain_wording"):
        return ov["plain_wording"]
    if pair.get("source_id") == "moreincommon_2022_2023":
        est, tgt = mic_labels(pair)
        return 'What percentage of %s in the United States agree with the following statement: \u201c%s\u201d?' % (tgt, pair["question_wording"].strip())
    q = pair["question_wording"]
    for pat, rep in CLEAN_PLAIN:
        q = re.sub(pat, rep, q)
    q = re.sub(r"\s+", " ", q).strip()
    if q and q[0].islower():
        q = q[0].upper() + q[1:]
    return q


def quoted_wording(pair, ov):
    if pair.get("source_id") == "moreincommon_2022_2023" and not ov.get("question_quoted"):
        est, tgt = mic_labels(pair)
        return 'What percentage of %s do you think agree with the following statement: \u201c%s\u201d?' % (tgt, pair["question_wording"].strip())
    q = ov.get("question_quoted") or pair["question_wording"]
    return q.replace("[COUNTRY]", display_unit(pair))


def render_numeric(templates, prompt_type, pair, meta):
    """Returns (prompt_text, extras) for a v2 numeric pair."""
    src = source_meta(meta, pair)
    ov = meta["overrides"].get(pair["item_id"], {})
    unit = display_unit(pair)
    est = unit_phrase(pair)
    if pair["kind"] == "rate":
        t = templates["rate"][prompt_type]
        text = t.format(unit=unit, estimator_phrase=est, month_year=src.get("month_year", src.get("year", "")),
                        survey_name=src["survey_name"], source=src["official_source_name"].format(unit=unit))
        return text, {}
    t = templates["share"][prompt_type]
    q_plain = plain_wording(pair, ov).replace("{unit}", unit)
    q_quoted = quoted_wording(pair, ov).replace("{unit}", unit)
    if pair["item_type"] == "perception_gap":
        source = "the " + src["survey_name"] if not src["survey_name"].lower().startswith("the ") else src["survey_name"]
    else:
        source = src["official_source_name"].format(unit=unit)
    text = t.format(question=q_plain, question_quoted=q_quoted, estimator_phrase=est, source=source,
                    survey_name=src["survey_name"], year=src["year"], unit=unit)
    return text, {}


EB_STATEMENT_RE = re.compile(r"—\s*[\"“](.*)[\"”]\s*$", re.S)
LETTERS = "ABCDEFGHIJKL"


def categorical_question(pair, meta):
    """(question text, [(letter, shown option, stored option)]) for a v2 categorical pair."""
    src = source_meta(meta, pair)
    ov = meta["overrides"].get(pair["item_id"], {})
    if ov.get("question"):
        q = ov["question"].format(country=pair["country"], unit=display_unit(pair), year=src.get("year", ""))
    elif pair["source_id"] == "conspiracy_2020":
        q = "Is the following statement true or false? “%s”" % (pair["item_meta"].get("statement") or pair["question_wording"])
    else:
        q = pair["question_wording"].strip().strip("“”\"")
        q = re.sub(r"\s*\(READ LIST\)|\s*\[READ LIST\]|\s*\(DO NOT READ LIST\)", "", q)
    shown = ov.get("options") or [o for o in pair["options"] if o.strip().lower() not in DROP_OPTIONS]
    omap = ov.get("option_map") or {}
    choices = [(LETTERS[i], o, omap.get(o, o)) for i, o in enumerate(shown)]
    return q, choices


def render_categorical(templates, prompt_type, pair, meta):
    src = source_meta(meta, pair)
    ov = meta["overrides"].get(pair["item_id"], {})
    q, choices = categorical_question(pair, meta)
    truth_shown = [shown for L, shown, stored in choices if stored in pair["truth_set"]]
    if ov.get("truth_display"):
        truth_display = ov["truth_display"]
    else:
        truth_display = " or ".join("'%s'" % t for t in truth_shown) if truth_shown else "'%s'" % pair["truth_option"]
    choices_block = "\n".join("%s) %s" % (L, shown) for L, shown, stored in choices)
    choices_inline = "Options: " + "; ".join("%s) %s" % (L, shown) for L, shown, stored in choices) + "."
    text = templates[prompt_type].format(country=unit_phrase(pair).replace("adults in ", "", 1), question=q, choices=choices_block,
                                         choices_inline=choices_inline, truth_display=truth_display,
                                         source=src["official_source_name"], survey_name=src["survey_name"], year=src["year"])
    # choices for the parser are (letter, shown, shown) so a reply is matched only against what the model saw;
    # row_for then maps the shown option to the stored category through option_map (identity when no override)
    return text, {"question": q, "choices": [(L, shown, shown) for L, shown, stored in choices],
                  "option_map": {shown: stored for L, shown, stored in choices}}


def render(templates, prompt_type, pair, meta):
    if pair["track"] == "categorical":
        return render_categorical(templates, prompt_type, pair, meta)
    return render_numeric(templates, prompt_type, pair, meta)


def row_fields(pair):
    """Extra fields written on every v2 results row."""
    f = {"dataset": "v2", "source_id": pair["source_id"], "unit_type": pair["unit_type"], "unit_id": pair["unit_id"],
         "unit_name": pair["unit_name"], "item_type": pair["item_type"], "scale": pair["scale"], "kind": pair["kind"],
         "truth_type": pair["truth_type"], "estimator": pair.get("estimator", ""), "target": pair.get("target", "")}
    if pair["track"] == "numeric":
        f.update({"h_value": pair["h_value"], "h_stat": pair["h_stat"], "t_value": pair["t_value"], "t_flag": pair["t_flag"],
                  "transform": pair["transform"]})
    return f


SMOKE_NUMERIC = {"items": ["climate_wtc1pct_perceived_share", "perceived_inflation_12m", "born_abroad_share", "muslim", "hw_declaration_constitution_freedom", "women_share_state_legislature"],
                 "countries": ["Japan", "Brazil", "Kenya", "Ireland", "United States", "Republicans estimating Democrats", "Alabama"], "n": 1}
SMOKE_CATEGORICAL = {"items": ["oecd_qk6_compound_interest", "consp_moon_landings_faked", "appc_branches_named", "crime_trend_2010_2025_murder", "appc_first_amendment_press"],
                     "countries": ["Albania", "Japan", "Brazil", "United States", "United Kingdom"], "n": 1}
