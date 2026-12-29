"""Gap slope: does the model's role-play of the public move with the public's error?
gap = (people answer - plain answer), public error = (H - T). The slope is OLS of the gap on the public error.
Set A of v4.1 (rows with plain target, H and T), cluster bootstrap over questions with the 1,000 draws (AD) of ../code/build.py.
Loads the data-loading part of ../code/build.py (up to the H2b block); nothing is written outside this folder.

  python gapslope.py raw        -> gap.json            raw slope and direction share, repeat 1
  python gapslope.py adj        -> gap-adj.json        raw, cubic-adjusted and linear-adjusted slope, repeat 1
  python gapslope.py reps REP   -> gap-rep{REP}.json   cubic-adjusted slope on repeat REP (1-5); frontier also on 'fresh' rows
  python gapslope.py sub REP    -> gap-sub-rep{REP}.json  open models on the rows where the frontier models have five real samples
  python gapslope.py qtype      -> gap-qtype.json      raw and cubic-adjusted slope per question type, repeat 1
  python gapslope.py q37        -> q37.json            the studies of the questions outside the 'fresh' rows
  python gapslope.py tables     -> table.md, table-sub.md, table-qtype.md  (from the json files)

Adjusted: both sides are residualised on a cubic in T per question type (linear when a type has 20 rows or fewer),
refitted inside each bootstrap draw. 'fresh' rows: both answers (plain, people) come from prompts reused from v4, so
repeats 2-5 are real new samples; frontier answers to prompts new in v4.1 exist at repeat 1 only."""
import json, os, sys, pathlib, collections, statistics as st
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; CODE = HERE.parent / 'code'
def load(rep):
    os.environ['REP'] = str(rep); sys.path.insert(0, str(CODE))
    src = open(CODE / 'build.py').read().split('# H2b compression')[0]
    g = {'__file__': str(CODE / 'build.py'), '__name__': 'build_head'}
    exec(compile(src, str(CODE / 'build.py'), 'exec'), g); return g
def ci(v): v = sorted(v); return [round(v[int(.025 * len(v))], 3), round(v[int(.975 * len(v)) - 1], 3)]
def slope(x, y):
    x = x - x.mean(); y = y - y.mean(); vx = (x * x).sum()
    return float((x * y).sum() / vx) if vx > 1e-9 else None
def dump(obj, name, **kw): json.dump(obj, open(HERE / name, 'w'), indent=1, **kw)

def cmd_raw():
    g = load(1); P, ans, MODELS, boot, ols, byunit_pairs, SETA = [g[k] for k in ['P', 'ans', 'MODELS', 'boot', 'ols', 'byunit_pairs', 'SETA']]
    out = {}
    for m in MODELS:
        f = lambda k: (float(P[k]['human_pct']) - float(P[k]['fact_key']), ans[m][(k, 'people')] - ans[m][(k, 'plain')]) if (k, 'plain') in ans[m] and (k, 'people') in ans[m] else None
        bu = byunit_pairs(f); prs = [p for v in bu.values() for p in v]; big = [(x, y) for x, y in prs if abs(x) >= 5]
        def sgn(groups):
            q = [(x, y) for v in groups for x, y in v if abs(x) >= 5 and y != 0]
            return sum((x > 0) == (y > 0) for x, y in q) / len(q) if len(q) >= 20 else None
        out[m] = dict(slope=boot(ols, bu), sign=boot(sgn, bu), n=len(prs), n_big=len(big), zero=sum(1 for x, y in big if y == 0),
                      err_people_H=st.median(abs(ans[m][(k, 'people')] - float(P[k]['human_pct'])) for k in SETA if (k, 'people') in ans[m]),
                      err_plain_T=st.median(abs(ans[m][(k, 'plain')] - float(P[k]['fact_key'])) for k in SETA if (k, 'plain') in ans[m]))
    dump(out, 'gap.json')

