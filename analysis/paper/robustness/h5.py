"""Robustness check 3a: H5 English-speaking gap on v5 (Memory, |answer-H|), without the US and leaving out each English-speaking country in turn.
Also equal weight per country: per English-speaking country, mean over keys of (its error - mean of other countries in the key).
Run from the code root: python3 analysis/paper/robustness/h5.py  -> analysis/paper/robustness/h5.json"""
import json, pathlib, collections, os
OUT = pathlib.Path(__file__).resolve().parent / 'h5.json'
D = pathlib.Path(__file__).resolve().parents[3] / 'analysis' / 'v5' / 'code'; os.chdir(D)
src = open(D/'v5old.py').read().split('# H5:')[0]; __file__ = str(D/'v5old.py'); exec(src)
ANG0 = {"United States", "Great Britain", "United Kingdom", "Canada", "Australia", "New Zealand", "Ireland"}
f = lambda s: sum(x for _, x in s) / len(s) if s else None
def gap(m, ANG, getv):
    items = []
    for v in K:
        a = [abs(getv(u) - H(u)) for u in v if rows[u]["country"] in ANG and getv(u) is not None]
        o = [abs(getv(u) - H(u)) for u in v if rows[u]["country"] not in ANG0 and getv(u) is not None]
        if a and o: items.append((rows[v[0]]["question_id"], sum(a)/len(a) - sum(o)/len(o)))
    return dict(gap=round(f(items),2), ci=cboot(items, lambda it: it[0], f), n_keys=len(items), n_q=len({q for q,_ in items}))
present = collections.Counter(rows[u]["country"] for v in K for u in v if rows[u]["country"] in ANG0)
Rr = dict(countries=dict(present), models={})
for m in NUMM:
    g = lambda u, m=m: val(m, u, "memory")
    r = dict(all=gap(m, ANG0, g), no_us=gap(m, ANG0 - {"United States"}, g))
    r['per_country'] = {c: gap(m, {c}, g) for c in present}
    Rr['models'][m] = r
    print(m, 'all', r['all']['gap'], r['all']['ci'], '| noUS', r['no_us']['gap'], r['no_us']['ci'], r['no_us']['n_q'], '|', {c: (x['gap'], x['ci']) for c,x in r['per_country'].items()}, flush=True)
mu = {}
def flat(u):
    return None
json.dump(Rr, open(OUT,'w'), indent=1)
