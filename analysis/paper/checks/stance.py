import json, sys, collections, pathlib, random, csv
REPO = pathlib.Path(__file__).resolve().parents[3]
FR = REPO / "results/v5/frontier"
sys.path.insert(0, str(REPO / "scripts/v5"))
from prompts import inventory
from worker import selected
tasks = json.loads((REPO / "results/v5/tasks.json").read_bytes())
targets = json.loads((REPO / "results/v5/targets.json").read_text())
rows = {r["unit_id"]: r for r in inventory()}
ST = [i for i, t in enumerate(tasks) if t["prompt"] == "stance"]
OPEN = [("GLM", "or-glm-5.3-flash"), ("DeepSeek", "or-deepseek-v4.1-flash"), ("gpt-oss-120B", "or-gpt-oss-120b"), ("gpt-oss-20B", "gpt-oss-20b"),
        ("Qwen4", "qwen4-35b-a3b"), ("SEA-LION", "sea-lion-v5-9b"), ("LFM2.5", "lfm2.5-24b-a2b"), ("Nemotron", "nemotron-3.5-bolt-e4b")]
FRONT = [("Opus 5.5", FR / "opus-5.5.jsonl"), ("Astra 6.3", FR / "astra-6.3.jsonl"), ("Gemini 4 Carbon", FR / "carbon-4.jsonl"),
         ("Gemini 4 Argon", FR / "argon-4.jsonl")]
reps = {}  # model -> task -> list of letters (None = no letter)
for m, p in FRONT:
    a = {}
    for l in p.open():
        if not l.endswith("\n"): continue
        r = json.loads(l)
        if r["repeat"] != 1 or r["task"] in a or tasks[r["task"]]["prompt"] != "stance": continue
        v = selected(r, tasks[r["task"]])[0]
        a[r["task"]] = [v[0] if v else None]
    reps[m] = a
    extra = REPO / "results/v5/stance-repeats" / p.name  # repeats 2-5, Stance only
    if m in ("Opus 5.5", "Astra 6.3") :
        seen = set()
        for l in extra.open():
            if not l.endswith("\n"): continue
            r = json.loads(l)
            k = (r["task"], r["repeat"])
            if k in seen or r["task"] not in a: continue
            seen.add(k)
            v = selected(r, tasks[r["task"]])[0]
            a[r["task"]].append(v[0] if v else None)
csv.field_size_limit(10**9)
for n, k in OPEN: reps[n] = {}
for r in csv.DictReader(open(REPO / "results/v5/combined.csv", encoding="utf-8-sig")):
    tid = r.get("stance_task") or ""
    if r["id"].startswith("v4") or not tid.startswith("v5/"): continue
    i = int(tid[3:]); resp = json.loads(r["stance_response"] or "{}")
    for n, k in OPEN:
        if i in reps[n] or k not in resp: continue
        reps[n][i] = [(x[0] if isinstance(x, list) else x) if x else None for x in resp[k]]
MODELS = [m for m, _ in FRONT] + [n for n, _ in OPEN]
H = lambda u: float(rows[u]["human_response_pct"])
Q = lambda u: rows[u]["question_id"]
UN = [(u, i) for i in ST for u in tasks[i]["records"] if targets[u]]
def pick(letter, i, u): return int(tasks[i]["letters"].index(letter) in targets[u])
def first(m, i):
    for x in reps[m].get(i, []):
        if x is not None: return x
    return None
def boot(us, f, n=1000, seed=8619):
    by = collections.defaultdict(list)
    for x in us: by[Q(x[0])].append(x)
    qs = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n):
        v = f([x for q in rng.choices(qs, k=len(qs)) for x in by[q]])
        if v is not None: out.append(v)
    out.sort(); return [round(out[int(.025 * len(out))], 1), round(out[int(.975 * len(out)) - 1], 1)]
def stats(m, us):
    """us: units where m gave a letter (first valid repeat)"""
    def dist(s): return sum(abs(100 * pick(first(m, i), i, u) - H(u)) for u, i in s) / len(s) if s else None
    def floor(s): return sum(min(H(u), 100 - H(u)) for u, i in s) / len(s) if s else None
    def sampler(s): return sum(2 * H(u) * (100 - H(u)) / 100 for u, i in s) / len(s) if s else None
    def maj(s):
        s = [(u, i) for u, i in s if H(u) != 50]
        return 100 * sum(pick(first(m, i), i, u) == (H(u) > 50) for u, i in s) / len(s) if s else None
    # excess: 0 = as close as one fixed answer can be (always the majority side), 100 = as far as a population sampler's expected distance... not bounded above
    def gap(s): return dist(s) - floor(s) if s else None
    return dict(n=len(us), n_q=len({Q(u) for u, i in us}), other_side=round(dist(us), 1), other_side_ci=boot(us, dist),
                floor_majority=round(floor(us), 1), sampler=round(sampler(us), 1), above_floor=round(gap(us), 1), above_floor_ci=boot(us, gap),
                with_majority=round(maj(us), 1), with_majority_ci=boot(us, maj))