def cmd_adj():
    g = load(1); P, ans, MODELS, NAMES, SETA, AD, unit_of = (g[k] for k in 'P ans MODELS NAMES SETA AD unit_of'.split())
    T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
    def stats(ks, Y, mode):
        by = collections.defaultdict(list)
        for k in ks: by[P[k]['question_type']].append(k)
        rx, ry, y0 = [], [], []
        for qt, gg in by.items():
            x = np.array([Hh(k) - T(k) for k in gg]); y = np.array([Y(k) for k in gg]); y0.extend(y)
            if mode == 'raw': rx.extend(x); ry.extend(y); continue
            t = np.array([T(k) for k in gg]) / 100
            X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if (mode == 'cubic' and len(gg) > 20) else np.vstack([np.ones_like(t), t]).T
            for v, o in ((x, rx), (y, ry)):
                b, *_ = np.linalg.lstsq(X, v, rcond=None); o.extend(v - X @ b)
        rx, ry, y0 = np.array(rx), np.array(ry), np.array(y0)
        keep = (np.abs(rx) >= 5) & (y0 != 0)
        sg = float(((rx[keep] > 0) == (ry[keep] > 0)).mean()) if keep.sum() >= 20 else None
        return slope(rx, ry), sg
    R = {}
    for m in MODELS:
        rows = [k for k in SETA if (k, 'plain') in ans[m] and (k, 'people') in ans[m]]
        Y = lambda k: ans[m][(k, 'people')] - ans[m][(k, 'plain')]
        bu = collections.defaultdict(list)
        for k in rows: bu[unit_of(k)].append(k)
        r = dict(n=len(rows))
        for mode in ('raw', 'cubic', 'linear'):
            pt, sg = stats(rows, Y, mode); bs, ss = [], []
            for d in AD:
                ks = [k for u in d if u in bu for k in bu[u]]
                s, q = stats(ks, Y, mode)
                if s is not None: bs.append(s)
                if q is not None: ss.append(q)
            c = ci(bs); cs = ci(ss)
            r[mode] = dict(slope=round(pt, 3), ci=c, excludes0=bool(c[0] > 0 or c[1] < 0), sign=round(sg, 3), sign_ci=cs,
                           sign_excludes50=bool(cs[0] > .5 or cs[1] < .5), draws=len(bs))
        R[NAMES[m]] = r; print(NAMES[m], json.dumps(r), flush=True)
    dump(R, 'gap-adj.json')

def _cubic(g):
    """Returns run(m, rows): cubic-adjusted slope with bootstrap interval."""
    P, ans, AD, unit_of = g['P'], g['ans'], g['AD'], g['unit_of']
    T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
    def stat(ks, Y):
        by = collections.defaultdict(list)
        for k in ks: by[P[k]['question_type']].append(k)
        rx, ry = [], []
        for qt, gg in by.items():
            x = np.array([Hh(k) - T(k) for k in gg]); y = np.array([Y(k) for k in gg])
            t = np.array([T(k) for k in gg]) / 100
            X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if len(gg) > 20 else np.vstack([np.ones_like(t), t]).T
            for v, o in ((x, rx), (y, ry)):
                b, *_ = np.linalg.lstsq(X, v, rcond=None); o.extend(v - X @ b)
        return slope(np.array(rx), np.array(ry))
    def run(m, rows):
        if len(rows) < 30: return dict(n=len(rows))
        Y = lambda k: ans[m][(k, 'people')] - ans[m][(k, 'plain')]
        bu = collections.defaultdict(list)
        for k in rows: bu[unit_of(k)].append(k)
        bs = []
        for d in AD:
            ks = [k for u in d if u in bu for k in bu[u]]
            if len(ks) < 30: continue
            s = stat(ks, Y)
            if s is not None: bs.append(s)
        c = ci(bs)
        return dict(n=len(rows), units=len(bu), slope=round(stat(rows, Y), 3), ci=c, excludes0=bool(c[0] > 0 or c[1] < 0), draws=len(bs))
    return run

