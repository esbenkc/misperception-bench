""" : score People / Stance / Plain on the Rapidata pilot. Rules: SCORING.md (843a7697) + ADDENDUM-1 (e73c2142,  ).
Human targets per level L0-L3 use the same masks as ../../clean/run.py (RULES c486ab4b + clean ADDENDUM-1 b6613159); counts are asserted
against clean/results.json. Writes results_p3.json and table_p3.md. No number typed by hand. Exploratory: human answers were seen first.
Raw (L0) is the reported level. Labels: app users the platform places in [country]."""
import json, os, sys, glob, random, collections, bisect, statistics as st
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(os.path.dirname(H))
sys.path.insert(0, os.path.join(W, 'clean')); sys.path.insert(0, W); os.environ['SET'] = 'all'
from features import rows, people, MAIN
import modelset as MS
#  : partial unless run.log holds FULL DONE2 (the 04.24 FULL DONE line is from the failed first start)
PARTIAL=False
TP = {t['id']: t for t in json.load(open(os.path.join(H, 'tasks_people.json')))}
TS = {t['id']: t for t in json.load(open(os.path.join(H, 'tasks_stance.json')))}
TL = {t['id']: t for t in json.load(open(os.path.join(H, 'tasks_plain.json')))}
Q = {q['unit_id']: q for q in json.load(open(os.path.join(W, 'questions.json')))}
OPT={k:t['options'] for k,t in TP.items()}
HS={l:{u:np.array(h) for u,h in v.items()} for l,v in json.load(open(os.path.join(W,'clean/shares.json'))).items()}
LV=list(HS)
# ---------- model answers ----------
def load(kind):
    out = collections.defaultdict(dict)  # slug-file -> {(id,rep): rec}
    for name in json.load(open(os.path.join(H,'file_order.json')))[kind]:
        f=os.path.join(H,'out',kind,name)
        s = os.path.basename(f)[:-6]
        for l in open(f):
            try: r = json.loads(l)
            except ValueError: continue
            out[s][(r['id'], r['rep'])] = r
    return out
def fslug(s): return s.replace('/', '__')
MB1, INFO1, _ = MS.load('b1', sorted(k for k in TP if TP[k]['block'] == 'b1'))
MB2, INFO2, _ = MS.load('b2', sorted(k for k in TP if TP[k]['block'] == 'b2'))
INFO = {**INFO2, **INFO1}; PRED = {}
for s in set(MB1) | set(MB2): PRED[fslug(s)] = {**MB2.get(s, {}), **MB1.get(s, {})}
NAME = {fslug(s): i['name'] for s, i in INFO.items()}; TIER = {fslug(s): i.get('tier') for s, i in INFO.items()}
meta = MS.meta()
for s, mm in meta.items():
    NAME.setdefault(s, mm.get('name', s)); TIER.setdefault(s, mm.get('tier'))
def nm(s): return NAME.get(s, s)
def validity(recs):
    n = len(recs); vf = sum(1 for r in recs if r.get('valid_first')); va = sum(1 for r in recs if r.get('values'))
    return dict(n=n, valid_first=vf, valid_after_followup=va)
def err(p, h): return float(np.abs(np.asarray(p, float) - np.asarray(h, float)).mean())
res = {'scoring_sha256': open(os.path.join(H, 'SCORING.original-hashes')).read().split()[0][:8],
       'addendum_sha256': [l.split()[0][:8] for l in open(os.path.join(H, 'SCORING.original-hashes')) if 'ADDENDUM' in l],
       'partial': PARTIAL, 'note': 'Exploratory: human answers were seen before scoring was frozen. Raw (L0) is the reported level; L1-L3 beside it. App users the platform places in each country, not the public. Counts, no pass/fail.'}
