"""Esben #5091: mixed model per type x prompt cell (the design is not crossed, #4935).
err = |answer - reference| ~ model (fixed) + (1 | question unit) + country variance component. Repeat 1,
held + climate rows out, Nemotron bare 0 out (build.py loader). Writes cells.json for the dashboard."""
import sys, json, pathlib, warnings
warnings.filterwarnings('ignore')
_h = pathlib.Path(__file__).resolve().parent
D = _h.parent / 'dash41' if (_h.parent / 'dash41').exists() else _h
src = (D / 'build.py').read_text(); src = src[:src.index('# ---------- universe')]
src = src.replace("pathlib.Path(__file__).resolve().parent", f"pathlib.Path({str(D)!r})")
g = {}; sys.path.insert(0, str(D)); exec(src, g)
import pandas as pd, numpy as np, statsmodels.formula.api as smf, re
P, ans, TGT, HOLD, NAMES, MODELS = g['P'], g['ans'], g['TGT'], g['HOLD'], g['NAMES'], g['MODELS']
CL = re.compile(r'climate|eib_|meta_yale|unicef|sparkman|andre_2024|geiger|nber30265')
QT = ['Factual knowledge', 'Statistical belief', 'Second-order belief']
rows = []
for m in MODELS:
    for (k, pr), y in ans[m].items():
        if k in HOLD or k not in P or (k, pr) not in TGT: continue
        x = P[k]
        if CL.search(x['survey_id']) or x['question_type'] not in QT or x['survey_id'].startswith(('boj', 'inflation')): continue
        rows.append(dict(model=m, prompt=pr, qtype=x['question_type'], unit=x['survey_id'] + ':' + x['question_id'],
                         country=x['country'] or 'NA', err=abs(y - TGT[(k, pr)])))
df = pd.DataFrame(rows); out = {}
for (qt, pr), d in df.groupby(['qtype', 'prompt']):
    if len(d) < 500: continue
    d = d.copy(); ref = 'or-glm-5.3-flash'
    d['model'] = pd.Categorical(d.model, [ref] + [m for m in MODELS if m != ref])
    try:
        d['one'] = 1  # crossed random effects: question unit and country as variance components in one group
        f = smf.mixedlm('err ~ C(model)', d, groups='one', re_formula='0', vc_formula={'unit': '0 + C(unit)', 'country': '0 + C(country)'}).fit(method='lbfgs')
    except Exception as e:
        print(qt, pr, 'fail', e); continue
    fe = f.fe_params; ci = f.conf_int()
    eff = {ref: {'est': 0.0, 'lo': 0.0, 'hi': 0.0}}
    for m in MODELS:
        key = f'C(model)[T.{m}]'
        if key in fe: eff[m] = {'est': float(fe[key]), 'lo': float(ci.loc[key, 0]), 'hi': float(ci.loc[key, 1])}
    vc = dict(zip(f.model.exog_vc.names, f.vcomp)); sd_unit = float(np.sqrt(vc['unit'])); sd_c = float(np.sqrt(vc['country'])); sd_r = float(np.sqrt(f.scale))
    tot = sd_unit ** 2 + sd_c ** 2 + sd_r ** 2
    out[f'{qt}|{pr}'] = {'n': len(d), 'n_units': d.unit.nunique(), 'n_countries': d.country.nunique(), 'intercept': float(fe['Intercept']),
                         'eff': eff, 'sd_unit': sd_unit, 'sd_country': sd_c, 'sd_resid': sd_r,
                         'share': {'question': sd_unit ** 2 / tot, 'country': sd_c ** 2 / tot, 'resid': sd_r ** 2 / tot}}
    print(qt, pr, len(d), 'int %.1f' % fe['Intercept'], 'sd q %.1f c %.1f r %.1f' % (sd_unit, sd_c, sd_r))
json.dump(out, open(pathlib.Path(__file__).parent / 'cells.json', 'w'), indent=1)
