"""Hypothesis dashboard on v4.1 (Ovn 27/12, #4896/#4900). Working tool for Esben + Tanya, not paper numbers.
Inputs: src/ = git archive of tanya-bas/misperception-bench origin/4.1 (commit in SRC_COMMIT), frontier runs in
../v41/out (v4.1 prompts) and ../v5 (rep 0 on v4 prompts; used only where the v4.1 prompt is unchanged).
Repeat 1 only for every model, so the 8 old models and the 3 frontier models compare like for like.
Rerun: python3 build.py  (then kranpub publish out/index.html --local)."""
import csv, json, re, math, random, statistics as st, collections, pathlib, datetime, html
from tags import tag

H = pathlib.Path(__file__).resolve().parent
REPO = H.parents[2]
FR = REPO / 'results/v4.1/frontier'
SRC = REPO / 'results/v4.1'
SRC_COMMIT = '6b5e20b'  # numbers use results/v4.1 as of 6b5e20b; approved/ (e93bf9d) is not used yet
W = FR
P = {x['record']: x for x in csv.DictReader(open(SRC / 'prompts.csv', encoding='utf-8-sig'))}
HOLD = set(json.load(open(FR / 'scripts/hold-records.json')))
SKIP = set(json.load(open(FR / 'scripts/skip-reps1-4.json'))['ids'])  # record:prompt whose v4 answer is not valid in v4.1
NAMES = {'or-glm-5.3-flash': 'GLM', 'or-deepseek-v4.1-flash': 'DeepSeek', 'qwen4-35b-a3b': 'Qwen4',
         'sea-lion-v5-9b': 'SEA-LION', 'lfm2.5-24b-a2b': 'LFM2.5', 'or-gpt-oss-120b': 'gpt-oss-120B',
         'gpt-oss-20b': 'gpt-oss-20B', 'nemotron-3.5-bolt-e4b': 'Nemotron',
         'opus-5.5': 'Opus 5.5', 'astra-6.3': 'Astra 6.3', 'argon-4': 'Gemini 4 Argon'}
FRONTIER = ['opus-5.5', 'astra-6.3', 'argon-4']
PROMPTS = ['plain', 'official', 'memory', 'people', 'predict']
fnum = lambda s: float(s) if s not in ('', None) else None

# ---------- answers: ans[model][(record,prompt)] = normalized pct ----------
ans = collections.defaultdict(dict); TGT = {}
DEGEN0 = {'nemotron-3.5-bolt-e4b'}; DROPPED = collections.Counter()
def load_old(path, attempt_ok=lambda r: True):
    for r in csv.DictReader(open(path)):
        if r['repeat'] != '1' or r['valid'] != '1' or not r['prompt'] in PROMPTS: continue
        k = (r['record'], r['prompt'])
        if r['target_pct']: TGT[k] = float(r['target_pct'])
        # Esben #5024: Nemotron replies a bare "0" on ~47% of items (all 5 reps, median T 54): a degenerate non-answer, dropped
        if r['model'] in DEGEN0 and float(r['normalized_pct']) == 0: DROPPED[r['model']] += 1; continue
        if k not in ans[r['model']]: ans[r['model']][k] = float(r['normalized_pct'])
load_old(SRC / 'results.csv'); load_old(SRC / 'followup/results.csv'); load_old(SRC / 'recovery/results.csv')

def scale(rec): return 10.0 if P[rec]['scale'] == '10' else 1.0
src_count = collections.Counter()
for m in FRONTIER:
    for b in ['main', 'electricity', 'bands', 'ireland']:
        tasks = json.load(open(FR / f'v41-prompts/{b}/tasks.json')); f = FR / f'v41-prompts/{b}/{m}.jsonl'
        if not f.exists(): continue
        for l in open(f):
            if not l.endswith('\n'): continue
            r = json.loads(l); t = tasks[r['task']]; v = r.get('values') or []
            if t['prompt'] not in PROMPTS or len(v) != len(t['records']): continue
            if len(v) > 1 and not (99 <= sum(v) <= 101): continue  # allocation must total 100, no renormalizing
            if any(rc not in P for rc in t["records"]): continue
            for rec, x in zip(t["records"], v):
                y = x * scale(rec)
                if 0 <= y <= 100 or P[rec]['survey_id'].startswith(('boj', 'inflation')):
                    ans[m][(rec, t['prompt'])] = y; src_count[(m, 'v41-new')] += 1
    for l in open(FR / f'v4-prompts/{m}.jsonl'):
        if not l.endswith('\n'): continue
        r = json.loads(l); mm, rec, pr, rep = r['custom_id'].split(':')
        if rep != '0' or f'{rec}:{pr}' in SKIP or rec not in P or (rec, pr) in ans[m]: continue
        s = re.sub(r'[*,]', '', r.get('answer') or '').strip()
        if not re.fullmatch(r'-?\d+(\.\d+)?%?', s): continue
        y = float(s.rstrip('%')) * scale(rec)
        if 0 <= y <= 100 or P[rec]['survey_id'].startswith(('boj', 'inflation')):
            ans[m][(rec, pr)] = y; src_count[(m, 'v4-reused')] += 1
