# Score 1 (skill on Predict vs survey share) on the v4.1 rows, and pooled with v5. No model calls.
# v4.1 answers load exactly as in analysis/v4.1/code/build.py (load41.py); v5 units load exactly as in bench.py.
# Run: python3 bench41.py   -> bench41.json
import json, re, collections, random, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; W = HERE
from load41 import ns
P, ans, TGT, NAMES = ns['P'], ns['ans'], ns['TGT'], ns['NAMES']
CLIMATE = re.compile(r'climate|eib_|meta_yale|unicef|sparkman|andre_2024|geiger|nber30265')
N2K = {v: k for k, v in NAMES.items()}
src = (W / 'bench.py').read_text().split("\nB = dict(")[0]
g5 = {'__file__': str(W / 'bench.py'), '__name__': 'b5'}
exec(compile(src, 'bench_head', 'exec'), g5)
RANKED, V5, C5, H5, Q5, flat5 = g5['RANKED'], g5['V'], g5['C'], g5['H'], g5['Q'], g5['flat']
ALL = g5['MODELS']

def flat41(k):
    x = P[k]; pr = x['predict']
    nopt = len(re.findall(r'(?m)^[A-Z]\) ', pr))
    if x['output_data_type'] in ('Multi-select', 'Number') or nopt < 2: return 50.0
    head = pr.split('to the following question')[0].split('for the following question')[0]
    nt = max(1, len(re.findall(r'“[^”]+”', head)))
    return 100.0 * min(nt, nopt) / nopt
PK = sorted(k for (k, p) in TGT if p == 'predict')
def A(m, k): return ans[N2K[m]].get((k, 'predict'))
def units41(climate):
    base = [k for k in PK if climate or not CLIMATE.search(P[k]['survey_id'])]
    return base, [k for k in base if all(A(m, k) is not None for m in RANKED)]
Q41 = lambda k: 'v41|' + P[k]['survey_id'] + '|' + P[k]['question_id']

def boot(us, q, f, n=1000, seed=8142):
    by = collections.defaultdict(list)
    for u in us: by[q(u)].append(u)
    qs = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n): out.append(f([u for qq in rng.choices(qs, k=len(qs)) for u in by[qq]]))
    out.sort(); return [round(out[int(.025 * n)], 1), round(out[int(.975 * n) - 1], 1)]
def blk(us, q, e, ef):
    S = lambda a, s: sum(a[u] for u in s) / len(s)
    return dict(n=len(us), n_q=len({q(u) for u in us}), mae=round(S(e, us), 2), flat_mae=round(S(ef, us), 2),
                skill_flat=round(100 * (1 - S(e, us) / S(ef, us)), 1), skill_flat_ci=boot(us, q, lambda s: 100 * (1 - S(e, s) / S(ef, s))))
out = dict(source='v4.1 (analysis/v4.1/code loader, repeat 1) + v5 (bench.py loader, repeat 1)', prompt='predict', models={})
for tag, clim in (('v41', False), ('v41_with_climate', True)):
    base, C = units41(clim)
    ef = {k: abs(flat41(k) - TGT[(k, 'predict')]) for k in base}
    out[tag + '_units'] = dict(scorable=len(base), common=len(C), questions=len({Q41(k) for k in C}),
                               surveys=len({P[k]['survey_id'] for k in C}), countries=len({P[k]['country'] for k in C}),
                               types=dict(collections.Counter(P[k]['question_type'] + ' / ' + P[k]['output_data_type'] for k in C)),
                               flat_values=dict(collections.Counter(round(flat41(k), 1) for k in C)),
                               coverage={m: sum(A(m, k) is not None for k in base) for m in ALL})
    for m in ALL:
        d = out['models'].setdefault(m, {})
        if m in RANKED:
            d[tag] = blk(C, Q41, {k: abs(A(m, k) - TGT[(k, 'predict')]) for k in C}, ef)
        else:
            own = [k for k in base if A(m, k) is not None]
            d[tag] = dict(ranked=False, own=blk(own, Q41, {k: abs(A(m, k) - TGT[(k, 'predict')]) for k in own}, ef) if own else None)
            sub = [k for k in C if A(m, k) is not None]
            d[tag]['same_units'] = {x: dict(n=len(sub), mae=round(sum(abs(A(x, k) - TGT[(k, 'predict')]) for k in sub) / len(sub), 2)) for x in [m] + RANKED} if sub else None
    if not clim:
        # baselines on the common units: other-country mean of the same question; "everyone answers correctly" does not apply (target = share picking the named option)
        byq = collections.defaultdict(list)
        for k in C: byq[Q41(k)].append(k)
        L = [k for k in C if len(byq[Q41(k)]) > 1]
        loo = {k: sum(TGT[(x, 'predict')] for x in byq[Q41(k)] if x != k) / (len(byq[Q41(k)]) - 1) for k in L}
        el = sum(abs(loo[k] - TGT[(k, 'predict')]) for k in L) / len(L)
        out['v41_other_country'] = dict(n=len(L), n_q=len({Q41(k) for k in L}), mae=round(el, 2),
                                        model_mae_same_units={m: round(sum(abs(A(m, k) - TGT[(k, 'predict')]) for k in L) / len(L), 2) for m in RANKED})
        # pooled: v5 leaderboard units + v4.1 common units, unit-weighted; and the mean of the two release scores
        U = [('5', u) for u in C5] + [('4', k) for k in C]
        qq = lambda t: Q5(t[1]) if t[0] == '5' else Q41(t[1])
        efp = {t: (abs(flat5(t[1]) - H5(t[1])) if t[0] == '5' else ef[t[1]]) for t in U}
        for m in RANKED:
            e = {t: (abs(V5[m][t[1]] - H5(t[1])) if t[0] == '5' else abs(A(m, t[1]) - TGT[(t[1], 'predict')])) for t in U}
            out['models'][m]['pooled'] = blk(U, qq, e, efp)
            u5 = [t for t in U if t[0] == '5']; u4 = [t for t in U if t[0] == '4']
            sk = lambda s: 100 * (1 - sum(e[t] for t in s) / sum(efp[t] for t in s))
            out['models'][m]['v5_check'] = round(sk(u5), 1)
            out['models'][m]['mean_of_releases'] = round((sk(u5) + sk(u4)) / 2, 1)
def order(key): return sorted(RANKED, key=lambda m: -out['models'][m][key]['skill_flat'] if isinstance(out['models'][m][key], dict) else -out['models'][m][key])
out['rank'] = dict(v5=sorted(RANKED, key=lambda m: -out['models'][m]['v5_check']), v41=order('v41'), pooled=order('pooled'),
                   v41_by_raw_error=sorted(RANKED, key=lambda m: out['models'][m]['v41']['mae']))
json.dump(out, open(HERE / 'bench41.json', 'w'), indent=1, ensure_ascii=False)
for k in ('v41_units', 'v41_with_climate_units', 'v41_other_country', 'rank'): print(k, json.dumps(out[k], ensure_ascii=False))
for m in ALL:
    d = out['models'][m]; print(m, json.dumps(d, ensure_ascii=False))
