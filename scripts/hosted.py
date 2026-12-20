"""Detached, resumable OpenRouter v2.1 study with optional v3 follow-up. Default mode is offline."""
import argparse
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import fcntl
import getpass
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import sys
import time
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run
import providers

OUT = ROOT.parent / "runs" / "v2.1-openrouter"
SLUGS = ("openai/gpt-oss-120b", "deepseek/deepseek-v4.1-flash", "z-ai/glm-5.3-flash")
TRACKS = {"numeric": (24760, 19970), "categorical": (29020, 15825)}
VERSION = "v2.1"
LIMIT = 5.0
HOURLY = 1.50


def log(*args):
    print(time.strftime("%FT%TZ", time.gmtime()), *args, flush=True)


def grid():
    models = {m["slug"]: m for m in run.load_models(ROOT / "models_openrouter.yaml")}
    # OpenRouter rejects disabled reasoning for GLM-5.3 Flash (HTTP 400).
    models["z-ai/glm-5.3-flash"].update(reasoning="low", max_tokens=1024)
    jobs = []
    for t, counts in TRACKS.items():
        if VERSION == "v3":
            import v3data
            pairs, templates, meta = list(v3data.rows(t)), {}, {}
        else:
            pairs, templates, meta = run.cumulative_track(VERSION, t)
        for slug in SLUGS:
            m = models[slug]
            cells = run.build_cells([m], pairs, templates, run.PROMPT_TYPES, 5, meta, "v1")
            unique = {}
            sample = {}
            for c in cells:
                c["settings"]["exclude_reasoning"] = True
                k = c["key"] = run.cache_key(m, c["prompt_text"], c["sample_idx"], c["settings"])
                unique.setdefault(k, c)
                sample.setdefault((c["pair"].get("reference_kind", c["pair"]["origin_version"]), c["prompt_type"]), k)
            if (len(cells), len(unique)) != counts or len(sample) != 8:
                raise ValueError("Unexpected grid")
            log(slug, t, len(cells), "rows", len(unique), "calls", m["reasoning"], m["max_tokens"])
            jobs.append((slug, t, cells, unique, list(sample.values())))
    return jobs


def scored(c, response):
    row = run.row_for(c, response)
    row["provider_name"] = response.get("provider_name")
    row["ts"] = response["ts"]
    if response.get("finish_reason") == "length":
        row.update(parsed_value=None, parse_status="truncated", parse_note="Output limit")
        if "is_correct" in row:
            row["is_correct"] = None
    return row


def query(c, key):
    for attempt in range(6):
        try:
            data = providers.call_openrouter(c["model"], c["prompt_text"], c["settings"], api_key=key,
                                             messages=c.get("messages"))
            break
        except providers.ProviderError as e:
            if attempt == 5 or e.status not in providers.RETRY_STATUSES | {-1}:
                raise
            time.sleep(2 ** (attempt + 1))
    data["reasoning"] = ""
    data["ts"] = time.strftime("%FT%TZ", time.gmtime())
    data["when"] = time.time()
    return data


def restore(path, unique):
    answers = {}
    with path.open("a+b") as f:
        f.seek(0)
        while True:
            pos = f.tell()
            raw = f.readline()
            if not raw:
                break
            if not raw.endswith(b"\n"):
                f.truncate(pos)
                break
            k, response = json.loads(raw)
            if k not in unique or k in answers:
                raise ValueError("Incompatible or duplicate checkpoint")
            answers[k] = response
    return answers


def cost(r):
    value = r["usage"]["cost_usd"]
    if value is None or not math.isfinite(float(value)) or float(value) < 0:
        raise ValueError("Missing or invalid billing data")
    return float(value)


def check(jobs, answers):
    for slug, track, _, unique, sample in jobs:
        if any(k not in answers for k in sample):
            raise ValueError("Missing pilot cells")
        stats = Counter(scored(unique[k], answers[k])["parse_status"] for k in sample)
        log("pilot", slug, track, dict(stats), "billed output tokens",
            sum(answers[k]["usage"].get("completion_tokens") or 0 for k in sample))
        if stats["ok"] < 6:
            raise RuntimeError("Pilot below 6 usable answers per 8")


