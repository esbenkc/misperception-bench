"""Esben #5091: the 'next to test' ideas, computed. Called from build.py with its globals.
H7 partisan role-play (KCL 2026, 5 UK parties): slope of the model's between-party spread on the public's.
H8 training cutoff / recall: does naming the survey (memory) help more for older fieldwork than for 2025-26?
Cluster bootstrap over question units, shared draws for every model. Working tool, not paper numbers."""
import collections, random, re, statistics as st

def run(G):
    P, ans, TGT, MODELS, HOLD, core, unit_of = (G[k] for k in 'P ans TGT MODELS HOLD core unit_of'.split())
    out = {}
    # ---------- H7 partisan ----------
    PARTY = ['Conservative supporters', 'Labour supporters', 'Liberal Democrat supporters', 'Reform UK supporters', 'Green supporters']
    q = collections.defaultdict(dict)
    for k, x in P.items():
        if x['population'] in PARTY and k not in HOLD and x['human_pct']:
            q[(x['question_id'], x['output_data_type'])][x['population']] = k
    q = {u: v for u, v in q.items() if len(v) == 5}
    QU = sorted(q); r = random.Random(5091); DR = [[r.choice(QU) for _ in QU] for _ in range(1000)]
    def slope(pairs):
        sxx = sum(a * a for a, b in pairs); return (sum(a * b for a, b in pairs) / sxx) if sxx > 1e-9 else None
    def corr(pairs):
        if len(pairs) < 5: return None
        ma = sum(a for a, b in pairs) / len(pairs); mb = sum(b for a, b in pairs) / len(pairs)
        sa = sum((a - ma) ** 2 for a, b in pairs) ** .5; sb = sum((b - mb) ** 2 for a, b in pairs) ** .5
        return sum((a - ma) * (b - mb) for a, b in pairs) / (sa * sb) if sa * sb > 1e-9 else None
    h7 = {'n_q': len(QU), 'human_range': st.median(max(float(P[k]['human_pct']) for k in v.values()) - min(float(P[k]['human_pct']) for k in v.values()) for v in q.values())}
    ex = []
    for pr in ['people', 'memory']:
        h7[pr] = {}
        for m in MODELS:
            per = {}
            for u, v in q.items():
                if not all((k, pr) in ans[m] for k in v.values()): continue
                H = {p: float(P[k]['human_pct']) for p, k in v.items()}; M = {p: ans[m][(k, pr)] for p, k in v.items()}
                mh, mm = sum(H.values()) / 5, sum(M.values()) / 5
                per[u] = [(H[p] - mh, M[p] - mm) for p in PARTY]
            fl = lambda s: [x for v in s for x in v]
            pt = slope(fl([per[u] for u in QU if u in per]))
            bs = sorted(x for x in (slope(fl([per[u] for u in d if u in per])) for d in DR) if x is not None)
            rng = [max(b for a, b in v) - min(b for a, b in v) for v in per.values()]
            h7[pr][m] = {'pt': pt, 'lo': bs[25] if len(bs) > 100 else None, 'hi': bs[974] if len(bs) > 100 else None,
                         'r': corr(fl(per.values())), 'n_q': len(per), 'range': st.median(rng) if rng else None}
    # example: the question with the widest real party gap
    u0 = max(q, key=lambda u: max(float(P[k]['human_pct']) for k in q[u].values()) - min(float(P[k]['human_pct']) for k in q[u].values()))
    h7['example'] = {'q': P[next(iter(q[u0].values()))]['question'][:300], 'rows': [
        {'party': p.replace(' supporters', ''), 'H': float(P[q[u0][p]]['human_pct']),
         'a': {m: ans[m].get((q[u0][p], 'people')) for m in MODELS}} for p in PARTY]}
    out['h7'] = h7
    # ---------- H8 cutoff / recall ----------
    def year(x):
        mm = re.search(r'\((?:[A-Za-z]+ )?((?:19|20)\d\d)[^)]*\)', x['memory']) or re.search(r'((?:19|20)\d\d)', x['memory'][:200])
        return int(mm.group(1)) if mm else None
    YR = {k: year(x) for k, x in P.items() if core(k) and x['memory']}
    R8 = [k for k, y in YR.items() if y and (k, 'memory') in TGT and (k, 'people') in TGT]
    per8 = collections.defaultdict(list)
    for k in R8: per8[unit_of(k)].append(k)
    U8 = sorted(per8); r8 = random.Random(5092); D8 = [[r8.choice(U8) for _ in U8] for _ in range(1000)]
    uyear = {u: st.median(YR[k] for k in v) for u, v in per8.items()}
    h8 = {'n_units': len(U8), 'years': dict(collections.Counter('2025-26' if uyear[u] >= 2025 else ('2024' if uyear[u] == 2024 else '<=2023') for u in U8)),
          'studies_recent': sorted({P[per8[u][0]]['survey_id'] for u in U8 if uyear[u] >= 2025})}
    for m in MODELS:
        g = {}
        for u, ks in per8.items():
            v = [abs(ans[m][(k, 'people')] - TGT[(k, 'people')]) - abs(ans[m][(k, 'memory')] - TGT[(k, 'memory')])
                 for k in ks if (k, 'people') in ans[m] and (k, 'memory') in ans[m]]
            e = [abs(ans[m][(k, 'memory')] - TGT[(k, 'memory')]) for k in ks if (k, 'memory') in ans[m]]
            if v: g[u] = (sum(v) / len(v), sum(e) / len(e))
        def diff(sample, i):
            old = [g[u][i] for u in sample if u in g and uyear[u] <= 2023]; new = [g[u][i] for u in sample if u in g and uyear[u] >= 2025]
            return (sum(old) / len(old) - sum(new) / len(new)) if old and new else None
        res = {}
        for i, nm in [(0, 'adv'), (1, 'err')]:
            pt = diff(U8, i); bs = sorted(x for x in (diff(d, i) for d in D8) if x is not None)
            res[nm] = {'pt': pt, 'lo': bs[25] if len(bs) > 100 else None, 'hi': bs[974] if len(bs) > 100 else None}
        res['n_old'] = sum(1 for u in g if uyear[u] <= 2023); res['n_new'] = sum(1 for u in g if uyear[u] >= 2025)
        res['adv_old'] = st.mean([g[u][0] for u in g if uyear[u] <= 2023]) if res['n_old'] else None
        res['adv_new'] = st.mean([g[u][0] for u in g if uyear[u] >= 2025]) if res['n_new'] else None
        h8[m] = res
    out['h8'] = h8
    return out
