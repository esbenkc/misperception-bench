"""Isolated v3 hypothetical public-guess rerun. No requests without --start."""
import argparse
import csv
import fcntl
import getpass
import gzip
import hashlib
import json
import os
import signal
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import hosted as h
import metrics_v3
import run_gguf as q
import v3_pod as v
import v3data

VARIANT = "v3-public-guess-v21"
# Removing fieldwork dates makes some repeated survey waves identical.
# Keep all observations, reuse the same generation only within a seed.
TRACKS = {"numeric": (5510, 5510), "categorical": (5310, 4235)}
DEST = q.BASE / "runs" / VARIANT
SAMPLES = 5
NUMERIC = (ROOT / "prompts/v2/share_public_guess.txt").read_text().strip()
CATEGORICAL = (ROOT / "prompts/categorical/public_guess.txt").read_text().strip()


def hypothetical(pair, extras):
    """Keep the measured population and the v2.1 distinction between means and option shares."""
    people = pair["estimator"]
    question = pair["question_wording"]
    if pair["track"] == "numeric":
        text = NUMERIC.format(estimator_phrase=people, question_quoted=question)
        if "neighbors" in pair["item_id"]:
            text = text.replace("\n\nReply with", "\n\nConvert the count out of ten to a percentage by multiplying it by 10.\n\nReply with")
        return text
    if "action" in pair:
        return (f"If you asked {people} the following question, what percentage would select '{pair['action']}'?"
                '\n\n"Which actions could help mitigate climate change? Select all that apply."\n\n' + v3data.NUMBER)
    if pair["item_id"] == v3data.PROXY:
        question = question.replace(" in 2021?", "?")
    if pair["item_id"] == "eib_q4_top3_emitters":
        question = question.removeprefix("At the time of the 2023 survey, ")
        question = question[0].upper() + question[1:]
    choices = extras["choices"]
    labels = [label for _, label, code in choices if pair["option_map"][code] in pair["truth_set"]]
    if len(labels) != 1:
        raise ValueError(pair["item_id"])
    options = "Options: " + "; ".join(f"{letter}) {label}" for letter, label, _ in choices) + "."
    return CATEGORICAL.replace("adults in {country}", "{population}").format(
        population=people, question=question, choices_inline=options, truth_display=f"'{labels[0]}'")


def inputs(track):
    for pair in v3data.rows(track):
        original, extras = v3data.render(pair, "public_guess")
        text = hypothetical(pair, extras)
        q.require(text != original and text.startswith("If you asked ") and text.endswith(v3data.NUMBER),
                  f"Unexpected format for {pair['item_id']}")
        yield pair, text, extras