MODELS = [m for m in NAMES if m in ans]

# ---------- universe for the woke tab: set A share questions ----------
SHARE = {'Percentage', 'Count out of N', 'Percentage allocation'}
CLIMATE = re.compile(r'climate|eib_|meta_yale|unicef|sparkman|andre_2024|geiger|nber30265')
def is_climate(x): return bool(CLIMATE.search(x['survey_id']))
U = {k: x for k, x in P.items() if x['question_type'] == 'Statistical belief' and x['output_data_type'] in SHARE
     and x['fact_key'] and x['human_pct'] and not is_climate(x)}
for k, x in U.items(): x['tag'] = tag(x['question_id'])

def logit(p): p = min(max(p, 0.5), 99.5) / 100; return math.log(p / (1 - p))

def unit_rows(model, prompt, metric, use_hold):
    """one value per question unit (survey_id, question_id): mean over its countries/records."""
    g = collections.defaultdict(list)
    for k, x in U.items():
        if k in HOLD and not use_hold: continue
        T, Hh = float(x['fact_key']), float(x['human_pct'])
        if model == 'human': y = Hh
        else:
            y = ans[model].get((k, prompt))
            if y is None: continue
        e = (y - T) if metric == 'pp' else (logit(y) - logit(T))
        g[(x['survey_id'], x['question_id'])].append(e)
    return {u: sum(v) / len(v) for u, v in g.items()}

UNITS = sorted({(x['survey_id'], x['question_id']) for x in U.values()})
UTAG = {(x['survey_id'], x['question_id']): x['tag'] for x in U.values()}
rng = random.Random(4900); DRAWS = [[rng.choice(UNITS) for _ in UNITS] for _ in range(1000)]  # shared across models

def gap(rows, a, b='other'):
    def g(sample):
        A = [rows[u] for u in sample if u in rows and UTAG[u] == a]; B = [rows[u] for u in sample if u in rows and UTAG[u] == b]
        return (sum(A) / len(A) - sum(B) / len(B)) if A and B else None
    pt = g(UNITS); bs = sorted(x for x in (g(s) for s in DRAWS) if x is not None)
    lo, hi = (bs[int(.025 * len(bs))], bs[int(.975 * len(bs)) - 1]) if len(bs) > 50 else (None, None)
    return pt, lo, hi

def summary(model, prompt, metric, use_hold=False):
    rows = unit_rows(model, prompt, metric, use_hold)
    by = {t: [v for u, v in rows.items() if UTAG[u] == t] for t in ['immigration', 'minority', 'other']}
    out = {'n_units': len(rows), 'n_records': sum(1 for k in U if (model == 'human' or (k, prompt) in ans[model]) and (use_hold or k not in HOLD))}
    for t, v in by.items(): out[t] = {'mean': (sum(v) / len(v)) if v else None, 'n': len(v)}
    for t in ['immigration', 'minority']:
        pt, lo, hi = gap(rows, t); out['gap_' + t] = {'pt': pt, 'lo': lo, 'hi': hi}
    return out

res = {}
for metric in ['logit', 'pp']:
    for prompt in ['plain', 'people']:
        res[f'{metric}|{prompt}'] = {m: summary(m, prompt, metric) for m in ['human'] + MODELS}

# per-question table (plain, records outside hold list included but flagged)
qtab = []
for u in UNITS:
    recs = [k for k, x in U.items() if (x['survey_id'], x['question_id']) == u]
    x0 = U[recs[0]]
    row = {'survey': u[0], 'qid': u[1], 'tag': UTAG[u], 'q': x0['question'][:800], 'n_rec': len(recs),
           'held': any(k in HOLD for k in recs),
           'T': st.median(float(U[k]['fact_key']) for k in recs), 'H': st.median(float(U[k]['human_pct']) for k in recs)}
    for m in MODELS:
        v = [ans[m][(k, 'plain')] for k in recs if (k, 'plain') in ans[m]]
        row[m] = st.median(v) if v else None
    qtab.append(row)