def publish(jobs, answers):
    tmp = OUT / "results.partial"
    final = OUT / "results.jsonl.gz"
    with gzip.open(tmp, "wt", compresslevel=4) as stream:
        for slug, t, cells, _, _ in jobs:
            seen = set()
            stats = Counter()
            for c in cells:
                k = c["key"]
                row = scored(c, answers[k])
                row["replayed_from_cache"] = k in seen
                row["billed_cost_usd"] = 0 if k in seen else cost(answers[k])
                seen.add(k)
                stats[row["parse_status"]] += 1
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            log("quality", slug, t, dict(stats))
    checked = Counter()
    distinct = set()
    with gzip.open(tmp, "rt") as stream:
        for row in map(json.loads, stream):
            if row["benchmark_version"] != VERSION or row["settings"]["seed"] != 1000 + row["sample_idx"]:
                raise ValueError("Result identity mismatch")
            checked[row["model_key"], row["track"]] += 1
            distinct.add(row["cache_key"])
    if checked != {(s, t): TRACKS[t][0] for s in SLUGS for t in TRACKS} or distinct != set(answers):
        raise ValueError("Result count mismatch")
    tmp.replace(final)
    files = [final]
    if VERSION == "v3":
        import csv
        import metrics_v3
        detail, summary = metrics_v3.scores(metrics_v3.read(files))
        prompts = {c["prompt_type"] for _, _, cells, _, _ in jobs for c in cells}
        if len(detail) != len(SLUGS) * 36 * len(prompts):
            raise ValueError("Missing v3 question scores")
        for name, rows in (("by_question.csv", detail), ("summary.csv", summary)):
            with (OUT / name).open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            files.append(OUT / name)
    checksums = "".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n" for p in files)
    (OUT / "SHA256SUMS.tmp").write_text(checksums)
    (OUT / "SHA256SUMS.tmp").replace(OUT / "SHA256SUMS")
    log("VERIFIED", sum(checked.values()), "rows", len(distinct), "calls")


def execute(jobs, key, prior=()):
    all_cells = {k: c for _, _, _, unique, _ in jobs for k, c in unique.items()}
    if len(all_cells) != len(SLUGS) * sum(n for _, n in TRACKS.values()):
        raise ValueError("Unexpected distinct calls")
    path = OUT / "answers.checkpoint"
    answers = restore(path, all_cells)
    history = list(prior) + [(a["when"], cost(a)) for a in answers.values()]
    spent = sum(v for _, v in history)
    recent = deque(sorted((t, v) for t, v in history if t > time.time()-3600))
    pilot = [k for _, _, _, _, sample in jobs for k in sample]
    pending = [list(u) for _, _, _, u, _ in jobs]
    order = [ks[i] for i in range(max(map(len, pending))) for ks in pending if i < len(ks)]
    rolling = sum(price for _, price in recent)
    # Keep up to 24 requests in flight. Target ~24.5 calls/s at the pilot's
    # measured $0.0000161 per call. The rolling and total limits take priority.
    next_send = time.monotonic()
    with path.open("a", encoding="utf-8") as f, ThreadPoolExecutor(24) as pool:
        for phase, todo in (("pilot", pilot), ("full", order)):
            todo = deque(k for k in todo if k not in answers)
            in_flight, errors = {}, []
            written = 0
            while todo or in_flight:
                now = time.time()
                while recent and recent[0][0] <= now - 3600:
                    rolling -= recent.popleft()[1]
                if not in_flight and errors:
                    log("errors", errors[:5])
                    raise RuntimeError("Inspect provider or billing status before resuming")
                if not in_flight and spent >= LIMIT - .02 and todo:
                    raise RuntimeError("Study cost stop")
                if not in_flight and rolling >= HOURLY - .02 and todo:
                    log("hourly cost pause", round(spent, 5))
                    time.sleep(max(1, recent[0][0] + 3601 - now))
                    continue
                ready = (todo and not errors and len(in_flight) < 24 and
                         spent < LIMIT - .02 and rolling < HOURLY - .02)
                delay = max(0., next_send - time.monotonic()) if ready else None
                if ready and not delay:
                    k = todo.popleft()
                    in_flight[pool.submit(query, all_cells[k], key)] = k
                    next_send = time.monotonic() + .040
                    continue
                if not in_flight:
                    time.sleep(delay)
                    continue
                done, _ = wait(in_flight, timeout=delay, return_when=FIRST_COMPLETED)
                for fut in done:
                    k = in_flight.pop(fut)
                    try:
                        a = fut.result()
                        if not (a["served_model"] or "").startswith(all_cells[k]["model"]["slug"]):
                            raise ValueError("Unexpected served model")
                        price = cost(a)
                    except Exception as exc:
                        errors.append((type(exc).__name__, getattr(exc, "status", None)))
                        continue
                    f.write(json.dumps([k, a], ensure_ascii=False) + "\n")
                    answers[k] = a
                    spent += price
                    rolling += price
                    recent.append((time.time(), price))
                    written += 1
                if written >= 48 or not in_flight and (errors or not todo):
                    f.flush()
                    os.fsync(f.fileno())
                    log(phase, len(answers), "/", len(all_cells), "USD", round(spent, 6),
                        "rolling", round(rolling, 5), "active", len(in_flight))
                    written = 0
                if errors and not in_flight:
                    log("errors", errors[:5])
                    raise RuntimeError("Inspect provider or billing status before resuming")
            if phase == "pilot":
                check(jobs, answers)
    publish(jobs, answers)


