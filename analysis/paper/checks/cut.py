"""does Score 1 skill on v5 depend on whether the survey year is before or after the model's release?
No model calls. Units: the 4,356 common v5 units of the 50 ranked models. Release date: the OpenRouter creation date in
fig1-all.json (41 new models; the 9 first-run models have no date in the file and are left out of the split).
A unit is 'after release' for a model when survey_year > release year. Writes cut.json in this folder."""
import sys, json, collections, pathlib, re
HERE0 = pathlib.Path(__file__).resolve().parent; W0 = HERE0.parent
sys.path.insert(0, str(W0 / 'all-models'))
from load import *
import numpy as np
OUT = HERE0 / 'cut.json'
BA = json.load(open(W0 / 'all-models/bench-all.json'))
F1 = json.load(open(W0 / 'all-models/fig1-all.json'))['rows']
NAME = {(r.get('slug') or r['name']): r['name'] for r in F1}
DATE = {(r.get('slug') or r['name']): r.get('date') for r in F1}
RANKED = BA['ranked']; V = {}
for m in RANKED:
    if BA['models'][m]['source'] == 'paper': V[m] = V5[m]
    else: V[m], _, _ = load(m)
C5 = [u for u in U if all(V[m][u] is not None for m in RANKED)]
assert len(C5) == 4356, len(C5)
yr = lambda u: int(rows[u]['survey_year']) if rows[u]['survey_year'].isdigit() else None
ef = {u: abs(flat5(u) - H5(u)) for u in C5}
def sk(m, us): return 100 * (1 - sum(abs(V[m][u] - H5(u)) for u in us) / sum(ef[u] for u in us))
def mae(m, us): return sum(abs(V[m][u] - H5(u)) for u in us) / len(us)
bins = collections.defaultdict(list)
for u in C5: bins[yr(u)].append(u)
D = dict(what=__doc__, units=len(C5), year_counts={str(k): len(v) for k, v in sorted(bins.items(), key=lambda x: str(x[0]))},
         studies_by_year={str(k): collections.Counter(rows[u]['study'] for u in v).most_common(4) for k, v in bins.items()}, models={})
Y = sorted(k for k in bins if k)
B = {'<=2023': [u for u in C5 if yr(u) and yr(u) <= 2023], '2024': bins.get(2024, []), '2025': bins.get(2025, []), '2026': bins.get(2026, [])}
rng = np.random.default_rng(9755)
def boot_diff(m, a, b, n=1000):
    qa = collections.defaultdict(list); qb = collections.defaultdict(list)
    for u in a: qa[Q5(u)].append(u)
    for u in b: qb[Q5(u)].append(u)
    ka, kb = sorted(qa), sorted(qb); r = []
    for _ in range(n):
        sa = [u for i in rng.integers(0, len(ka), len(ka)) for u in qa[ka[i]]]; sb = [u for i in rng.integers(0, len(kb), len(kb)) for u in qb[kb[i]]]
        r.append(sk(m, sb) - sk(m, sa))
    r.sort(); return [round(r[25], 1), round(r[974], 1)]
for m in RANKED:
    d = DATE.get(m); ry = int(d[:4]) if d else None
    x = dict(name=NAME.get(m, m), release=d, by_bin={b: dict(n=len(us), skill=round(sk(m, us), 1), mae=round(mae(m, us), 2)) for b, us in B.items()})
    if ry:
        aft = [u for u in C5 if yr(u) and yr(u) > ry]; bef = [u for u in C5 if yr(u) and yr(u) <= ry]
        x['after_release'] = dict(n=len(aft), n_q=len({Q5(u) for u in aft}), skill=round(sk(m, aft), 1) if len(aft) >= 30 else None)
        x['upto_release'] = dict(n=len(bef), skill=round(sk(m, bef), 1))
    x['drop_2025_to_2026'] = round(x['by_bin']['2026']['skill'] - x['by_bin']['2025']['skill'], 1)
    D['models'][m] = x
# group contrast: models released in 2025 or earlier (2026 surveys are after release) vs released in the second half of 2026
early = [m for m in RANKED if DATE.get(m) and DATE[m] < '2026-01-01']; late = [m for m in RANKED if DATE.get(m) and DATE[m] >= '2026-07-01']
def gdrop(ms, a, b): return float(np.mean([sk(m, b) - sk(m, a) for m in ms]))
def gboot(n=1000):
    qa = collections.defaultdict(list); qb = collections.defaultdict(list)
    for u in B['2025']: qa[Q5(u)].append(u)
    for u in B['2026']: qb[Q5(u)].append(u)
    ka, kb = sorted(qa), sorted(qb); r = []
    for _ in range(n):
        sa = [u for i in rng.integers(0, len(ka), len(ka)) for u in qa[ka[i]]]; sb = [u for i in rng.integers(0, len(kb), len(kb)) for u in qb[kb[i]]]
        r.append(gdrop(early, sa, sb) - gdrop(late, sa, sb))
    r.sort(); return [round(r[25], 1), round(r[974], 1)]
D['contrast'] = dict(early=[NAME[m] for m in early], late=[NAME[m] for m in late],
    early_drop=round(gdrop(early, B['2025'], B['2026']), 1), late_drop=round(gdrop(late, B['2025'], B['2026']), 1),
    early_skill_2026=round(float(np.mean([sk(m, B['2026']) for m in early])), 1), late_skill_2026=round(float(np.mean([sk(m, B['2026']) for m in late])), 1),
    early_skill_2025=round(float(np.mean([sk(m, B['2025']) for m in early])), 1), late_skill_2025=round(float(np.mean([sk(m, B['2025']) for m in late])), 1))
D['contrast']['diff_early_minus_late'] = round(D['contrast']['early_drop'] - D['contrast']['late_drop'], 1)
D['contrast']['diff_ci'] = gboot()
D['q_2026'] = len({Q5(u) for u in B['2026']}); D['q_2025'] = len({Q5(u) for u in B['2025']})
json.dump(D, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(D['year_counts']); print(D['studies_by_year'])
for m in RANKED:
    x = D['models'][m]; print(x['name'], x['release'], {b: v['skill'] for b, v in x['by_bin'].items()}, x.get('after_release'))
print(json.dumps(D['contrast'], indent=1))