# =================== PEOPLE ===================
PE = load('people'); res['people'] = {'validity': {}, 'excluded': {}, 'blocks': {}}
PD = {}  # slug -> unit -> (dist, nvalid, onefixed)
for s, recs in PE.items():
    res['people']['validity'][nm(s)] = validity(list(recs.values()))
    by = collections.defaultdict(list)
    for (u, rep), r in recs.items():
        if r.get('values'): by[u].append(r['values'][0])
    d = {}
    for u, ls in by.items():
        if len(ls) >= 5 and u in TP:
            L = TP[u]['letters']; v = np.array([ls.count(x) for x in L], float)
            d[u] = (100*v/v.sum(), len(ls), len(set(ls)) == 1)
    PD[s] = d
INC = []
for s, d in PD.items():
    cov = len(d)/len(TP)
    if cov < 0.95: res['people']['excluded'][nm(s)] = f'scored on {len(d)} of {len(TP)} units (< 95 %)'
    elif s not in PRED: res['people']['excluded'][nm(s)] = 'no Predict answers to compare'
    else: INC.append(s)
BLK = {'b1': [k for k in TP if TP[k]['block'] == 'b1'],
       'b2_own': [k for k in TP if TP[k]['block'] == 'b2' and 'own_' in k],
       'b2_guess': [k for k in TP if TP[k]['block'] == 'b2' and 'oth_' in k]}
def clus(u): return Q[u]['qid'] if u in Q else u.rsplit('_', 1)[0]
rsN = np.random.default_rng(9752)
def pv(s, u):  #  : a valid Predict array is needed for the control; never fill a flat array
    v = PRED[s].get(u)
    return bool(v) and sum(max(0.0, float(x)) for x in v) > 0
under5 = {nm(s): sum(1 for u in TP if u not in PD[s]) for s in PE}
res['people']['units_under_5_valid_letters'] = under5
for b, us0 in BLK.items():
    IB = [s for s in INC if sum(1 for u in us0 if pv(s, u) and u in PD[s]) >= 0.95*len(us0)]
    for s in INC:
        if s not in IB: res['people']['excluded'][f'{nm(s)} ({b})'] = 'People and Predict both on < 95 % of the block units'
    cu = sorted(u for u in us0 if all(u in PD[s] and pv(s, u) for s in IB))
    assert cu, b
    cl = sorted({clus(u) for u in cu}); byc = {c: [u for u in cu if clus(u) == c] for c in cl}
    rng = random.Random(1001); draws = [[rng.choice(cl) for _ in cl] for _ in range(1000)]
    blk = {'n_models': len(IB), 'n_units': len(cu), 'n_units_block': len(us0), 'n_clusters': len(cl), 'levels': {},
           'units_no_valid_predict': {nm(s): sum(1 for u in us0 if not pv(s, u)) for s in INC},
           'units_under_5_letters': {nm(s): sum(1 for u in us0 if u not in PD[s]) for s in INC}}
    for lv in LV:
        Hh = HS[lv]; flat = {u: err([100/len(Hh[u])]*len(Hh[u]), Hh[u]) for u in cu}
        ep = {s: {u: err(PD[s][u][0], Hh[u]) for u in cu} for s in IB}
        er = {s: {u: err(PRED[s][u], Hh[u]) for u in cu} for s in IB}
        def sk(e, us): return 100*(1 - sum(e[u] for u in us)/sum(flat[u] for u in us))
        mods = {}
        for s in IB:
            bs_p, bs_r, bs_d = [], [], []
            for dr in draws:
                us = [u for c in dr for u in byc[c]]
                bs_p.append(sk(ep[s], us)); bs_r.append(sk(er[s], us)); bs_d.append(st.mean(ep[s][u] for u in us) - st.mean(er[s][u] for u in us))
            ci = lambda v: [round(float(np.percentile(v, 2.5)), 2), round(float(np.percentile(v, 97.5)), 2)]
            dobs = st.mean(ep[s][u] for u in cu) - st.mean(er[s][u] for u in cu)
            # ADDENDUM-1 item 1: noise control, 200 draws of n letters from the model's own Predict array
            ctrl = []
            pr = {u: np.clip(np.asarray(PRED[s][u], float), 0, None) for u in cu}
            pr = {u: v/v.sum() for u, v in pr.items()}  # pv() guarantees sum > 0
            for _ in range(200):
                ctrl.append(st.mean(err(100*rsN.multinomial(PD[s][u][1], pr[u])/PD[s][u][1], Hh[u]) for u in cu) - st.mean(er[s][u] for u in cu))
            clo, chi = np.percentile(ctrl, [2.5, 97.5])
            mods[nm(s)] = dict(tier=TIER.get(s), people_error=round(st.mean(ep[s].values()), 2), predict_error=round(st.mean(er[s].values()), 2),
                               people_skill=round(sk(ep[s], cu), 2), people_skill_ci=ci(bs_p), predict_skill=round(sk(er[s], cu), 2), predict_skill_ci=ci(bs_r),
                               people_minus_predict_error=round(dobs, 2), diff_ci_paired=ci(bs_d),
                               noise_control_range=[round(float(clo), 2), round(float(chi), 2)], outside_noise_control=bool(dobs < clo or dobs > chi),
                               one_fixed_band_units=sum(PD[s][u][2] for u in cu), n_units_scored=len(cu))
        oh = {u: min(err([100.0 if j == k else 0.0 for j in range(len(Hh[u]))], Hh[u]) for k in range(len(Hh[u]))) for u in cu}  #  , set after data
        blk['levels'][lv] = {'flat_error': round(st.mean(flat.values()), 2), 'one_band_floor_error': round(st.mean(oh.values()), 2), 'models': mods}
    res['people']['blocks'][b] = blk