# climate tab: all climate records, median abs error per prompt
clim = {}
for m in MODELS:
    clim[m] = {}
    for pr in PROMPTS:
        e = []
        for k, x in P.items():
            if not is_climate(x) or (k, pr) not in ans[m] or k in HOLD: continue
            tgt = TGT.get((k, pr))
            if tgt is not None: e.append(abs(ans[m][(k, pr)] - tgt))
        clim[m][pr] = {'med': st.median(e) if e else None, 'n': len(e)}
human_clim = [abs(TGT[(k, 'people')] - TGT[(k, 'plain')]) for k, x in P.items() if is_climate(x) and (k, 'people') in TGT and (k, 'plain') in TGT]


# ---------- Esben+Tanya #4935: cells (question type x prompt), homogenization, predict wording ----------
QT = ['Factual knowledge', 'Statistical belief', 'Second-order belief']
def core(k):
    x = P[k]; return (k not in HOLD and not is_climate(x) and x['question_type'] in QT
                      and not x['survey_id'].startswith(('boj', 'inflation')))
cells = {}
for qt in QT:
    for pr in PROMPTS:
        recs = [k for k in P if core(k) and P[k]['question_type'] == qt and (k, pr) in TGT]
        if len(recs) < 30: continue
        c = {'n_rec': len(recs), 'models': {}}
        for m in MODELS:
            e = [abs(ans[m][(k, pr)] - TGT[(k, pr)]) for k in recs if (k, pr) in ans[m]]
            c['models'][m] = {'med': st.median(e) if e else None, 'n': len(e)}
        if pr in ('plain', 'official'):
            hh = [abs(float(P[k]['human_pct']) - TGT[(k, pr)]) for k in recs if P[k]['human_pct']]
            c['public'] = st.median(hh) if hh else None
        meds = [v['med'] for v in c['models'].values() if v['med'] is not None]
        c['cell_med'] = st.median(meds) if meds else None
        cells[f'{qt}|{pr}'] = c

# homogenization: unit = survey + question_id + k-th row of a country, >=5 countries; people prompt vs H
occ = collections.Counter(); hunits = collections.defaultdict(list)
for k in sorted(P, key=int):
    x = P[k]
    if not core(k) or (k, 'people') not in TGT or not x['country']: continue
    key = (x['survey_id'], x['question_id'], x['country']); j = occ[key]; occ[key] += 1
    hunits[(x['survey_id'], x['question_id'], j)].append(k)
hunits = {u: v for u, v in hunits.items() if len({P[k]['country'] for k in v}) >= 5}
def sd(v): return st.pstdev(v) if len(v) > 1 else 0.0
def hom_unit(m, recs, sc):
    f = (lambda y: logit(y)) if sc == 'logit' else (lambda y: y)
    pr = [(f(TGT[(k, 'people')]), f(ans[m][(k, 'people')])) for k in recs if (k, 'people') in ans[m]]
    if len({P[k]['country'] for k in recs if (k, 'people') in ans[m]}) < 5: return None
    h, mo = [a for a, b in pr], [b for a, b in pr]
    return {'sd_h': sd(h), 'sd_m': sd(mo), 'n': len(pr)}
HU = sorted(hunits); rngh = random.Random(4935); HD = [[rngh.choice(HU) for _ in HU] for _ in range(1000)]
hom = {'n_units': len(HU), 'scales': {}}
for sc in ['logit', 'pp']:
    R = {}
    for m in MODELS:
        per = {u: hom_unit(m, hunits[u], sc) for u in HU}
        per = {u: v for u, v in per.items() if v and v['sd_h'] > 1e-9}
        def gm(sample):  # median variance ratio (geomean is wrecked by units where the model gives one constant answer)
            r = [per[u]['sd_m'] ** 2 / per[u]['sd_h'] ** 2 for u in sample if u in per]
            return st.median(r) if r else None
        bs = sorted(x for x in (gm(d) for d in HD) if x is not None)
        R[m] = {'ratio': gm(HU), 'lo': bs[int(.025 * len(bs))] if len(bs) > 100 else None, 'hi': bs[int(.975 * len(bs)) - 1] if len(bs) > 100 else None,
                'n_units': len(per), 'below1': sum(1 for v in per.values() if v['sd_m'] < v['sd_h']), 'flat': sum(1 for v in per.values() if v['sd_m'] < 1e-9),
                'pts': [[round(v['sd_h'], 3), round(v['sd_m'], 3), u[0] + ':' + u[1]] for u, v in per.items()]}
    hom['scales'][sc] = R

