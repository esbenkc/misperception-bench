"""Loader for the all-models run: the 12 models of the first run plus the models in results/all-models/answers.
Same units, parsers and formulas as ../score1/bench.py (version 5), ../score1/bench41.py (version 4.1) and
analysis/v4.1/gap-slope/gapslope.py. No model calls. Nothing is written outside this folder.
load(slug) returns (version 5 unit values, version 4.1 answers {(record, prompt): y}, job counts).
With alloc=True the set A allocation rows (answer is a JSON array) are scored too, with the strict parser
of scripts/run_v41.py (the array must sum to 100)."""
import json, sys, re, io, os, gzip, contextlib, collections, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
S1 = HERE.parent / 'score1'; CODE = REPO / 'analysis/v4.1/code'; DATA = REPO / 'results/all-models'
sys.path.insert(0, str(REPO / 'scripts')); sys.path.insert(0, str(CODE))
os.environ['REP'] = '1'
with contextlib.redirect_stdout(io.StringIO()):
    ns = {'__file__': str(CODE / 'build.py'), '__name__': 'build_head'}
    exec(compile((CODE / 'build.py').read_text().split('# H2b compression')[0], str(CODE / 'build.py'), 'exec'), ns)
    g5 = {'__file__': str(S1 / 'bench.py'), '__name__': 'b5'}
    exec(compile((S1 / 'bench.py').read_text().split("\nB = dict(")[0], 'bench_head', 'exec'), g5)
import run_v41 as R
from worker import parse as parse5
P, ans41, TGT, NAMES = ns['P'], ns['ans'], ns['TGT'], ns['NAMES']
SETA, AD, unit_of = ns['SETA'], ns['AD'], ns['unit_of']
N2K = {v: k for k, v in NAMES.items()}
tasks, targets, lk, U, V5, C_OLD, H5, Q5, flat5, rows = (g5[k] for k in 'tasks targets lk U V C H Q flat rows'.split())
OLD_RANKED, OLD_ALL = g5['RANKED'], g5['MODELS']
jobs = json.loads(gzip.open(DATA / 'jobs.json.gz', 'rt', encoding='utf-8').read())
JT = {(j['kind'], j['text']): j['id'] for j in jobs}
scale = lambda k: 10.0 if P[k]['scale'] == '10' else 1.0
F = DATA / 'answers'
SLUGS = sorted(p.name[:-len('.jsonl.gz')].replace('__', '/') for p in F.glob('*.jsonl.gz'))
_T = json.load(open(REPO / 'results/v4.1/tasks.json')); _T = list(_T.values()) if isinstance(_T, dict) else _T
REC = {}
for t in _T:
    if len(t['records']) > 1 and t['prompt'] in ('plain', 'people', 'predict'):
        for i, rc in enumerate(t['records']): REC[(rc, t['prompt'])] = (i, len(t['records']), t['text'])
def raw_of(slug):
    raw = {}
    for l in gzip.open(F / (slug.replace('/', '__') + '.jsonl.gz'), 'rt', encoding='utf-8'):
        if not l.endswith('\n'): continue
        r = json.loads(l); raw.setdefault(r['id'], r)
    return raw
def load(slug, alloc=True):
    raw = raw_of(slug)
    a5 = {}
    for j in jobs:
        if j['kind'] != 'v5p' or j['id'] not in raw: continue
        r = raw[j['id']]; t = tasks[j['task']]; v = parse5(r['first'], t)
        if v is None: v = parse5(r['answer'], t)
        a5[j['task']] = None if v is None else (v if isinstance(v, list) else [v])
    def val(u):
        i = lk[u].get('predict')
        if i is None or a5.get(i) is None: return None
        v, t, tg = a5[i], tasks[i], targets[u]
        if 'letters' in t: return None
        if 'size' in t: return float(sum(v[x] for x in tg)) if tg else None
        return float(v[0])
    v5 = {u: val(u) for u in U}
    a41 = {}
    for k in P:
        for pr, kind in (('predict', 'v41p'), ('plain', 'plain'), ('people', 'people')):
            jid = JT.get((kind, P[k].get(pr)))
            if jid is None or jid not in raw: continue
            r = raw[jid]; neg = 'negative number for a decrease' in P[k][pr]
            v = R.parse(r['first'], 1, neg)
            if v is None: v = R.parse(r['answer'], 1, neg)
            if not v or len(v) != 1 or not isinstance(v[0], (int, float)): continue
            y = v[0] * scale(k)
            if 0 <= y <= 100: a41[(k, pr)] = y
    cnt = dict(collections.Counter(r['kind'] for r in raw.values()))
    if alloc:
        add = 0
        for (k, pr), (i, n, text) in REC.items():
            if k not in P or (k, pr) in a41 or pr == 'predict' or P[k].get(pr) != text: continue
            jid = JT.get((pr, text))
            if jid is None or jid not in raw: continue
            r = raw[jid]; v = R.parse(r['first'], n) or R.parse(r['answer'], n)
            if not v: continue
            y = v[i] * scale(k)
            if 0 <= y <= 100: a41[(k, pr)] = y; add += 1
        cnt['alloc_rows_added'] = add
    return v5, a41, cnt