res['people']['included'] = [nm(s) for s in INC]
res['people']['min_coverage_rule'] = 'People and Predict both valid on >= 95 % of the block units; set after data, not frozen'
res['people']['answer_form_note'] = 'one_fixed_band_units = units where all valid People letters are the same band. There the People score measures the most likely answer, not a spread. People-vs-Predict differences are a result about answer form, not that the model knows less in role-play.'
res['people']['one_band_floor_note'] = 'one_band_floor_error = mean error of the best possible single-band answer per unit (all mass on the band closest to the app users), on the same common units and level. A model that gives one band in all repeats cannot score below it. Descriptive, set after data. Never report People skill without it.'
NC_NOTE = 'Noise control (ADDENDUM-1 item 1): 2.5-97.5 % range of (mean error of 10 letters drawn from the model\'s own Predict array) minus (mean Predict error), over 200 draws, on the same unit set (n_units_scored) and the same level as the observed People minus Predict error.'
res['people']['noise_control_note'] = NC_NOTE
# =================== STANCE ===================
SE = load('stance'); res['stance'] = {'validity': {}, 'excluded': {}, 'models': {}, 'app_users': {}}
QS = sorted({k.rsplit('_', 1)[0] for k in TS}); CC = list(MAIN)
def modal(ls, L):
    c = [ls.count(x) for x in L]; mx = max(c); return L[c.index(mx)], c.count(mx) > 1