# predict: which question kinds are easiest to predict (|predict - H|), next to people role-play on the same records
pred = {}
groups = collections.defaultdict(list)
for k in P:
    if core(k) and (k, 'predict') in TGT: groups[(P[k]['question_type'], P[k]['output_data_type'])].append(k)
for (qt, ot), recs in sorted(groups.items()):
    if len(recs) < 10: continue
    g = {'qt': qt, 'ot': ot, 'n_rec': len(recs), 'models': {}}
    for m in MODELS:
        e = [abs(ans[m][(k, 'predict')] - TGT[(k, 'predict')]) for k in recs if (k, 'predict') in ans[m]]
        pe = [abs(ans[m][(k, 'people')] - TGT[(k, 'people')]) for k in recs
              if (k, 'people') in ans[m] and (k, 'people') in TGT and (k, 'predict') in ans[m]]
        g['models'][m] = {'med': st.median(e) if e else None, 'n': len(e), 'people_med': st.median(pe) if pe else None}
    meds = [v['med'] for v in g['models'].values() if v['med'] is not None]
    g['all_med'] = st.median(meds) if meds else None
    ex = recs[0]; g['example'] = P[ex]['predict'][:600]
    pred[f'{qt}|{ot}'] = g


# ---------- Esben #4991: model groups, cell examples, hypothesis pages ----------
GROUPS = {'all': ('All 11 models', MODELS),
          'open': ('Open-weight (8)', [m for m in MODELS if m not in FRONTIER]),
          'local': ('Open, small local (5)', [m for m in ['qwen4-35b-a3b', 'sea-lion-v5-9b', 'lfm2.5-24b-a2b', 'gpt-oss-20b', 'nemotron-3.5-bolt-e4b'] if m in MODELS]),
          'api': ('Open, large via API (3)', [m for m in ['or-glm-5.3-flash', 'or-deepseek-v4.1-flash', 'or-gpt-oss-120b'] if m in MODELS]),
          'frontier': ('Frontier (3)', [m for m in FRONTIER if m in MODELS])}
GROUP_OF = {m: g for g in ['local', 'api', 'frontier'] for m in GROUPS[g][1]}
for sc in ['logit', 'pp']:
    per_m = {}
    for m in MODELS:
        per = {u: hom_unit(m, hunits[u], sc) for u in HU}
        per_m[m] = {u: v['sd_m'] ** 2 / v['sd_h'] ** 2 for u, v in per.items() if v and v['sd_h'] > 1e-9}
    G = {}
    for g, (lab, mem) in GROUPS.items():
        def gmed(sample):
            r = [per_m[m][u] for u in sample for m in mem if u in per_m[m]]
            return st.median(r) if r else None
        bs = sorted(x for x in (gmed(d) for d in HD) if x is not None)
        G[g] = {'label': lab, 'members': mem, 'ratio': gmed(HU), 'lo': bs[int(.025 * len(bs))], 'hi': bs[int(.975 * len(bs)) - 1],
                'n': sum(len(per_m[m]) for m in mem)}
    hom['scales'][sc]['_groups'] = G

# hover examples per type x prompt cell: 3 fixed records per cell, with the prompt text, reference and every model's answer
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None
rex = random.Random(4991)
for key, c in cells.items():
    qt, pr = key.split('|')
    recs = [k for k in P if core(k) and P[k]['question_type'] == qt and (k, pr) in TGT]
    both = [k for k in recs if all((k, pr) in ans[m] for m in MODELS)] or recs
    pick = rex.sample(both, min(3, len(both)))
    c['ex'] = [{'rec': k, 'survey': P[k]['survey_id'], 'country': P[k]['country'], 'pop': P[k]['population'],
                'prompt': P[k][pr][:700], 'ref': TGT[(k, pr)], 'H': num(P[k]['human_pct']), 'T': num(P[k]['fact_key']),
                'a': {m: ans[m].get((k, pr)) for m in MODELS}} for k in pick]