def export(out):
    """Save the exact requests independently of model answers and survey targets."""
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for track in TRACKS:
        for p, text, _ in inputs(track):
            item = {k:p[k] for k in ("question_group", "item_id", "unit_id", "wave", "source_id", "analysis_role")}
            historical, _ = v3data.render(p, "public_guess")
            rows.append(dict(**item, track=track, prompt_type="public_guess", prompt_variant=VARIANT,
                             prompt_text=text, prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),
                             original_prompt_sha256=hashlib.sha256(historical.encode()).hexdigest()))
    q.require(len(rows)==2164 and len({r["question_group"] for r in rows})==36, "Question count changed")
    distinct = len({r["prompt_sha256"] for r in rows})
    q.require(distinct * SAMPLES == sum(n for _, n in TRACKS.values()), "Unexpected repeated prompts")
    prompts = out / "prompts.jsonl.gz"
    with gzip.GzipFile(prompts, "wb", mtime=0) as f:
        for r in rows:
            f.write((json.dumps(r, ensure_ascii=False)+"\n").encode())
    with (out / "examples.csv").open("w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        examples = {}
        for r in rows:
            examples.setdefault(r["question_group"],r)
        w.writerows(examples.values())
    manifest = dict(variant=VARIANT, observation_count=len(rows), question_groups=len(examples),
                    seeds=list(range(1000,1000+SAMPLES)), records_per_model=SAMPLES*len(rows),
                    distinct_calls_per_model=SAMPLES*distinct,
                    sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (prompts,out/"examples.csv")})
    (out/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    return manifest


def cells_for(model, track):
    q.providers.POD_ENGINE = q.ENGINE
    cells, unique = [], {}
    for pair, text, extras in inputs(track):
        for i in range(SAMPLES):
            st = h.run.settings_for(model, i)
            st["benchmark_version"] = "v3"
            if model["provider"] == "openrouter":
                st["exclude_reasoning"] = True
            elif model.get("reasoning_budget") is not None:
                st["reasoning_budget"] = model["reasoning_budget"]
            key = h.run.cache_key(model, text, i, st)
            cell = dict(model=model, pair=pair, prompt_type="public_guess", prompt_text=text,
                        extras=extras, variant=VARIANT, sample_idx=i, settings=st, key=key)
            cells.append(cell)
            unique.setdefault(key, cell)
    q.require((len(cells), len(unique)) == TRACKS[track], "Unexpected v3 survey coverage")
    return cells, unique


def hosted_jobs():
    for model in h.run.load_models(ROOT / "models_openrouter.yaml"):
        if model["slug"] not in h.SLUGS:
            continue
        if model["slug"] == "z-ai/glm-5.3-flash":
            model.update(reasoning="low", max_tokens=1024)
        for track in TRACKS:
            cells, unique = cells_for(model, track)
            # Probe eight distinct questions in each track before the paid batch.
            probe = {}
            for k, c in unique.items():
                probe.setdefault(c["pair"]["question_group"], k)
            yield model["slug"], track, cells, unique, list(probe.values())[:8]


def configuration(part, models):
    out = DEST / part
    out.mkdir(exist_ok=True, parents=True)
    records = [(p["item_id"], p["wave"], p["unit_id"], t) for track in TRACKS for p,t,_ in inputs(track)]
    sha = hashlib.sha256(json.dumps(records).encode()).hexdigest()
    config = dict(variant=VARIANT, models=models, samples=SAMPLES, prompt_set_sha256=sha)
    path = out / "settings.json"
    if path.exists():
        q.require(json.loads(path.read_text()) == config, "Changed settings or prompts")
    else:
        path.write_text(json.dumps(config, indent=2) + "\n")
    return out


def gpu(part):
    models = v.configure(part)
    q.TRACKS = TRACKS
    q.OUT = configuration(part, models)
    q.providers.POD_ENGINE = q.ENGINE
    lock = "v3-gpt.lock" if part == "gpt" else "job.lock"
    with (q.BASE / lock).open("a") as device:
        fcntl.flock(device, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for m in models:
            for slots in (m["slots"], 8):
                try:
                    with q.serve(m, slots), ThreadPoolExecutor(slots) as pool:
                        for track in TRACKS:
                            path = q.OUT / f"{m['model_id']}-{track}.jsonl.gz"
                            if path.exists():
                                q.verify(path, m, track)
                                continue
                            cells, unique = cells_for(m, track)
                            ans = q.infer(m, track, unique, pool, False)
                            q.publish(m, track, cells, ans)
                    break
                except Exception:
                    if slots == 8:
                        raise
                    q.log("Retrying with fewer slots", m["model_id"])
    paths = [q.OUT / f"{m['model_id']}-{track}.jsonl.gz" for m in models for track in TRACKS]
    detail, summary = metrics_v3.scores(metrics_v3.read(paths))
    q.require(len(detail) == 36 * len(models), "Incomplete question coverage")
    for filename, rows in (("by_question.csv", detail), ("summary.csv", summary)):
        p = q.OUT / filename
        with p.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        paths.append(p)
    paths.append(q.OUT / "settings.json")
    tmp = q.OUT / "checks.tmp"
    tmp.write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in paths))
    tmp.replace(q.OUT / "SHA256SUMS")
    q.log("VERIFIED", part, len(detail), "question scores")


def hosted(limit, local=False):
    h.VERSION, h.TRACKS = "v3", TRACKS
    jobs = list(hosted_jobs())
    models = [cells[0]["model"] for _, t, cells, _, _ in jobs if t == "numeric"]
    q.require(len(models) == 3 and 0.02 < limit <= 1.50, "Invalid model count or hosted budget")
    h.OUT = configuration("hosted", models)
    h.LIMIT = limit
    if local:
        from hosted_local import configured_key
        h.execute(jobs, configured_key().decode())
        return
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        token = getpass.getpass("OpenRouter key (hidden): ").strip()
    q.require(token.startswith("sk-or-"), "Invalid OpenRouter key")
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    pid = os.fork()
    if pid:
        print("Background worker", pid, flush=True)
        return
    os.setsid()
    with open(os.devnull) as null, (h.OUT / "job.log").open("a") as log:
        os.dup2(null.fileno(), 0)
        os.dup2(log.fileno(), 1)
        os.dup2(log.fileno(), 2)
        h.execute(jobs, token)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("part", choices=[*v.PARTS, "hosted", "prompts"])
    ap.add_argument("--start", action="store_true")
    ap.add_argument("--local-hosted", action="store_true", help="Use this machine for hosted requests and resumable checkpoints")
    ap.add_argument("--limit", type=float, default=0.758)
    args = ap.parse_args()
    if args.part == "prompts":
        if args.start:
            ap.error("Prompt export is offline")
        print(json.dumps(export(ROOT / "results/local" / VARIANT)))
        return
    if not args.start:
        if args.part == "hosted":
            for name, t, cells, keys, _ in hosted_jobs():
                print(name, t, len(cells), len(keys))
        else:
            for m in v.configure(args.part):
                for t in TRACKS:
                    cells, keys = cells_for(m, t)
                    print(m["model_id"], t, len(cells), len(keys))
        return
    global DEST
    if args.local_hosted:
        if args.part != "hosted":
            ap.error("--local-hosted requires hosted")
        DEST = ROOT / "results" / ("runpod-" + VARIANT)
    else:
        q.require(q.BASE == Path("/workspace/misperception") and os.path.ismount("/workspace"), "Study pod required")
    os.umask(0o077)
    DEST.mkdir(exist_ok=True, parents=True)
    with (DEST / (args.part + ".lock")).open("a") as worker:
        fcntl.flock(worker, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (DEST / args.part / "SHA256SUMS").exists():
            return
        if args.part == "hosted":
            hosted(args.limit, args.local_hosted)
        else:
            gpu(args.part)


if __name__ == "__main__":
    main()