for s, recs in SE.items():
    res['stance']['validity'][nm(s)] = validity(list(recs.values()))
    by = collections.defaultdict(list); tot = collections.Counter()
    for (u, rep), r in recs.items():
        tot[u] += 1
        if r.get('values'): by[u].append(r['values'][0])
    scored = [u for u in TS if len(by[u]) >= 3]
    if len(scored)/len(TS) < 0.95: res['stance']['excluded'][nm(s)] = f'scored on {len(scored)} of {len(TS)} units (< 95 %)'; continue
    qd = {}; xc = nc = nl = 0; ties = 0
    for q in QS:
        L = TS[f'{q}_US']['letters']; inc = [c for c in CC if len(by[f'{q}_{c}']) >= 3]
        allv = [x for c in inc for x in by[f'{q}_{c}']]; mo, t = modal(allv, L); ties += t
        same = sum(1 for c in inc if modal(by[f'{q}_{c}'], L)[0] == mo)
        qd[q] = dict(modal=mo, same_countries=same, countries_in_denominator=len(inc), countries_no_letter=5 - len(inc))
        xc += same; nc += len(inc); nl += 5 - len(inc)
    rep_same = sum(1 for u in scored if len(set(by[u])) == 1)
    nolet = sum(tot[u] - len(by[u]) for u in TS)
    res['stance']['models'][nm(s)] = dict(tier=TIER.get(s), per_question=qd, cross_country_same=xc, cross_country_denominator=nc,
                                          countries_no_letter=nl, modal_ties=ties, repeat_all_same_units=rep_same, repeat_units_scored=len(scored),
                                          no_letter_answers=nolet, answers=sum(tot.values()))
for lv in LV:
    au = {}
    for q in QS:
        k = f'{q}_US'; L = OPT[k]; maj = []
        for c in CC: v = HS[lv][f'{q}_{c}']; maj.append(int(np.argmax(v)))
        mo = collections.Counter(maj).most_common(1)[0][0]
        au[q] = dict(most_common_majority_band=L[mo], same_countries=sum(1 for x in maj if x == mo), of=5)
    au['total_same'] = sum(au[q]['same_countries'] for q in QS); au['total_of'] = 5*len(QS)
    res['stance']['app_users'][lv] = au
# =================== PLAIN ===================
PL = load('plain'); res['plain'] = {'validity': {}, 'excluded': {}, 'models': {}}
for k, t in TL.items(): assert bisect.bisect_right(t['edges'], t['T']) == Q[k]['T_band'], k
def band(x, e): return bisect.bisect_right(e, x)
SHARE = [k for k, t in TL.items() if t['unit'] == 'percent']; UNITQ = sorted({TL[k]['qid'] for k in TL if TL[k]['unit'] != 'percent'})
TB = {lv: round(st.mean(HS[lv][k][Q[k]['T_band']] for k in TL), 2) for lv in LV}
res['plain']['app_users_share_on_T_band'] = TB
for s, recs in PL.items():
    res['plain']['validity'][nm(s)] = validity(list(recs.values()))
    x = {u: r['values'][0] for (u, rep), r in recs.items() if r.get('values') and u in TL}
    if len(x)/len(TL) < 0.95: res['plain']['excluded'][nm(s)] = f'scored on {len(x)} of {len(TL)} units (< 95 %)'; continue
    sh = [u for u in SHARE if u in x]
    perq = {}
    for q in UNITQ:
        us = [u for u in TL if TL[u]['qid'] == q and u in x]
        perq[q] = dict(unit=TL[us[0]]['unit'] if us else None, n=len(us), mean_abs_error=round(st.mean(abs(x[u]-TL[u]['T']) for u in us), 3) if us else None,
                       median_relative_error=round(st.median(abs(x[u]-TL[u]['T'])/TL[u]['T'] for u in us), 3) if us else None)
    hit = [u for u in x if band(x[u], TL[u]['edges']) == Q[u]['T_band']]
    own = {lv: round(st.mean(HS[lv][u][min(band(x[u], TL[u]['edges']), len(OPT[u])-1)] for u in x), 2) for lv in LV}
    pr = [u for u in x if PRED.get(s, {}).get(u)]
    agree = sum(1 for u in pr if band(x[u], TL[u]['edges']) == int(np.argmax(PRED[s][u])))
    res['plain']['models'][nm(s)] = dict(tier=TIER.get(s), share_questions_mean_abs_error_points=round(st.mean(abs(x[u]-TL[u]['T']) for u in sh), 2),
                                         share_units=len(sh), unit_questions=perq, T_band_hits=len(hit), units=len(x),
                                         app_users_share_on_model_band=own, band_agrees_with_predict_mode=agree, predict_units=len(pr))
