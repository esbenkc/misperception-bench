# Ovn #6171: copy of run.py; ASTRA_DIRECT=1 sends Astra direct to OpenAI (direct.py, effort low).
# Odin #5786: frontier models on Tanya's V5 tasks (origin/v5 @ 3052ab8), repeat 1 only.
# Uses her parse() and her guess follow-up from scripts/v5/worker.py unchanged; only the API call differs.
# Opus 5.5 and Carbon go direct (Ovn's direct.py, effort low). Astra goes through OpenRouter (OpenAI account has no credits), effort minimal.
# Output: out/<model>.jsonl in her worker row format plus usage. Resume-safe. Stops at the model cap or when api-spend.csv total >= $900.
# Usage: W=64 python3.12 run.py opus-5.5 [limit]
import sys, os, json, csv, time, random, datetime, pathlib, threading, hashlib, http.client, concurrent.futures as cf

REPO = pathlib.Path(__file__).resolve().parents[4]
OVN = REPO / "results/v4.1/frontier/scripts"
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts/v5"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(OVN))
from worker import parse  # Tanya's parser
import direct

SPEND = OVN / "api-spend.csv"
CAPS = {"opus-5.5": 110.0, "astra-6.3": 70.0, "carbon-4": 55.0}
TOTAL_CAP = 900.0
SLUG = {"opus-5.5": "anthropic/claude-opus-5.5", "astra-6.3": "openai/gpt-6.3-astra", "carbon-4": "google/gemini-4-carbon"}
m = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
W = int(os.environ.get("W", "32"))
stop = threading.Event()
why = []


def call_or(messages):
    body = dict(model=SLUG[m], messages=messages, max_tokens=1024, reasoning={"effort": "minimal"}, usage={"include": True}, seed=1001)
    last = None
    for t in range(12):
        if stop.is_set():
            raise RuntimeError("stopped")
        try:
            c = http.client.HTTPSConnection("openrouter.ai", timeout=120)
            c.request("POST", "/api/v1/chat/completions", json.dumps(body), {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
            r = c.getresponse()
            d = r.read()
            if r.status == 402:
                stop.set(); why.append("402 from OpenRouter (credits)")
                raise RuntimeError("402")
            if r.status != 200:
                raise OSError(r.status, d[:200])
            o = json.loads(d)
            ch = o["choices"][0]
            u = o["usage"]
            u["route"] = "openrouter"
            return (ch["message"].get("content") or "").strip(), u, ch.get("finish_reason")
        except RuntimeError:
            raise
        except Exception as e:
            last = e
            time.sleep(min(60, 2 ** t) * (0.5 + random.random()))
    raise OSError("retries exhausted", last)


def call(messages):
    if m == "astra-6.3" and not os.environ.get("ASTRA_DIRECT"):
        return call_or(messages)
    return direct.call(m, messages, repeat=1, max_tokens=1024)


def infer(i, t):
    msgs = [dict(role="user", content=t["text"])]
    first, u, fin = call(msgs)
    answer, values, follow, cost = first, parse(first, t), "", u["cost"]
    usage = [u]
    if values is None:
        follow = "What if you had to guess? " + t["text"].split("\n\n")[-1]
        answer, u2, fin = call(msgs + [dict(role="assistant", content=first), dict(role="user", content=follow)])
        values = parse(answer, t)
        cost += u2["cost"]
        usage.append(u2)
    return dict(task=i, repeat=1, answer=answer, values=values, first=first if follow else "", followup=follow, cost=cost, finish=fin, usage=usage)


raw = (REPO / "results/v5/tasks.json").read_bytes()
sha = hashlib.sha256(raw).hexdigest()
tasks = json.loads(raw)
(HERE / "out").mkdir(exist_ok=True)
fp = HERE / "out" / (m + ".jsonl")
shaf = HERE / "out" / "tasks.sha256"
if shaf.exists():
    assert shaf.read_text() == sha, "tasks.json changed since this run started"
shaf.write_text(sha)
done, spent = set(), 0.0
if fp.exists():
    for l in fp.open():
        if l.endswith("\n"):
            x = json.loads(l)
            done.add(x["task"])
            spent += x["cost"]
todo = [i for i in range(len(tasks)) if i not in done]
if limit:
    todo = [i for i in todo if i < limit]
if os.environ.get("IDS"):
    ids = set(json.load(open(os.environ["IDS"])))
    todo = [i for i in todo if i in ids]
lock = threading.Lock()
acc = dict(n=0, ti=0, to=0, c=0.0)


def total():
    return sum(float(r["usd_openrouter_usage"]) for r in csv.DictReader(SPEND.open()))


def flush():
    if not acc["n"]:
        return
    note = "v5 frontier rep 1 " + ("openrouter" if m == "astra-6.3" and not os.environ.get("ASTRA_DIRECT") else "DIRECT")
    with SPEND.open("a", newline="") as f:
        csv.writer(f).writerow([datetime.date.today().isoformat(), SLUG[m], acc["n"], acc["ti"], acc["to"], round(acc["c"], 6), note])
    acc.update(n=0, ti=0, to=0, c=0.0)


def one(i):
    global spent
    if stop.is_set():
        return
    try:
        x = infer(i, tasks[i])
    except Exception as e:
        print("fail", i, type(e).__name__, str(e)[:120], flush=True)
        return
    with lock:
        with fp.open("a") as f:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
        spent += x["cost"]
        acc["n"] += len(x["usage"])
        acc["ti"] += sum(u["prompt_tokens"] for u in x["usage"])
        acc["to"] += sum(u["completion_tokens"] for u in x["usage"])
        acc["c"] += x["cost"]
        done.add(i)
        if acc["n"] >= 500:
            flush()
            print(m, len(done), round(spent, 2), time.strftime("%H:%M:%S"), flush=True)
            if spent >= CAPS[m]:
                stop.set(); why.append("model cap")
            elif total() >= TOTAL_CAP:
                stop.set(); why.append("total cap $900")


print(m, "todo", len(todo), "done", len(done), "spent", round(spent, 2), "total", round(total(), 2), flush=True)
with cf.ThreadPoolExecutor(W) as ex:
    list(ex.map(one, todo))
with lock:
    flush()
print(m, "END", len(done), "of", len(tasks), "spent", round(spent, 2), "stopped:" + ";".join(why) if stop.is_set() else "ok", flush=True)
