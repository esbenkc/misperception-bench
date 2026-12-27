"""Esben #5033: one hypothesis per independent variable (model, country, question type, study, prompt).
Called from build.py with its globals. Outcome err = |answer - reference| (T for plain/official, H for memory/people/predict).
Variance decomposition: OLS on dummies for all five variables; 'alone' R2 per variable and 'unique' drop-one dR2.
Cluster bootstrap over question units via per-unit X'X sums (same draws for every quantity)."""
import numpy as np, warnings, collections, random, statistics as st

def run(G):
    warnings.filterwarnings('ignore', category=RuntimeWarning)  # numpy+Accelerate matmul warns spuriously; checked with finite asserts
    P, ans, TGT, MODELS, core, unit_of, num, NAMES, FRONTIER, GROUP_OF, SETA = (G[k] for k in
        'P ans TGT MODELS core unit_of num NAMES FRONTIER GROUP_OF SETA'.split())
    rows = []
    for m in MODELS:
        for (k, pr), y in ans[m].items():
            if k in P and core(k) and (k, pr) in TGT:
                x = P[k]; rows.append((m, pr, x['question_type'], x['survey_id'], x['country'] or 'NA', unit_of(k), abs(y - TGT[(k, pr)])))
    VARS = ['model', 'prompt', 'qtype', 'study', 'country']
    levels = {v: sorted({r[i] for r in rows}) for i, v in enumerate(VARS)}
    cols, idx = ['(int)'], {}
    for i, v in enumerate(VARS):
        idx[v] = []
        for lv in levels[v][1:]: idx[v].append(len(cols)); cols.append((v, lv))
    pos = {c: j for j, c in enumerate(cols)}
    n, p = len(rows), len(cols)
    X = np.zeros((n, p), np.float64); X[:, 0] = 1; y = np.array([r[6] for r in rows])
    for i, r in enumerate(rows):
        for vi, v in enumerate(VARS):
            j = pos.get((v, r[vi]))
            if j is not None: X[i, j] = 1
    assert np.isfinite(y).all() and np.isfinite(X).all()
    units = sorted({r[5] for r in rows}); uix = {u: i for i, u in enumerate(units)}
    ui = np.array([uix[r[5]] for r in rows])
    XtX = np.zeros((len(units), p, p)); Xty = np.zeros((len(units), p)); yy = np.zeros(len(units)); nn = np.zeros(len(units)); sy = np.zeros(len(units))
    order = np.argsort(ui, kind='stable'); bounds = np.searchsorted(ui[order], np.arange(len(units) + 1))
    for u in range(len(units)):
        s = order[bounds[u]:bounds[u + 1]]; Xu, yu = X[s], y[s]
        XtX[u] = Xu.T @ Xu; Xty[u] = Xu.T @ yu; yy[u] = yu @ yu; nn[u] = len(s); sy[u] = yu.sum()
    sets = {'full': list(range(p))}
    for v in VARS:
        sets['drop_' + v] = [j for j in range(p) if j not in idx[v]]
        sets['only_' + v] = [0] + idx[v]
    def fit(w):
        A = np.tensordot(w, XtX, 1); b = np.tensordot(w, Xty, 1); Y2 = w @ yy; N = w @ nn; SY = w @ sy
        sst = Y2 - SY * SY / N; out = {}
        for name, c in sets.items():
            cc = np.array(c); beta = np.linalg.lstsq(A[np.ix_(cc, cc)], b[cc], rcond=None)[0]
            out[name] = 1 - (Y2 - beta @ b[cc]) / sst
            if name == 'full': out['_beta'] = beta
        return out
    base = fit(np.ones(len(units))); assert np.isfinite(base['_beta']).all(), 'non-finite beta'
    rng = random.Random(5033); B = 300
    W = np.zeros((B, len(units)))
    for d in range(B):
        for _ in units: W[d, rng.randrange(len(units))] += 1
    boots = [fit(W[d]) for d in range(B)]
    def ci(f):
        v = sorted(f(o) for o in boots); return [v[int(.025 * B)], v[int(.975 * B) - 1]]
    dec = {}
    for v in VARS:
        dec[v] = {'alone': base['only_' + v], 'alone_ci': ci(lambda o: o['only_' + v]),
                  'unique': base['full'] - base['drop_' + v], 'unique_ci': ci(lambda o: o['full'] - o['drop_' + v]),
                  'levels': len(levels[v])}
    dec['_full'] = {'r2': base['full'], 'ci': ci(lambda o: o['full']), 'n': n, 'units': len(units)}
    # model effects (points vs GLM, controlling for prompt, type, study, country)
    ref = levels['model'][0]; meff = {ref: {'pt': 0.0, 'lo': 0.0, 'hi': 0.0}}
    for m in levels['model'][1:]:
        j = pos[('model', m)]; v = sorted(o['_beta'][j] for o in boots)
        meff[m] = {'pt': base['_beta'][j], 'lo': v[int(.025 * B)], 'hi': v[int(.975 * B) - 1]}
    # re-centre on the open-model mean so the reference is not one arbitrary model
    openm = [m for m in MODELS if m not in FRONTIER]; c0 = st.mean(meff[m]['pt'] for m in openm)
    bo = {m: [] for m in MODELS}
    for o in boots:
        e = {m: (o['_beta'][pos[('model', m)]] if m != ref else 0.0) for m in MODELS}; cc = st.mean(e[m] for m in openm)
        for m in MODELS: bo[m].append(e[m] - cc)
    model_eff = {}
    for m in MODELS:
        v = sorted(bo[m]); model_eff[m] = {'pt': meff[m]['pt'] - c0, 'lo': v[int(.025 * B)], 'hi': v[int(.975 * B) - 1], 'n': sum(1 for r in rows if r[0] == m)}
    gsz = {}
    for g in ['local', 'api', 'frontier']:
        mem = [m for m in MODELS if GROUP_OF.get(m) == g]
        vals = [st.mean(bo[m][d] for m in mem) for d in range(B)]; vals.sort()
        gsz[g] = {'pt': st.mean(model_eff[m]['pt'] for m in mem), 'lo': vals[int(.025 * B)], 'hi': vals[int(.975 * B) - 1]}
    # study: mean residual by study from the model without study (what study adds beyond type, prompt, model, country)
    cc = np.array(sets['drop_study']); beta = np.linalg.lstsq(XtX.sum(0)[np.ix_(cc, cc)], Xty.sum(0)[cc], rcond=None)[0]
    res = y - X[:, cc] @ beta; sres = collections.defaultdict(list)
    for r, e in zip(rows, res): sres[r[3]].append(e)
    study = sorted(({'study': s, 'resid': float(np.mean(v)), 'n': len(v)} for s, v in sres.items() if len(v) >= 200), key=lambda d: d['resid'])

    # ---- directional tests per variable (cluster bootstrap over question units, 1,000 shared draws)
    def bootu(byu, fn, seed):
        U = sorted(byu); r = random.Random(seed); D = [[r.choice(U) for _ in U] for _ in range(1000)]
        pt = fn([byu[u] for u in U]); bs = sorted(x for x in (fn([byu[u] for u in d]) for d in D) if x is not None)
        return {'pt': pt, 'lo': bs[25] if len(bs) > 500 else None, 'hi': bs[974] if len(bs) > 500 else None, 'n_units': len(U), 'n': sum(len(v) for v in byu.values())}
    mean = lambda s: (sum(x for v in s for x in v) / sum(len(v) for v in s)) if s and sum(len(v) for v in s) else None
    # prompt A: official vs plain (both vs T), paired per record. >0 = official lowers the error
    pa = {}
    for m in MODELS:
        g = collections.defaultdict(list)
        for k in P:
            if core(k) and (k, 'plain') in ans[m] and (k, 'official') in ans[m] and (k, 'plain') in TGT and (k, 'official') in TGT:
                g[unit_of(k)].append(abs(ans[m][(k, 'plain')] - TGT[(k, 'plain')]) - abs(ans[m][(k, 'official')] - TGT[(k, 'official')]))
        pa[m] = bootu(g, mean, 50331) if g else {'pt': None}
    # prompt B: memory (survey named) vs people (role-play), both vs H. >0 = memory closer to what people said
    pb = {}
    for m in MODELS:
        g = collections.defaultdict(list)
        for k in P:
            if core(k) and (k, 'memory') in ans[m] and (k, 'people') in ans[m] and (k, 'memory') in TGT and (k, 'people') in TGT:
                g[unit_of(k)].append(abs(ans[m][(k, 'people')] - TGT[(k, 'people')]) - abs(ans[m][(k, 'memory')] - TGT[(k, 'memory')]))
        pb[m] = bootu(g, mean, 50332) if g else {'pt': None}
    # question type: models' edge over the public (median |plain-T| / median |H-T|) on Statistical vs Second-order. >0 = edge smaller on second-order
    qt = {}
    def ratio_diff(s):
        a = {'Statistical belief': ([], []), 'Second-order belief': ([], [])}
        for v in s:
            for t, me, he in v: a[t][0].append(me); a[t][1].append(he)
        try:
            r = {t: st.median(x[0]) / st.median(x[1]) for t, x in a.items()}
        except (st.StatisticsError, ZeroDivisionError): return None
        return r['Second-order belief'] - r['Statistical belief']
    qt_lvl = {}
    for m in MODELS:
        g = collections.defaultdict(list)
        for k in SETA:
            t = P[k]['question_type']
            if t in ('Statistical belief', 'Second-order belief') and (k, 'plain') in ans[m]:
                T = float(P[k]['fact_key']); g[unit_of(k)].append((t, abs(ans[m][(k, 'plain')] - T), abs(float(P[k]['human_pct']) - T)))
        types = {t for v in g.values() for t, _, _ in v}
        qt[m] = bootu(g, ratio_diff, 50333) if len(types) == 2 else {'pt': None}
        lv = {}
        for t in ('Statistical belief', 'Second-order belief'):
            me = [e for v in g.values() for tt, e, _ in v if tt == t]; he = [h for v in g.values() for tt, _, h in v if tt == t]
            lv[t] = {'model': st.median(me) if me else None, 'public': st.median(he) if he else None, 'n': len(me)}
        qt_lvl[m] = lv
    # country: do models misjudge the same countries the public misjudges? country effects = mean of (error - question mean error),
    # for model |plain-T| and public |H-T|; Pearson r across countries with >= 15 records. >0 = same countries
    cr = {}
    for m in MODELS:
        g = collections.defaultdict(list)
        for k in SETA:
            if P[k]['country'] and (k, 'plain') in ans[m]:
                T = float(P[k]['fact_key']); g[unit_of(k)].append((P[k]['country'], abs(ans[m][(k, 'plain')] - T), abs(float(P[k]['human_pct']) - T)))
        g = {u: v for u, v in g.items() if len({c for c, _, _ in v}) >= 3}
        def corr(s):
            cm, ch = collections.defaultdict(list), collections.defaultdict(list)
            for v in s:
                mm = sum(e for _, e, _ in v) / len(v); mh = sum(h for _, _, h in v) / len(v)
                for c, e, h in v: cm[c].append(e - mm); ch[c].append(h - mh)
            cs = [c for c in cm if len(cm[c]) >= 15]
            if len(cs) < 8: return None
            a = [sum(cm[c]) / len(cm[c]) for c in cs]; b = [sum(ch[c]) / len(ch[c]) for c in cs]
            ma, mb = sum(a) / len(a), sum(b) / len(b); va = sum((x - ma) ** 2 for x in a); vb = sum((x - mb) ** 2 for x in b)
            return sum((x - ma) * (z - mb) for x, z in zip(a, b)) / (va * vb) ** .5 if va > 0 and vb > 0 else None
        cr[m] = bootu(g, corr, 50334) if g else {'pt': None}
    return {'dec': dec, 'model_eff': model_eff, 'model_groups': gsz, 'study': study, 'prompt_official': pa,
            'prompt_memory': pb, 'qtype': qt, 'qtype_levels': qt_lvl, 'country': cr, 'vars': VARS}