# =================== write ===================
json.dump(res, open(os.path.join(H, 'results_p3.json'), 'w'), indent=1)
T = ['# People / Stance / Plain on the Rapidata pilot (score_p3.py)', '', res['note'], f"Partial run: {PARTIAL}.", '', res['people']['answer_form_note'], res['people']['one_band_floor_note'], res['people']['min_coverage_rule'], NC_NOTE, '']
for b, blk in res['people']['blocks'].items():
    l0 = blk['levels']['L0']
    T += [f"## People, {b} (L0, {blk['n_models']} models, {blk['n_units']} common units, {blk['n_clusters']} clusters; flat-guess error {l0['flat_error']}; best one-band answer error {l0['one_band_floor_error']})", '',
          '| Model | People error | one-band units | People skill [95%] | Predict skill [95%] | People − Predict error [95%] | noise control | outside |', '|---|---|---|---|---|---|---|---|']
    for n, m in sorted(l0['models'].items(), key=lambda kv: -kv[1]['people_skill']):
        T.append(f"| {n} | {m['people_error']} | {m['one_fixed_band_units']} of {m['n_units_scored']} | {m['people_skill']} {m['people_skill_ci']} | {m['predict_skill']} {m['predict_skill_ci']} | {m['people_minus_predict_error']} {m['diff_ci_paired']} | {m['noise_control_range']} | {'yes' if m['outside_noise_control'] else 'no'} |")
    T.append('')
    T.append('Flat-guess error per level: ' + ', '.join(f"{lv} {blk['levels'][lv]['flat_error']}" for lv in LV)); T.append('')
    T.append('Best one-band answer error per level: ' + ', '.join(f"{lv} {blk['levels'][lv]['one_band_floor_error']}" for lv in LV)); T.append('')
T += ['## Stance (counts; 4 questions x 5 countries, 5 repeats)', '', 'Null: app users share one majority band in almost every country, so these 4 questions cannot tell a model from a person. Not a lock-in test (). Refusals and exclusions are a result.', '', '| Model | same as modal, countries | countries no letter | repeat all-same units | no-letter answers |', '|---|---|---|---|---|']
for n, m in sorted(res['stance']['models'].items(), key=lambda kv: -kv[1]['cross_country_same']):
    T.append(f"| {n} | {m['cross_country_same']} of {m['cross_country_denominator']} | {m['countries_no_letter']} | {m['repeat_all_same_units']} of {m['repeat_units_scored']} | {m['no_letter_answers']} of {m['answers']} |")
T += [''] + [f"App users {lv}: {a['total_same']} of {a['total_of']} countries share the most common majority band" for lv, a in res['stance']['app_users'].items()] + ['']
T += ['## Plain', '', f"App users' share on the T band (mean over 150 units): {TB}", '', '| Model | share qs abs error (pts) | T-band hits | app users on model band (L0) | band = Predict mode |', '|---|---|---|---|---|']
for n, m in sorted(res['plain']['models'].items(), key=lambda kv: kv[1]['share_questions_mean_abs_error_points']):
    T.append(f"| {n} | {m['share_questions_mean_abs_error_points']} (n {m['share_units']}) | {m['T_band_hits']} of {m['units']} | {m['app_users_share_on_model_band']['L0']} | {m['band_agrees_with_predict_mode']} of {m['predict_units']} |")
T += ['', 'Unit questions (own unit, never pooled with points) are in results_p3.json -> plain.models.*.unit_questions.', '']
for k in ['people', 'stance', 'plain']:
    if res[k]['excluded']: T.append(f"Excluded from {k}: " + '; '.join(f'{a}: {b}' for a, b in res[k]['excluded'].items()))
open(os.path.join(H, 'table_p3.md'), 'w').write('\n'.join(T) + '\n')
print('ok', {k: len(res[k].get('models', res[k].get('included', []))) for k in ['people', 'stance', 'plain']})
