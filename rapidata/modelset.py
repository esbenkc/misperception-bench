#  : one model set per run for the pilot scorers. SET=old (default) = the 6 models of /, unchanged.
# SET=all = the 6 old models + every slug in models/all/out/<block>/ that covers >= MINCOV of the units.
# Names, tier and main-benchmark Score 1 for new slugs come only from models/all/meta.json (from 's list), never typed here.
import os, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.environ.get('SET', 'old'); MINCOV = float(os.environ.get('MINCOV', '0.95'))
OLD_NAME = {'argon-4':'Gemini 4 Argon','opus-5.5':'Opus 5.5','astra-6.3':'Astra 6.3','or-deepseek-v4.1-flash':'DeepSeek','or-glm-5.3-flash':'GLM','or-gpt-oss-120b':'gpt-oss-120B'}
OLD_FR = ['argon-4','opus-5.5','astra-6.3']
OLD_DIR = {'b1': os.path.join(HERE,'models/out'), 'b2': os.path.join(HERE,'models/b2/out')}
def meta():
    p = os.path.join(HERE,'models/all/meta.json')
    return json.load(open(p)) if os.path.exists(p) else {}
def load(block, units):
    """Returns (M, info, excluded). M[slug] = {unit: values}; info[slug] = dict(name, tier, src). tier None = unknown (kept out of E1)."""
    M, info, exc = {}, {}, {}
    for f in glob.glob(os.path.join(OLD_DIR[block], '*.jsonl')):
        s = os.path.basename(f)[:-6]
        if s not in OLD_NAME: continue
        R = [json.loads(l) for l in open(f)]
        if R: M[s] = {r['id']: r['values'] for r in R}; info[s] = dict(name=OLD_NAME[s], tier='frontier' if s in OLD_FR else 'open', src='old')
    if SET == 'all':
        mt = meta()
        for f in sorted(glob.glob(os.path.join(HERE, 'models/all/out', block, '*.jsonl'))):
            s = os.path.basename(f)[:-6]; R = [json.loads(l) for l in open(f)]
            d = {r['id']: r['values'] for r in R if r.get('values')}
            m = mt.get(s, {}); name = m.get('name', s)
            if any(i['name'] == name for i in info.values()): exc[s] = 'duplicate of an old model'; continue
            cov = sum(1 for u in units if d.get(u)) / len(units)
            if cov < MINCOV: exc[s] = f'coverage {cov:.0%} < {MINCOV:.0%}'; continue
            M[s] = d; info[s] = dict(name=name, tier=m.get('tier'), src='all', main_skill=m.get('main_skill'), v41_skill=m.get('v41_skill'))
    return M, info, exc
SUFFIX = '' if SET == 'old' else '_' + SET

def old_same_set():
    """SET=all: Score 1 of the 6 old models on 's NEW common unit set (/meta-for-.json), so E2 compares one unit set."""
    p = os.path.join(HERE,'models/all/meta_old_same_set.json')
    return json.load(open(p)) if os.path.exists(p) else {}