def cmd_reps(REP):
    g = load(REP); run = _cubic(g); ans, MODELS, NAMES, SETA, NEWK, FRONTIER = (g[k] for k in 'ans MODELS NAMES SETA NEWK FRONTIER'.split())
    R = {}
    for m in MODELS:
        rows = [k for k in SETA if (k, 'plain') in ans[m] and (k, 'people') in ans[m]]
        r = dict(all=run(m, rows), frontier=m in FRONTIER)
        if m in FRONTIER: r['fresh'] = run(m, [k for k in rows if (k, 'plain') not in NEWK[m] and (k, 'people') not in NEWK[m]])
        R[NAMES[m]] = r; print(REP, NAMES[m], json.dumps(r), flush=True)
    dump(R, f'gap-rep{REP}.json')

def _cut(g):
    NAMES, SETA, NEWK, FRONTIER = (g[k] for k in 'NAMES SETA NEWK FRONTIER'.split())
    opus = [m for m in FRONTIER if 'pus' in NAMES[m]][0]
    return set(k for k in SETA if (k, 'plain') not in NEWK[opus] and (k, 'people') not in NEWK[opus])

def cmd_sub(REP):
    g = load(REP); run = _cubic(g); ans, MODELS, NAMES, SETA, FRONTIER = (g[k] for k in 'ans MODELS NAMES SETA FRONTIER'.split())
    sub = _cut(g); R = {}
    for m in MODELS:
        if m in FRONTIER: continue
        rows = [k for k in SETA if (k, 'plain') in ans[m] and (k, 'people') in ans[m]]
        r = dict(all=run(m, rows), sub=run(m, [k for k in rows if k in sub]))
        R[NAMES[m]] = r; print(REP, NAMES[m], json.dumps(r), flush=True)
    dump(R, f'gap-sub-rep{REP}.json')

def cmd_qtype():
    g = load(1); P, ans, MODELS, NAMES, SETA, AD, unit_of = (g[k] for k in 'P ans MODELS NAMES SETA AD unit_of'.split())
    T = lambda k: float(P[k]['fact_key']); Hh = lambda k: float(P[k]['human_pct'])
    def stat(gg, Y, adj):
        x = np.array([Hh(k) - T(k) for k in gg]); y = np.array([Y(k) for k in gg])
        if adj:
            t = np.array([T(k) for k in gg]) / 100
            X = np.vstack([np.ones_like(t), t, t ** 2, t ** 3]).T if len(gg) > 20 else np.vstack([np.ones_like(t), t]).T
            x = x - X @ np.linalg.lstsq(X, x, rcond=None)[0]; y = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        return slope(x, y)
    R = {}
    for m in MODELS:
        rows = [k for k in SETA if (k, 'plain') in ans[m] and (k, 'people') in ans[m]]
        Y = lambda k: ans[m][(k, 'people')] - ans[m][(k, 'plain')]
        r = {}
        for qt in sorted(set(P[k]['question_type'] for k in rows)):
            gg = [k for k in rows if P[k]['question_type'] == qt]
            bu = collections.defaultdict(list)
            for k in gg: bu[unit_of(k)].append(k)
            e = dict(n=len(gg), questions=len(bu), studies=len(set(P[k]['survey_id'] for k in gg)))
            for adj, nm in ((False, 'raw'), (True, 'adj')):
                bs = []
                for d in AD:
                    ks = [k for u in d if u in bu for k in bu[u]]
                    if len(ks) < 30: continue
                    s = stat(ks, Y, adj)
                    if s is not None and s == s: bs.append(s)
                c = ci(bs)
                e[nm] = dict(slope=round(stat(gg, Y, adj), 3), ci=c, excludes0=bool(c[0] > 0 or c[1] < 0), draws=len(bs))
            r[qt] = e
        R[NAMES[m]] = r; print(NAMES[m], json.dumps(r), flush=True)
    dump(R, 'gap-qtype.json')

