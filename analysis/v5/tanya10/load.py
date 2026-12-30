# shared loader: combined.csv @65f745d + frontier answers (v5 tasks: results/v5/frontier, repeat 1;
# v4 / v4.1 rows: the analysis/v4.1/code/build.py answers keyed by v4.1 record, repeat 1). Tanya's code and file untouched.
import csv, json, pathlib, sys, collections, os, re
csv.field_size_limit(10**9)
REPO = pathlib.Path(__file__).resolve().parents[3]
FR = REPO / "results/v5/frontier"
sys.path.insert(0, str(REPO / "scripts/v5"))
from worker import selected
tasks = json.loads((REPO / "results/v5/tasks.json").read_text())
OPEN = ['gpt-oss-20b', 'nemotron-3.5-bolt-e4b', 'qwen4-35b-a3b', 'lfm2.5-24b-a2b', 'sea-lion-v5-9b', 'or-gpt-oss-120b', 'or-glm-5.3-flash', 'or-deepseek-v4.1-flash']
FRONT = {"opus-5.5": "Opus 5.5", "astra-6.3": "Astra", "carbon-4": "Carbon", "argon-4": "Argon"}
# Argon has Stance answers for a random sample of 400 tasks only (6 answer letters), so its Stance answers are not read here: T5 and T6 get no Argon row.
fa, dups = {}, {}
for k in FRONT:
    a, seen, d = {}, {}, collections.Counter()
    for l in open(FR / (k + ".jsonl")):
        if not l.endswith("\n"): continue
        r = json.loads(l)
        key = (r["task"], r["repeat"])
        sel = selected(r, tasks[r["task"]])[0]
        if key in seen:
            d["dup"] += 1
            if json.dumps(seen[key]) != json.dumps(sel): d["dup_differs"] += 1
            continue
        seen[key] = sel
        if k == "argon-4" and tasks[r["task"]]["prompt"] == "stance": continue
        if r["repeat"] == 1: a[r["task"]] = sel
    fa[k], dups[k] = a, dict(d)
# v4 / v4.1 rows: dash41 answers (repeat 1)
_b = REPO / "analysis/v4.1/code/build.py"
src = _b.read_text().split("MODELS = [m for m in NAMES if m in ans]")[0]
cwd = os.getcwd(); os.chdir(_b.parent); sys.path.insert(0, str(_b.parent))
g = {"__file__": str(_b), "__name__": "dash41load"}
exec(compile(src, str(_b), "exec"), g)
os.chdir(cwd)
dans = g["ans"]
R = list(csv.DictReader(open(REPO / "results/v5/combined.csv", encoding="utf-8-sig")))
def reps(r, c, m):
    t = r.get(c + "_task")
    if not t: return []
    if m in FRONT:
        if t.startswith("v5/"):
            v = fa[m].get(int(t.split("/")[1]))
            if v is None: return []
            tt = tasks[int(t.split("/")[1])]
            return [v[0] if ("letters" in tt or "size" not in tt) else v]
        rec = r["id"].split(":", 1)[1]
        v = dans[m].get((rec, c))
        return [] if v is None else [v]
    d = json.loads(r[c + "_response"] or "{}")
    return [x for x in d.get(m) or [] if x is not None]
def val(r, c, m):
    idx = json.loads(r.get(c + "_indices") or "[]")
    out = []
    for x in reps(r, c, m):
        if isinstance(x, str): out.append(100.0 * ((ord(x) - 65) in idx))
        elif isinstance(x, list):
            if not idx: continue
            out.append(float(sum(x[j] for j in idx if j < len(x))))
        else: out.append(float(x))
    return sum(out) / len(out) if out else None
def num(x):
    try: return float(x)
    except (ValueError, TypeError): return None
H = lambda r: num(r["human_response_pct"])
MODELS = OPEN + list(FRONT)
by = collections.defaultdict(list)
for r in R: by[(r["study"], r["question_id"])].append(r)
