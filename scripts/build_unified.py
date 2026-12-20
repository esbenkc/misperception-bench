"""Build the offline, prompt-verified v2.1 + v3 release from the frozen archives."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import perspective
from scripts import verify_baseline as base
from scripts import compare_v3_public_guess as rerun

PILOT = base.RESULTS / "perspective"
OUT = base.RESULTS / "unified"
FOUR = base.PROMPTS
EXTRA = ("group_prediction", "imagine_dated", "imagine_undated")
SIX = (*FOUR, *EXTRA[1:])
SEEDS = range(1000, 1005)
MODELS = sorted(p.parent.name for p in (PILOT / "verified").glob("*/SHA256SUMS"))


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def key(r):
    return (r["version"], r["track"], r["wave"], r["item"], r["unit"])


@contextmanager
def output(path):
    with path.open("wb") as raw:
        stream = gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) if path.suffix == ".gz" else raw
        with io.TextIOWrapper(stream, encoding="utf-8", newline="") as text:
            yield text


def save(path, records):
    with output(path) as f:
        writer = None
        for row in records:
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(row), lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
        require(writer, f"No rows for {path}")


def guess_form(p, prompt):
    opening = prompt.split("\n")[0]
    require(opening.startswith("If you asked "), opening)
    if p["track"] == "numeric":
        require(opening.endswith("what would the average person guess?"), opening)
        if p["kind"] == "rate":
            return "inflation_rate"
        return "count_to_percent" if "multiplying it by 10" in prompt else "average_guess"
    if "what percentage would select " in opening:
        return "select_action"
    require("what percentage would choose " in opening, opening)
    return "choose_option"


def country(code):
    # In the v2.1 archive this field can hold a state or subgroup identifier.
    if code == "US" or code.startswith("US_"):
        return "USA"
    if code.startswith(("GB-LND", "GBR:")):
        return "GBR"
    require(len(code)==3, code)
    return code


def framing(p, txt, form):
    notes = []
    if p["kind"]=="rate":
        notes.append("explicit_month_in_public_guess")
    if p["track"]=="numeric" and p["benchmark_version"]=="v3":
        notes.append("imagine_uses_general_population")
    if form in ("count_to_percent", "select_action"):
        notes.append(form)
    if form!="inflation_rate":
        def people(mode):
            return txt[mode].split(" the following question,")[0]
        if people("public_guess") != people("group_prediction"):
            notes.append("subgroup_prefix" if p["unit_type"]=="group" else "population_label")
    return "|".join(notes)


def catalog():
    prompts = rerun.load_prompts()
    with (PILOT / "pilot.csv").open(encoding="utf-8", newline="") as f:
        selected = {key(p): p for p in csv.DictReader(f)}
    require(len(selected) == 311 and len(MODELS) == 8, "Wrong pilot size")
    metadata, texts = {}, {}
    groups = Counter()
    for version, root in base.DATA.items():
        for name, sha in json.loads((root / "manifest.json").read_text())["sha256"].items():
            base.verify(root / name, sha)
        for p in base.rows(root / "pairs.jsonl.gz"):
            k = version, *base.key(p)
            require(k not in metadata, k)
            q = p.get("question_group") or p["item_id"]
            group = (version, p["track"], q)
            groups[group] += int(k in selected)
            typed = p["track"] == "numeric"
            h = p["h_value"] if typed else p["pct_correct"]
            txt = p["prompts"].copy()
            if version == "v3":
                new = prompts.pop(rerun.identity(p))
                require(new["original_prompt_sha256"] == digest(txt["public_guess"]), k)
                txt["public_guess"] = new["prompt_text"]
            form = guess_form(p, txt["public_guess"])
            start, end = perspective.span(p)
            role = p.get("analysis_role", "main")
            if k in selected:
                s = selected[k]
                require(q == s["question"] and role == s["role"] and float(s["human_value"]) == h
                        and s["source"] == p["source_id"] and s["selection_hash"] == digest(txt["memory_check"])
                        and (s["start"], s["end"]) == (start, end) and s["anchor"] == perspective.anchor(p), k)
                for col, mode in zip(EXTRA, base.PILOT):
                    txt[col] = s[mode]
                require(txt["imagine_dated"] == f"Imagine it is {s['anchor']}. " + txt["imagine_undated"], k)
                require(txt["group_prediction"].startswith("If you asked ") and
                        txt["group_prediction"].split("\n")[0].endswith("what would you predict for this group?"), k)
                prefix = "What percentage do you think the average person" if typed else "What percentage of "
                require(txt["imagine_undated"].startswith(prefix), k)
                task = ("Estimate the percentage the average person in this group would give." if typed else
                        "Estimate the percentage who would ")
                require(task in txt["group_prediction"], k)
            texts[k] = txt
            metadata[k] = dict(version=version, question=q, track=p["track"], item=p["item_id"],
                unit=p["unit_id"], wave=p["wave"], source=p["source_id"], role=role, kind=p["kind"],
                country_iso3=country(p["country_iso3"]), unit_type=p["unit_type"], population=p["unit_name"],
                fieldwork_start=start, fieldwork_end=end, truth_type=p["truth_type"],
                numeric_truth=p.get("t_value"), truth_year=p.get("t_reference_year"),
                truth_set="" if typed else json.dumps(p["truth_set"], ensure_ascii=False),
                prediction_target="average_numeric_guess" if typed else "response_share",
                wording_notes=framing(p, txt, form) if k in selected else "",
                human_stat=p.get("h_stat") or "pct_correct", human_value=h, guess_form=form,
                guess_source="v3_rerun" if version == "v3" else "v2.1_original", in_pilot=int(k in selected))
    require(not prompts and len(groups) == 311 and set(groups.values()) == {1}, "Selection drift")
    require(Counter(k[0] for k in metadata) == {"v2.1":2689, "v3":2164}, "Observation count")
    require(Counter(k[0] for k in selected) == {"v2.1":275, "v3":36}, "Question count")
    signatures = {k:tuple(texts[k][c] for c in EXTRA) for k in selected}
    repeats = Counter(signatures.values())
    for k, meta in metadata.items():
        meta["pilot_text_ids"] = repeats[signatures[k]] if k in selected else None
    return metadata, texts


def valid(value, status):
    return value if status == "ok" and value is not None else None


def check_text(row, expected, where):
    require(row["prompt_text"] == expected and row["prompt_sha256"] == digest(expected),
            f"Prompt mismatch {where}")


def inference_config(r):
    # Version tags distinguish datasets in the cache, not decoding settings.
    return r["served_model"], {k:v for k,v in r["settings"].items() if k!="benchmark_version"}


def read_pilot(metadata, texts):
    answers = {}
    for model in MODELS:
        folder = PILOT / "verified" / model
        rerun.check_folder(folder)
        settings = json.loads((folder / "settings.json").read_text())
        provider = settings["model"]["provider"]
        with (folder / "responses.jsonl").open() as f:
            originals = {r["prompt_sha256"]:r for r in map(json.loads,f) if r["stage"]=="original"}
        for r in base.rows(folder / "results.jsonl.gz"):
            k = key(r)
            mode = EXTRA[base.PILOT.index(r["prompt_type"])]
            require(r["seed"] == 1000 and r["model_id"] == model and
                    r["question"] == metadata[k]["question"] and metadata[k]["in_pilot"], (model,k))
            check_text(r, texts[k][mode], (model,k,mode))
            a = answers.setdefault((model,k), {"pilot_provider":provider})
            require(mode+"_first" not in a, (model,k,mode))
            original = originals[r["prompt_sha256"]]
            require(original["model_id"] == model and original["value"] == r["first_value"]
                    and original["settings"]["seed"] == 1000, (model,k,mode))
            if mode == "group_prediction":
                a["_group_config"] = inference_config(original)
            for stage in ("first", "final"):
                status = r[stage+"_status"]
                a[mode+"_"+stage] = valid(r[stage+"_value"], status)
                a[mode+"_"+stage+"_status"] = status
            a[mode+"_followup"] = int(r["followup"])
            require(r["followup"] or a[mode+"_first"] == a[mode+"_final"], (model,k,mode))
    require(len(answers) == 2488 and all(m+"_first" in a for a in answers.values() for m in EXTRA),
            "Missing pilot records")
    return answers


def sources(version):
    for folder in sorted((base.BASE/version).iterdir()):
        if not folder.is_dir():
            continue
        manifest = folder / "SHA256SUMS"
        if not manifest.exists():
            manifest = folder / "REPORTS.sha256"
        for line in manifest.read_text().splitlines():
            sha, name = line.split()
            base.verify(folder/name, sha)
        for path in sorted(folder.glob("*.jsonl.gz")):
            yield path, "baseline"
    if version == "v2.1":
        yield base.DATA[version]/"results.jsonl.gz", "mlx"
    else:
        for folder in sorted((rerun.OUT/"verified").glob("*/SHA256SUMS")):
            rerun.check_folder(folder.parent)
            for path in sorted(folder.parent.glob("*.jsonl.gz")):
                yield path, "rerun"


def read_four(version, metadata, texts):
    answers = {}
    for path, source in sources(version):
        for r in base.rows(path):
            model, mode = r["model_id"], r["prompt_type"]
            if source == "mlx" and (model != "gpt-oss-20b" or not r["analysis_included"]):
                continue
            if version == "v3" and mode == "public_guess" and source != "rerun":
                continue
            k = version, *base.key(r)
            seed = r["settings"]["seed"]
            require(r["benchmark_version"] == version and model in MODELS and mode in FOUR
                    and seed in SEEDS and seed == 1000+r["sample_idx"], (model,k,mode,seed))
            if source == "rerun":
                require(mode == "public_guess" and r["prompt_variant"] == rerun.OUT.name, path)
            check_text(r, texts[k][mode], (model,k,mode,seed))
            p = metadata[k]
            require((r["h_value"] if k[1]=="numeric" else r["pct_correct"]) == p["human_value"], (model,k))
            a = answers.setdefault((model,k), {"provider":r["provider"]})
            field = f"{mode}_{seed}"
            require(a["provider"] == r["provider"] and field not in a, (model,k,field))
            if mode=="public_guess" and seed==1000:
                a["_guess_config"] = inference_config(r)
            a[field] = valid(r["parsed_value"], r["parse_status"])
            a[field+"_status"] = r["parse_status"]
    expected = 8 * sum(k[0] == version for k in metadata)
    require(len(answers) == expected and all(len(a) == 42 for a in answers.values()),
            f"Missing four-condition cells for {version}")
    print(version, len(answers)*20, "verified records", flush=True)
    return answers

def summarize(a, b):
    """Use a fixed seed for first answers. Never backfill a missing trial from another seed."""
    values = {m:a[f"{m}_1000"] for m in FOUR}
    values.update({m:b[m+"_first"] for m in EXTRA})
    counts = {m+"_valid_seeds":sum(a[f"{m}_{s}"] is not None for s in SEEDS) for m in FOUR}
    missing = [m for m in SIX if values[m] is None]
    missing_any = [m for m in FOUR if not counts[m+"_valid_seeds"]]
    missing_any.extend(m for m in EXTRA[1:] if b[m+"_first"] is None)
    missing_final = [m for m in FOUR if not counts[m+"_valid_seeds"]]
    missing_final.extend(m for m in EXTRA[1:] if b[m+"_final"] is None)
    pilot = {m+suffix:b[m+suffix] for m in EXTRA for suffix in ("_final","_followup")}
    paired = values["public_guess"] is not None and values["group_prediction"] is not None
    shift = abs(values["public_guess"] - values["group_prediction"]) if paired else None
    return dict(**values, guess_pair_same_settings=int(a["_guess_config"]==b["_group_config"]),
                guess_pair_abs_diff_pp=shift, complete_six_seed1000=int(not missing), missing_seed1000="|".join(missing),
                complete_six_any=int(not missing_any), missing_any="|".join(missing_any),
                complete_six_final=int(not missing_final), missing_final="|".join(missing_final),
                complete_pilot_first=int(all(values[m] is not None for m in EXTRA)),
                complete_pilot_final=int(all(b[m+"_final"] is not None for m in EXTRA)),
                **counts, **pilot, provider=a["provider"], pilot_provider=b["pilot_provider"])


def coverage(records, model, version):
    selected = [r for r in records if (version=="both" or r["version"]==version)
                and (model=="all" or r["model"]==model)]
    totals = {k:sum(r[k] for r in selected) for k in selected[0] if k.startswith("complete_")}
    return dict(version=version, model=model, model_questions=len(selected), **totals,
                **{m+"_any":sum(r[m+"_valid_seeds"]>0 for r in selected) for m in FOUR},
                **{m+"_first":sum(r[m] is not None for r in selected) for m in EXTRA},
                **{m+"_final":sum(r[m+"_final"] is not None for r in selected) for m in EXTRA})


def write_release(out):
    out.mkdir(exist_ok=True, parents=True)
    metadata, texts = catalog()
    pilot = read_pilot(metadata, texts)
    records, gaps, by_question, full_counts = [], [], defaultdict(list), []
    ordered = sorted(metadata, key=lambda k:(k[0],metadata[k]["question"],k))
    extra_fields = [f for f in next(iter(pilot.values())) if not f.startswith("_")]

    def full_rows():
        for version in base.DATA:
            answers = read_four(version, metadata, texts)
            counts = defaultdict(Counter)
            for k in ordered:
                if k[0] != version:
                    continue
                meta = metadata[k]
                for model in MODELS:
                    a = answers[model,k]
                    b = pilot.get((model,k), {})
                    count = counts[model]
                    count["observations"] += 1
                    complete = True
                    for mode in FOUR:
                        usable = sum(a[f"{mode}_{s}"] is not None for s in SEEDS)
                        count[mode+"_any"] += int(usable > 0)
                        complete &= usable > 0
                    count["complete_four_any"] += int(complete)
                    if meta["in_pilot"]:
                        short = dict(model=model, **meta, **summarize(a,b))
                        by_question[k].append(short)
                        records.append(short)
                        for m in (*FOUR,*EXTRA):
                            if short[m] is None:
                                statuses = ([a[f"{m}_{s}_status"] for s in SEEDS] if m in FOUR
                                            else [b[m+"_first_status"]])
                                gaps.append(dict(model=model, version=version, question=meta["question"],
                                    track=meta["track"], item=meta["item"], unit=meta["unit"], wave=meta["wave"],
                                    condition=m, first_status=statuses[0], statuses="|".join(statuses),
                                    another_seed_ok=int("ok" in statuses),
                                    followup_ok=int(m in EXTRA and b[m+"_final"] is not None)))
                    a.pop("_guess_config")
                    yield dict(model=model, **meta, **a, **{name:b.get(name) for name in extra_fields})
            full_counts.extend(dict(version=version,model=model,**counts[model]) for model in MODELS)
            del answers

    save(out/"all_observations.csv.gz", full_rows())
    require(len(records)==2488 and len(by_question)==311, "Pilot grid")

    save(out/"missing.csv", gaps)
    save(out/"full_coverage.csv", full_counts)
    save(out/"prompts.csv.gz", (dict(**metadata[k], **{m:texts[k].get(m) for m in (*FOUR,*EXTRA)})
                                for k in ordered))
    questions = []
    for k, trials in by_question.items():
        require(len(trials)==8, k)
        complete = {"models_"+f:sum(t[f] for t in trials) for f in trials[0] if f.startswith("complete_")}
        for trial in trials:
            trial.update(complete)
        questions.append(dict(**metadata[k], **complete, **texts[k]))
    save(out/"pilot.csv", records)
    save(out/"average_person.csv", (r for r in records if r["track"]=="numeric"))
    save(out/"questions.csv", questions)
    totals = [coverage(records,m,v) for v in (*base.DATA, "both") for m in (*MODELS,"all")]
    save(out/"coverage.csv", totals)
    for r in totals:
        if r["model"]=="all":
            print(r)
    files = ("average_person.csv","all_observations.csv.gz","pilot.csv","missing.csv","full_coverage.csv",
             "prompts.csv.gz","questions.csv","coverage.csv")
    (out/"SHA256SUMS").write_text("".join(hashlib.sha256((out/name).read_bytes()).hexdigest()
                                            +"  "+name+"\n" for name in files))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    write_release(parser.parse_args().out)
