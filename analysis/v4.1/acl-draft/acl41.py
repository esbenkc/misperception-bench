"""ACL draft numbers on v4.1 (Tanya e93bf9d), 11 models, Nemotron bare-0 filter (Odin #5352 step 3).
One command: ./run.sh  -> analysis-v41.json, table2-v41.md, table-a7-v41.md, fig1-v41.png/.pdf
Reuses the dashboard loader and tests (../dash41/build.py) so the doc and the board cannot disagree.
Set A = core rows (no climate, no held, no band rows) with a plain target, H and T. Set C = choice items with both
people and predict. Never mixed in one number. Intervals: cluster bootstrap over question units, 1,000 shared draws;
H1 pooled over repeats (../dash41/reps.py). Main numbers = repeat 1; per-repeat ranges are in 'reps'."""
import json, math, pathlib, runpy, statistics as st, collections, sys, os, csv
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'dash41' if (H.parent / 'dash41').exists() else H.parent / 'code'
os.environ['REP'] = '1'; sys.path.insert(0, str(D))
G = runpy.run_path(str(D / 'build.py'))
P, ans, TGT, MODELS, NAMES, SETA, AU, AD, hyp, unit_of, boot, ols, lgt, PCT, H3R, FR = (G[k] for k in
    'P ans TGT MODELS NAMES SETA AU AD hyp unit_of boot ols lgt PCT H3R FRONTIER'.split())
data = json.load(open(D / 'out/data.json')); reps = data['reps']
Tn = lambda k: float(P[k]['fact_key']); Hn = lambda k: float(P[k]['human_pct'])
out = {'meta': {'commit': data['commit'], 'built': data['built'], 'seed': 4992, 'boot_draws': 1000, 'coverage': data['fstatus'],
                'nemotron_bare0_dropped': data['dropped0'], 'n_setA_records': len(SETA), 'n_setA_units': len(AU), 'n_setC_records': len(H3R),
                'bootstrap': 'cluster over question units, same draws for every model; H1 also over repeats',
                'answers': {m: data['cov'][m] for m in MODELS}}, 'models': {}, 'H1': {}, 'H2b': {}, 'reps': reps}
# reasoning tokens and route, from the run files
rt = {}
for m in FR:
    a = collections.defaultdict(list)
    for p in sorted(G['V5'].glob(f'{m}*.jsonl')):
        if 'pilot' in p.name: continue
        route = 'direct' if '.rep' in p.name and m != 'argon-4' else 'openrouter'   # Argon ran on OpenRouter only; Carbon on Google's API only
        for l in open(p):
            if not l.endswith('\n'): continue
            u = json.loads(l).get('usage') or {}
            x = (u.get('completion_tokens_details') or {}).get('reasoning_tokens', u.get('reasoning_tokens'))
            if x is not None: a[route].append(x)
    rt[m] = {r: {'mean': round(sum(v) / len(v), 1), 'n': len(v)} for r, v in a.items()}
out['meta']['reasoning_tokens_mean'] = rt
for m in MODELS:
    rows = [k for k in SETA if (k, 'plain') in ans[m]]
    A = dict(hyp['h2a'][m]); A = {'inherit_slope': A['pt'], 'slope_lo': A['lo'], 'slope_hi': A['hi'], 'plain_err': A['err'], 'n': A['n'],
                                 'human_err': st.median(abs(Hn(k) - Tn(k)) for k in rows) if rows else None}
    c = [k for k in H3R if (k, 'predict') in ans[m] and (k, 'people') in ans[m]]
    C = {'n': len(c), 'people_err': st.median(abs(ans[m][(k, 'people')] - TGT[(k, 'people')]) for k in c) if c else None,
         'predict_err': st.median(abs(ans[m][(k, 'predict')] - TGT[(k, 'predict')]) for k in c) if c else None, 'h3_diff': hyp['h3'][m]}
    src = {'v41-new': data['cov'][m]['v41_new'], 'v4-reused': data['cov'][m]['v4_reused']} if m in FR else {'tanya-v4.1': data['cov'][m]['answers']}
    out['models'][m] = {'name': NAMES[m], 'A': A, 'C': C, 'source': src}
out['public_err_setA'] = hyp['h2a_public']
# H1
for sc in ['logit', 'pp']:
    out['H1'][sc] = {m: {k: v for k, v in reps['hom'][sc][m].items()} for m in MODELS if m in reps['hom'][sc]}