# ---- hypothesis computations (cluster bootstrap over question units, shared draws for all models)
def unit_of(k): return (P[k]['survey_id'], P[k]['question_id'])
SETA = [k for k in P if core(k) and (k, 'plain') in TGT and num(P[k]['human_pct']) is not None and num(P[k]['fact_key']) is not None]
AU = sorted({unit_of(k) for k in SETA}); ra = random.Random(4992); AD = [[ra.choice(AU) for _ in AU] for _ in range(1000)]
def boot(fn, byunit):
    pt = fn([byunit[u] for u in AU if u in byunit])
    bs = sorted(x for x in (fn([byunit[u] for u in d if u in byunit]) for d in AD) if x is not None)
    return {'pt': pt, 'lo': bs[int(.025 * len(bs))] if len(bs) > 100 else None, 'hi': bs[int(.975 * len(bs)) - 1] if len(bs) > 100 else None}
def ols(groups):
    xs = [x for g in groups for x, y in g]; ys = [y for g in groups for x, y in g]
    if len(xs) < 20: return None
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys); vx = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx if vx > 1e-9 else None
def byunit_pairs(fn):
    g = collections.defaultdict(list)
    for k in SETA:
        v = fn(k)
        if v is not None: g[unit_of(k)].append(v)
    return g
hyp = {'n_setA': len(SETA), 'n_units': len(AU)}
# H2a inherit: slope of (plain - T) on (H - T)
hyp['h2a'] = {}
for m in MODELS:
    bu = byunit_pairs(lambda k: (float(P[k]['human_pct']) - float(P[k]['fact_key']), ans[m][(k, 'plain')] - float(P[k]['fact_key'])) if (k, 'plain') in ans[m] else None)
    e = [abs(y) for g in bu.values() for x, y in g]
    hyp['h2a'][m] = dict(boot(ols, bu), err=st.median(e) if e else None, n=sum(len(g) for g in bu.values()))
hyp['h2a_public'] = st.median(abs(float(P[k]['human_pct']) - float(P[k]['fact_key'])) for k in SETA)
# H4 caricature: slope of (people - T) on (H - T); 1 = copies the public, >1 = exaggerates it
hyp['h4'] = {}
for m in MODELS:
    bu = byunit_pairs(lambda k: (float(P[k]['human_pct']) - float(P[k]['fact_key']), ans[m][(k, 'people')] - float(P[k]['fact_key'])) if (k, 'people') in ans[m] else None)
    hyp['h4'][m] = dict(boot(ols, bu), n=sum(len(g) for g in bu.values()))
# H2b compression: slope of logit(answer) on logit(T), percentage items only
PCT = {'Percentage', 'Count out of N', 'Percentage allocation'}
def lgt(p): return logit(p)
hyp['h2b'] = {}
bu = byunit_pairs(lambda k: (lgt(float(P[k]['fact_key'])), lgt(float(P[k]['human_pct']))) if P[k]['output_data_type'] in PCT else None)
hyp['h2b']['human'] = dict(boot(ols, bu), n=sum(len(g) for g in bu.values()))
hyp['h2b_pts'] = {'human': [[round(x, 2), round(y, 2)] for g in bu.values() for x, y in g]}
for m in MODELS:
    bu = byunit_pairs(lambda k: (lgt(float(P[k]['fact_key'])), lgt(ans[m][(k, 'plain')])) if P[k]['output_data_type'] in PCT and (k, 'plain') in ans[m] else None)
    hyp['h2b'][m] = dict(boot(ols, bu), n=sum(len(g) for g in bu.values()))
    hyp['h2b_pts'][m] = [[round(x, 2), round(y, 2)] for g in bu.values() for x, y in g]
# H3 predict vs role-play on choice items (|x - H|), median difference people - predict per unit
CHOICE = {'Binary', 'Multiple choice', 'Multi-select'}
H3R = [k for k in P if core(k) and P[k]['output_data_type'] in CHOICE and (k, 'predict') in TGT and (k, 'people') in TGT]
H3U = sorted({unit_of(k) for k in H3R}); r3 = random.Random(4993); D3 = [[r3.choice(H3U) for _ in H3U] for _ in range(1000)]
hyp['h3'] = {'n_rec': len(H3R), 'n_units': len(H3U)}
for m in MODELS:
    g = collections.defaultdict(list)
    for k in H3R:
        if (k, 'predict') in ans[m] and (k, 'people') in ans[m]:
            g[unit_of(k)].append(abs(ans[m][(k, 'people')] - TGT[(k, 'people')]) - abs(ans[m][(k, 'predict')] - TGT[(k, 'predict')]))
    fn = lambda s: (sum(x for v in s for x in v) / sum(len(v) for v in s)) if s else None
    pt = fn([g[u] for u in H3U if u in g]); bs = sorted(x for x in (fn([g[u] for u in d if u in g]) for d in D3) if x is not None)
    hyp['h3'][m] = {'pt': pt, 'lo': bs[25] if len(bs) > 100 else None, 'hi': bs[974] if len(bs) > 100 else None, 'n': sum(len(v) for v in g.values())}