def cmd_q37():
    g = load(1); P, ans, NAMES, SETA, unit_of, FRONTIER = (g[k] for k in 'P ans NAMES SETA unit_of FRONTIER'.split())
    sub = _cut(g); argon = [m for m in FRONTIER if 'rgon' in NAMES[m]][0]
    rows = [k for k in SETA if (k, 'plain') in ans[argon] and (k, 'people') in ans[argon]]
    U = collections.defaultdict(list)
    for k in rows: U[unit_of(k)].append(k)
    subU = set(unit_of(k) for k in sub); out = [u for u in U if u not in subU]
    C = collections.Counter
    dump(dict(units=len(U), in_cut=len(subU), out=len(out),
              out_units_by_study=dict(C(P[U[u][0]]['survey_id'] for u in out)), out_rows_by_study=dict(C(P[k]['survey_id'] for u in out for k in U[u])),
              in_units_by_study=dict(C(P[U[u][0]]['survey_id'] for u in subU)),
              out_qtype=dict(C(P[U[u][0]]['question_type'] for u in out)), in_qtype=dict(C(P[U[u][0]]['question_type'] for u in subU))), 'q37.json', sort_keys=True)

def cmd_tables():
    J = lambda n: json.load(open(HERE / n)) if (HERE / n).exists() else {}
    reps = [J(f'gap-rep{i}.json') for i in range(1, 6)]; subs = [J(f'gap-sub-rep{i}.json') for i in range(1, 6)]
    cell = lambda e: f"{e['slope']:.2f} [{e['ci'][0]:.2f}; {e['ci'][1]:.2f}] n={e['n']}" if e and 'slope' in e else '-'
    short = lambda e: f"{e['slope']:.2f} [{e['ci'][0]:.2f}; {e['ci'][1]:.2f}]"
    def cnt(es): es = [e for e in es if e and 'slope' in e]; return f"{sum(e['excludes0'] for e in es)} of {len(es)}"
    rng = lambda es: (lambda v: f"{min(v):.2f} to {max(v):.2f}")([e['slope'] for e in es if e and 'slope' in e])
    L = ['| Model | rep 1 | rep 2 | rep 3 | rep 4 | rep 5 | CI excl. 0 |', '|---|---|---|---|---|---|---|']
    for name, r1 in reps[0].items():
        for key, lab in (('all', name), ('fresh', name + ' (fresh rows)')):
            if key not in r1: continue
            es = [r.get(name, {}).get(key) for r in reps]
            L.append(f"| {lab} | " + ' | '.join(cell(e) for e in es) + f" | {cnt(es)} |")
    open(HERE / 'table.md', 'w').write('\n'.join(L) + '\n')
    L = ['| Model | all rows, rep 1 | cut, rep 1 | cut: slope rep 1-5 | cut: CI excl. 0 |', '|---|---|---|---|---|']
    for name in subs[0]:
        es = [s.get(name, {}).get('sub') for s in subs]
        L.append(f"| {name} | {short(subs[0][name]['all'])} | {short(es[0])} n={es[0]['n']} | {rng(es)} | {cnt(es)} |")
    for name, r1 in reps[0].items():
        if 'fresh' not in r1: continue
        es = [r.get(name, {}).get('fresh') for r in reps]
        L.append(f"| {name} | {short(r1['all'])} | {short(es[0])} n={es[0]['n']} | {rng(es)} | {cnt(es)} |")
    open(HERE / 'table-sub.md', 'w').write('\n'.join(L) + '\n')
    Q = J('gap-qtype.json'); L = ['| Model | Question type | rows | questions | raw slope | adjusted slope | adjusted CI excl. 0 |', '|---|---|---|---|---|---|---|']
    for name, r in Q.items():
        for qt, e in r.items():
            L.append(f"| {name} | {qt} | {e['n']} | {e['questions']} | {short(e['raw'])} | {short(e['adj'])} | {'yes' if e['adj']['excludes0'] else 'no'} |")
    open(HERE / 'table-qtype.md', 'w').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    a = sys.argv[1:]
    {'raw': cmd_raw, 'adj': cmd_adj, 'reps': lambda: cmd_reps(a[1]), 'sub': lambda: cmd_sub(a[1]), 'qtype': cmd_qtype, 'q37': cmd_q37, 'tables': cmd_tables}[a[0]]()