out['H1']['n_units'] = data['hom']['n_units']
# H2b: slope b of logit(answer) on logit(T); difference from people on the same draws; fixed point
def h2b(sub, tag):
    R = {}
    def pairs(fn):
        g = collections.defaultdict(list)
        for k in sub:
            v = fn(k)
            if v is not None: g[unit_of(k)].append(v)
        return g
    def fit(groups):
        xs = [x for g in groups for x, y in g]; ys = [y for g in groups for x, y in g]
        if len(xs) < 20: return None
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys); vx = sum((x - mx) ** 2 for x in xs)
        if vx < 1e-9: return None
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx; return b, my - b * mx
    def fix(ba):
        if ba is None or abs(1 - ba[0]) < 1e-6: return None
        z = ba[1] / (1 - ba[0]); return 100 / (1 + math.exp(-z)) if abs(z) < 30 else None
    hu = pairs(lambda k: (lgt(Tn(k)), lgt(Hn(k))))
    def ci(v): v = sorted(x for x in v if x is not None); return [v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]] if len(v) > 100 else [None, None]
    hb = [fit([hu[u] for u in d if u in hu]) for d in AD]; h0 = fit([hu[u] for u in AU if u in hu])
    R['human'] = {'b': h0[0], 'ci': ci([x[0] for x in hb if x]), 'fix_pct': fix(h0), 'n': sum(len(v) for v in hu.values())}
    for m in MODELS:
        mu = pairs(lambda k: (lgt(Tn(k)), lgt(ans[m][(k, 'plain')])) if (k, 'plain') in ans[m] else None)
        m0 = fit([mu[u] for u in AU if u in mu])
        if not m0: continue
        hm = pairs(lambda k: (lgt(Tn(k)), lgt(Hn(k))) if (k, 'plain') in ans[m] else None)   # people on the model's own rows
        hm0 = fit([hm[u] for u in AU if u in hm]); mb, db = [], []
        for d in AD:
            a = fit([mu[u] for u in d if u in mu]); b = fit([hm[u] for u in d if u in hm])
            if a: mb.append(a[0])
            if a and b: db.append(a[0] - b[0])
        R[m] = {'b': m0[0], 'ci': ci(mb), 'diff_vs_human': m0[0] - hm0[0], 'diff_ci': ci(db), 'fix_model': fix(m0), 'fix_human': fix(hm0), 'n': sum(len(v) for v in mu.values())}
    out['H2b'][tag] = R
pct = [k for k in SETA if P[k]['output_data_type'] in PCT]
h2b(pct, 'setA_all'); h2b([k for k in pct if P[k]['question_type'] == 'Statistical belief'], 'setA_statistical_belief')
json.dump(out, open(H / 'analysis-v41.json', 'w'), indent=1, default=str)
# ---- tables
f = lambda v, d=1: '–' if v is None else f'{v:.{d}f}'
order = sorted(MODELS, key=lambda m: out['models'][m]['A']['inherit_slope'] if out['models'][m]['A']['inherit_slope'] is not None else 9)
part = set(data['partial'])
FILT = set(out['meta'].get('nemotron_bare0_dropped', {}))   # Odin #5688: bare-0 filter leaves under half of set A
mk = lambda m: '*' if m in part else ('‡' if m in FILT else '')
with open(H / 'table2-v41.md', 'w') as o:
    o.write(f"Table 2 on v4.1 @ {data['commit'][:7]}, repeat 1. * = partial run ({data['fstatus']}). ‡ = bare-0 answers removed, so n is under half of set A.\n\n| Model | λ % (A) [95%] | plain→T (A) | people→H (C) | predict→H (C) | n A / n C |\n|---|--:|--:|--:|--:|--:|\n")
    for m in order:
        A, C = out['models'][m]['A'], out['models'][m]['C']
        o.write(f"| {NAMES[m]}{mk(m)} | {A['inherit_slope'] * 100:.0f} [{A['slope_lo'] * 100:.0f}; {A['slope_hi'] * 100:.0f}] | {f(A['plain_err'])} | {f(C['people_err'])} | {f(C['predict_err'])} | {A['n']:,} / {C['n']:,} |\n")
    o.write(f"| Public (H vs T) | 100† | {f(out['public_err_setA'])} | – | – | {len(SETA):,} |\n")
