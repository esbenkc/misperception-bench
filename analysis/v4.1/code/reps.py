"""Odin #5352: pool the 5 repeats. Interval over questions AND repeats: resample question units (shared draws for
every model), and for each drawn unit pick one of its repeats at random. Frontier v4.1-new rows exist at repeat 1 only
(one_rep_share says how much of a model's H1 rows that is)."""
import json, random, statistics as st

def combine(out, MODELS):
    R = {}
    for r in '12345':
        p = out / f'data.rep{r}.json'
        if p.exists(): R[r] = json.load(open(p))
    base = R['1']['cov']
    def real(r, m):   # a repeat counts for a model only if it holds 80%+ of the model's repeat-1 answers (Gemini has v4 repeat 0 only)
        return m in R[r]['cov'] and R[r]['cov'][m]['answers'] >= 0.8 * base[m]['answers']
    res = {'reps': sorted(R), 'hom': {}, 'h2a': {}, 'h7': {}}
    for sc in ['logit', 'pp']:
        res['hom'][sc] = {}
        units = sorted({p[3] for r in R for m in MODELS for p in R[r]['hom'][sc].get(m, {}).get('pts', [])})
        rng = random.Random(5352); draws = [[(rng.choice(units), rng.random()) for _ in units] for _ in range(1000)]
        for m in MODELS:
            per = {}   # unit -> list of ratios, one per repeat that has it
            per_rep = {}
            for r in sorted(R):
                if not real(r, m): per_rep[r] = None; continue
                rr = []
                for h, mo, _, u in R[r]['hom'][sc].get(m, {}).get('pts', []):
                    per.setdefault(u, []).append(mo ** 2 / h ** 2); rr.append(mo ** 2 / h ** 2)
                per_rep[r] = round(st.median(rr), 3) if rr else None
            allr = [x for v in per.values() for x in v]
            if not allr: continue
            bs = []
            for d in draws:
                s = [per[u][int(q * len(per[u]))] for u, q in d if u in per]
                if s: bs.append(st.median(s))
            bs.sort()
            res['hom'][sc][m] = {'ratio': st.median(allr), 'lo': bs[int(.025 * len(bs))], 'hi': bs[int(.975 * len(bs)) - 1], 'n_units': len(per),
                                 'n_reps': sum(1 for v in per_rep.values() if v is not None), 'per_rep': per_rep,
                                 'one_rep_share': R[sorted(R)[0]]['hom'][sc].get(m, {}).get('one_rep_share')}
    for key in ['h2a', 'h7']:
        for m in MODELS:
            v = [(r, R[r][key][m]) for r in sorted(R) if real(r, m) and (R[r][key] or {}).get(m) and R[r][key][m].get('pt') is not None]
            if v: res[key][m] = {'mean': sum(x['pt'] for _, x in v) / len(v), 'min': min(x['pt'] for _, x in v), 'max': max(x['pt'] for _, x in v),
                                 'per_rep': {r: round(x['pt'], 3) for r, x in v}, 'ci_union': [min(x['lo'] for _, x in v if x['lo'] is not None), max(x['hi'] for _, x in v if x['hi'] is not None)]}
    return res