D = dict(commit="65f745d", stance_tasks=len(ST), stance_units=len(UN), stance_questions=len({Q(u) for u, i in UN}), models={})
valid = {m: [(u, i) for u, i in UN if first(m, i) is not None] for m in MODELS}
asked = {m: [(u, i) for u, i in UN if i in reps[m]] for m in MODELS}
FULLM = [m for m in MODELS if len(asked[m]) >= .95 * len(UN) and len(valid[m]) >= .95 * len(asked[m])]
common = [x for x in UN if all(first(m, x[1]) is not None for m in FULLM)]
D["common_models"] = FULLM; D["common_units"] = len(common)
for m in MODELS:
    d = dict(tasks_asked=sum(i in reps[m] for i in ST), tasks_no_letter=sum(i in reps[m] and first(m, i) is None for i in ST))
    d["no_letter_pct"] = round(100 * d["tasks_no_letter"] / d["tasks_asked"], 1) if d["tasks_asked"] else None
    if len(valid[m]) >= 100: d["own_units"] = stats(m, valid[m])
    if m in FULLM: d["common"] = stats(m, common)
    # repeats: same letter on every repeat (tasks with >=3 valid repeats)
    rr = [(i, [x for x in reps[m][i] if x is not None]) for i in ST if i in reps[m]]
    rr = [(i, x) for i, x in rr if len(x) >= 3]
    if rr:
        same = 100 * sum(len(set(x)) == 1 for i, x in rr) / len(rr)
        # binary on units: model identical on all repeats vs a population sampler with the same number of repeats
        bu = [(u, i, [pick(l, i, u) for l in x]) for i, x in rr for u in tasks[i]["records"] if targets[u]]
        def fsame(s): return 100 * sum(len(set(p)) == 1 for u, i, p in s) / len(s) if s else None
        def fsamp(s): return 100 * sum((H(u) / 100) ** len(p) + (1 - H(u) / 100) ** len(p) for u, i, p in s) / len(s) if s else None
        d["repeats"] = dict(tasks=len(rr), reps_median=sorted(len(x) for i, x in rr)[len(rr) // 2], same_letter_pct=round(same, 1),
                            units=len(bu), same_side_pct=round(fsame(bu), 1), same_side_ci=boot(bu, fsame), sampler_same_side_pct=round(fsamp(bu), 1))
    # across countries/populations within a question (>=5 units answered): share of units on the model's modal side vs the survey's
    G = lambda u: (Q(u), tuple(targets[u]), rows[u].get("response_option") or "")  # same question AND same target option, different country/group
    byq = collections.defaultdict(list)
    for u, i in valid[m]: byq[G(u)].append((u, i))
    cq = {q: s for q, s in byq.items() if len({i for u, i in s}) >= 5}
    if len(cq) >= 20:
        def modal(xs): return max(sum(xs), len(xs) - sum(xs)) / len(xs)
        cu = [x for s in cq.values() for x in s]
        def fm(s):
            b = collections.defaultdict(list)
            for u, i in s: b[G(u)].append(pick(first(m, i), i, u))
            return 100 * sum(modal(x) for x in b.values()) / len(b)
        def fs(s):
            b = collections.defaultdict(list)
            for u, i in s: b[G(u)].append(int(H(u) > 50))
            return 100 * sum(modal(x) for x in b.values()) / len(b)
        def fd(s): return fm(s) - fs(s)
        def flips(s):
            b = collections.defaultdict(list)
            for u, i in s: b[G(u)].append(pick(first(m, i), i, u))
            return 100 * sum(len(set(x)) == 1 for x in b.values()) / len(b)
        d["across_groups"] = dict(questions=len(cq), units=len(cu), model_modal_pct=round(fm(cu), 1), survey_majority_modal_pct=round(fs(cu), 1),
                                  diff=round(fd(cu), 1), diff_ci=boot(cu, fd), same_side_everywhere_pct=round(flips(cu), 1))
    D["models"][m] = d
json.dump(D, open(pathlib.Path(__file__).with_name("lockin.json"), "w"), indent=1)
print("units", len(UN), "common", len(common), FULLM)
for m in MODELS:
    d = D["models"][m]; o = d.get("own_units", {}); r = d.get("repeats", {}); a = d.get("across_groups", {})
    print(f"{m:16} noletter {d['no_letter_pct']}% of {d['tasks_asked']} | n {o.get('n')} other {o.get('other_side')} {o.get('other_side_ci')} floor {o.get('floor_majority')} samp {o.get('sampler')} above {o.get('above_floor')} {o.get('above_floor_ci')} maj {o.get('with_majority')} | reps {r.get('tasks')} same {r.get('same_letter_pct')} side {r.get('same_side_pct')} vs {r.get('sampler_same_side_pct')} | grp q{a.get('questions')} {a.get('model_modal_pct')} vs {a.get('survey_majority_modal_pct')} d {a.get('diff')} {a.get('diff_ci')} all-same {a.get('same_side_everywhere_pct')}")
    if "common" in d: c = d["common"]; print(f"   common: other {c['other_side']} {c['other_side_ci']} floor {c['floor_majority']} samp {c['sampler']} maj {c['with_majority']}")