with open(H / 'table-a7-v41.md', 'w') as o:
    o.write(f"Table A.7 on v4.1 @ {data['commit'][:7]}. H1: median variance ratio across countries (model people answers / H), pooled over repeats. H2b: slope b, set A share questions, repeat 1.\n\n| Model | H1 log-odds [95%] | reps | H1 points [95%] | H2b b [95%] | b − people [95%] | b, group sizes only |\n|---|--:|--:|--:|--:|--:|--:|\n")
    hb = out['H2b']['setA_all']; hs = out['H2b']['setA_statistical_belief']
    o.write(f"| People (H) | 1 | | 1 | {f(hb['human']['b'], 2)} [{f(hb['human']['ci'][0], 2)}; {f(hb['human']['ci'][1], 2)}] | | {f(hs['human']['b'], 2)} |\n")
    for m in MODELS:
        a = out['H1']['logit'].get(m); b = out['H1']['pp'].get(m); x = hb.get(m); s = hs.get(m)
        o.write(f"| {NAMES[m]}{mk(m)} | " + (f"{a['ratio']:.2f} [{a['lo']:.2f}; {a['hi']:.2f}] | {a['n_reps']} | {b['ratio']:.2f} [{b['lo']:.2f}; {b['hi']:.2f}]" if a else '– | – | –')
                + (f" | {x['b']:.2f} [{f(x['ci'][0], 2)}; {f(x['ci'][1], 2)}] | {x['diff_vs_human']:+.2f} [{f(x['diff_ci'][0], 2)}; {f(x['diff_ci'][1], 2)}]" if x else ' | – | –') + f" | {f(s['b'], 2) if s else '–'} |\n")
# ---- figure (Kulør's fig.py look; label placement is hers at the final run)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
pub = out['public_err_setA']
plt.rcParams.update({'font.family': 'serif', 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False})
fig, ax = plt.subplots(figsize=(3.3, 2.5), dpi=300)
ax.axhline(pub, color='#888', lw=0.8, ls=(0, (3, 2)), zorder=1); ax.text(1, pub + 0.5, f"public's error ({pub:.0f})", color='#666', fontsize=6.5)
LAB = {'Gemini 4 Argon': (5, 0, 'left'), 'Gemini 4 Carbon': (-5, 0, 'right'), 'Astra 6.3': (0, -7, 'center'), 'Opus 5.5': (5, 3, 'left'),
       'GLM': (-5, 0, 'right'), 'DeepSeek': (5, 3, 'left'), 'Nemotron': (-5, 0, 'right'), 'gpt-oss-120B': (5, 5, 'left'), 'Qwen4': (5, -4, 'left'),
       'SEA-LION': (-5, 0, 'right'), 'LFM2.5': (5, 5, 'left'), 'gpt-oss-20B': (5, -5, 'left')}
labs = []
for m in MODELS:
    A = out['models'][m]['A']
    if A['inherit_slope'] is None: continue
    x, y = A['inherit_slope'] * 100, A['plain_err']; c = '#b2182b' if y > pub else ('#6a4c93' if m in FR else '#2c5f8a')
    ax.plot([A['slope_lo'] * 100, A['slope_hi'] * 100], [y, y], color=c, lw=0.7, alpha=0.55, zorder=2)
    ax.scatter(x, y, s=14, color=c, zorder=3, facecolors='none' if m in part else c)
    dx, dy, ha = LAB.get(NAMES[m], (4, 3, 'left'))   # Kulør #5590: offset in points, per name, so near points split left/right/up/down
    labs.append(ax.annotate(NAMES[m] + mk(m), (x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va='center', fontsize=5.6, color=c, zorder=4, bbox=dict(fc='white', ec='none', pad=0.4, alpha=0.85)))
ax.scatter(0, 0, s=26, marker='s', color='black', zorder=3)
labs.append(ax.annotate('Truth', (0, 0), xytext=(0, 7), textcoords='offset points', ha='center', va='center', fontsize=7, weight='bold'))
ax.set_xlim(-14, 92); ax.set_ylim(-1, max(pub + 2, 12))
ax.set_xlabel('Public error the model repeats (λ, slope, %)'); ax.set_ylabel('Error vs. truth, plain (pts)')
fig.tight_layout(); fig.canvas.draw(); rr = fig.canvas.get_renderer(); bb = [t.get_window_extent(rr).expanded(1.02, 1.05) for t in labs]
hit = [(labs[i].get_text(), labs[j].get_text()) for i in range(len(bb)) for j in range(i + 1, len(bb)) if bb[i].overlaps(bb[j])]
assert not hit, f'figure labels overlap: {hit}'   # stop the build instead of shipping a collided figure
fig.savefig(H / 'fig1-v41.png'); fig.savefig(H / 'fig1-v41.pdf')
print(open(H / 'table2-v41.md').read()); print(open(H / 'table-a7-v41.md').read()); print(json.dumps(rt)); print(out['meta']['n_setA_records'], out['meta']['n_setA_units'], out['meta']['n_setC_records'])