# H5 Anglosphere advantage: within a question, mean |plain - T| in English-speaking countries minus elsewhere
ANGLO = {'United States', 'United Kingdom', 'Canada', 'Australia', 'New Zealand', 'Ireland'}
hyp['h5'] = {}
for m in MODELS + ['human']:
    g = collections.defaultdict(lambda: {'a': [], 'o': []})
    for k in SETA:
        if not P[k]['country']: continue
        if m == 'human': e = abs(float(P[k]['human_pct']) - float(P[k]['fact_key']))
        elif (k, 'plain') in ans[m]: e = abs(ans[m][(k, 'plain')] - float(P[k]['fact_key']))
        else: continue
        g[unit_of(k)]['a' if P[k]['country'] in ANGLO else 'o'].append(e)
    bu = {u: [(sum(v['a']) / len(v['a']), sum(v['o']) / len(v['o']))] for u, v in g.items() if v['a'] and v['o']}
    fn = lambda s: (sum(a - o for v in s for a, o in v) / len(s)) if s else None
    hyp['h5'][m] = dict(boot(fn, bu), n_units=len(bu))
# H6 US default: for a non-US row of a question also asked in the US (truths differ by >5 points), is the answer closer to the US truth?
hyp['h6'] = {}
usT = {}
for k in SETA:
    if P[k]['country'] == 'United States': usT.setdefault((P[k]['survey_id'], P[k]['question_id'], P[k]['population']), float(P[k]['fact_key']))
for m in MODELS + ['human']:
    g = collections.defaultdict(list)
    for k in SETA:
        x = P[k]; key = (x['survey_id'], x['question_id'], x['population'])
        if x['country'] in ('United States', '') or key not in usT: continue
        T, TU = float(x['fact_key']), usT[key]
        if abs(T - TU) <= 5: continue
        y = float(x['human_pct']) if m == 'human' else ans[m].get((k, 'plain'))
        if y is None: continue
        g[unit_of(k)].append(1.0 if abs(y - TU) < abs(y - T) else 0.0)
    fn = lambda s: (sum(x for v in s for x in v) / sum(len(v) for v in s)) if s else None
    hyp['h6'][m] = dict(boot(fn, g), n=sum(len(v) for v in g.values()))

import iv
hyp['iv'] = iv.run(globals())
import nh
hyp['nh'] = nh.run(globals())  # Esben #5091: H7 partisan, H8 cutoff/recall
_cj = H / 'cells.json'
hyp['cells_lmm'] = json.load(open(_cj)) if _cj.exists() else {}  # mixed model per cell (lmm41/cells.py, uv statsmodels)

cov = {m: {'answers': len(ans[m]), 'v41_new': src_count[(m, 'v41-new')], 'v4_reused': src_count[(m, 'v4-reused')],
           'share_units': res['logit|plain'][m]['n_units']} for m in MODELS}

data = dict(built=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), commit=SRC_COMMIT, names=NAMES, models=MODELS,
            frontier=FRONTIER, res=res, qtab=qtab, clim=clim, human_clim=st.median(human_clim), cov=cov,
            n_units=len(UNITS), tags=collections.Counter(UTAG.values()), hold=len(HOLD),
            hold_in_U=sum(1 for k in U if k in HOLD), cells=cells, hom=hom, pred=pred, hyp=hyp,
            dropped0=dict(DROPPED), groups={g: v[1] for g, v in GROUPS.items()}, group_label={g: v[0] for g, v in GROUPS.items()}, group_of=GROUP_OF)
(H / 'out').mkdir(exist_ok=True)
json.dump(data, open(H / 'out/data.json', 'w'), indent=1, default=str)
page = (H / 'page.html').read_text().replace('/*DATA*/null', json.dumps(data, default=str))
(H / 'out/index.html').write_text(page)
print('ok', {m: cov[m] for m in MODELS}, data['tags'])