def select_v3():
    global VERSION, OUT, TRACKS
    VERSION = "v3"
    OUT = ROOT.parent / "runs/v3-openrouter"
    TRACKS = {"numeric": (22040, 22040), "categorical": (21240, 11120)}


def followup(key):
    previous = OUT
    if not (previous / "SHA256SUMS").is_file():
        raise RuntimeError("Missing verified v2.1 results")
    with (previous / "answers.checkpoint").open() as f:
        prior = [(a["when"], cost(a)) for _, a in map(json.loads, f)]
    if len(prior) != 107385:
        raise RuntimeError("Incomplete v2.1 billing history")
    select_v3()
    OUT.mkdir(exist_ok=True, parents=True)
    log("v3 follow-up", OUT, "prior cost", sum(v for _, v in prior))
    with (OUT / "lock").open("a") as lock, (OUT / "job.log").open("a") as out:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (OUT / "SHA256SUMS").exists():
            return
        os.dup2(out.fileno(), 1)
        os.dup2(out.fileno(), 2)
        execute(grid(), key, prior)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", action="store_true")
    p.add_argument("--with-v3", action="store_true", help="Follow v2.1 with v3 using the same billing limits")
    args = p.parse_args()
    if not args.start:
        grid()
        if args.with_v3:
            select_v3()
            grid()
        return
    if ROOT.parent != Path("/workspace/misperception") or not os.path.ismount("/workspace"):
        raise SystemExit("Start on the prepared Pod with /workspace mounted")
    os.umask(0o077)
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (OUT / "SHA256SUMS").is_file() and not args.with_v3:
            raise SystemExit("Already finished")
        key = os.environ.pop("OPENROUTER_API_KEY", "")
        if not key:
            if not sys.stdin.isatty():
                raise SystemExit("Use an interactive terminal for private key entry")
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                key = getpass.getpass("OpenRouter key (hidden, use a $5 limited key): ").strip()
        if not key.startswith("sk-or-"):
            raise SystemExit("Expected an OpenRouter key")
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
        pid = os.fork()
        if pid:
            print("Background worker", pid, "log at", OUT / "job.log")
            return
        os.setsid()
        with open(os.devnull) as null, (OUT / "job.log").open("a") as out:
            os.dup2(null.fileno(), 0)
            os.dup2(out.fileno(), 1)
            os.dup2(out.fileno(), 2)
            if not (OUT / "SHA256SUMS").exists():
                execute(grid(), key)
            if args.with_v3:
                followup(key)


if __name__ == "__main__":
    main()
