"""Ovn #5589: copy the frontier runs, the hypothesis code and the draft numbers into the PR #14 clone and write
results/v4.1/frontier/summary.json from the files (no number typed by hand). Usage: python3 assemble.py <repo>"""
import sys, json, shutil, pathlib, collections, csv, re
W = pathlib.Path(__file__).resolve().parents[1]; R = pathlib.Path(sys.argv[1]); F = R / 'results/v4.1/frontier'
M = {'opus-5.5': 'claude-opus-5.5', 'astra-6.3': 'gpt-6.3-astra', 'argon-4': 'gemini-4-argon', 'carbon-4': 'gemini-4-carbon'}
(F / 'v4-prompts').mkdir(parents=True, exist_ok=True)
for p in sorted((W / 'v5').glob('*.jsonl')):
    if p.name.startswith('pilot'): shutil.copy(p, F / 'v4-prompts/pilot' / p.name)
    else: shutil.copy(p, F / 'v4-prompts' / p.name)
for b in ['main', 'electricity', 'bands', 'ireland', 'approved']:
    (F / 'v41-prompts' / b).mkdir(parents=True, exist_ok=True)
    for p in (W / 'v41/out' / b).glob('*.json*'): shutil.copy(p, F / 'v41-prompts' / b / p.name)
for p in ['direct.py', 'carbon5589.sh', 'v5/run_frontier.py', 'v5/run_frontier_direct.py', 'v5/run_frontier_par.py', 'v5/skip-reps1-4.json', 'v41/hold-records.json',
          'v41/run_v41_frontier.py', 'v41/run_v41_direct.py', 'v41/run_v41_approved.py']:
    shutil.copy(W / p, F / 'scripts' / pathlib.Path(p).name)
C = R / 'analysis/v4.1/code'; (C / 'out').mkdir(parents=True, exist_ok=True)
for p in ['build.py', 'iv.py', 'nh.py', 'reps.py', 'tags.py', 'page.html']: shutil.copy(W / 'dash41' / p, C / p)
for p in ['cells.py', 'cells.json', 'mixed.py']: shutil.copy(W / 'lmm41' / p, C / p)
A = R / 'analysis/v4.1/acl-draft'; A.mkdir(exist_ok=True)
for p in (W / 'acl41').iterdir():
    if p.is_file() and '.bak-' not in p.name: shutil.copy(p, A / p.name)
# summary from the files
jobs = 10013; skip = len(json.load(open(W / 'v5/skip-reps1-4.json'))['ids']); S = {'models': M, 'v4_prompts': {}, 'v41_prompts': {}, 'jobs_per_repeat': {'0': jobs, '1-4': jobs - skip}}
num = re.compile(r'-?\d+(\.\d+)?%?')
for m in M:
    by = collections.defaultdict(lambda: dict(rows=0, bare_number=0, cost_usd=0.0, route=collections.Counter(), rt=collections.defaultdict(list)))
    for p in sorted((W / 'v5').glob(f'{m}*.jsonl')):
        if 'pilot' in p.name: continue
        seen = set()
        for l in open(p):
            if not l.endswith('\n'): continue
            x = json.loads(l); rep = x['custom_id'].rsplit(':', 1)[1]; u = x.get('usage') or {}; d = by[rep]
            route = u.get('route', 'openrouter'); d['rows'] += 1; d['route'][route] += 1; d['cost_usd'] += u.get('cost') or 0
            d['bare_number'] += bool(num.fullmatch(re.sub(r'[*,]', '', x.get('answer') or '').strip()))
            r_ = (u.get('completion_tokens_details') or {}).get('reasoning_tokens')
            if r_ is not None: d['rt'][route].append(r_)
    S['v4_prompts'][m] = {rep: dict(rows=d['rows'], bare_number=d['bare_number'], cost_usd=round(d['cost_usd'], 2), route=dict(d['route']),
                                      reasoning_tokens_mean={k: round(sum(v) / len(v), 1) for k, v in d['rt'].items()}) for rep, d in sorted(by.items())}
    S['v41_prompts'][m] = {}
    for b in ['main', 'electricity', 'bands', 'ireland', 'approved']:
        f = W / f'v41/out/{b}/{m}.jsonl'; n = len(json.load(open(W / f'v41/out/{b}/tasks.json')))
        rows = [json.loads(l) for l in open(f) if l.endswith('\n')] if f.exists() else []
        S['v41_prompts'][m][b] = dict(tasks=n, rows=len(rows), parsed=sum(1 for x in rows if x.get('values')), followup=sum(1 for x in rows if x.get('followup')),
                                      length_stops=sum(1 for x in rows if x.get('finish_reason') == 'length'), cost_usd=round(sum(x.get('cost') or 0 for x in rows), 2))
t = collections.Counter()
for r in csv.DictReader(open(W / 'api-spend.csv')): t[r['model']] += float(r['usd_openrouter_usage'])
S['spend_log_usd'] = {k: round(v, 2) for k, v in t.items()}; S['spend_log_usd']['total'] = round(sum(t.values()), 2)
json.dump(S, open(F / 'summary.json', 'w'), indent=1); print(json.dumps(S['spend_log_usd']))
