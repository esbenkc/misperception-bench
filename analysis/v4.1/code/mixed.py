"""Linear mixed model on v4.1 (Ovn 27/12, #4935): Esben+Tanya's grouping variables.
Outcome: |answer - reference| in pp (reference = target_pct for that prompt: T for plain/official, H for memory/people/predict).
Fixed: model, question_type, prompt (+ model x prompt). Random: study (survey_id) intercept, country as variance component.
Excludes held records and climate surveys. Repeat 1 only. Working tool, not paper numbers."""
import sys, json, pathlib, collections
D = pathlib.Path(__file__).resolve().parent.parent / 'dash41'
src = (D / 'build.py').read_text(); src = src[:src.index('MODELS = ')] + 'MODELS = [m for m in NAMES if m in ans]\n'
src = src.replace("pathlib.Path(__file__).resolve().parent", f"pathlib.Path({str(D)!r})")
g = {}; sys.path.insert(0, str(D)); exec(src, g)
ans, TGT, P, HOLD, NAMES, MODELS = g['ans'], g['TGT'], g['P'], g['HOLD'], g['NAMES'], g['MODELS']
import re; CL = re.compile(r'climate|eib_|meta_yale|unicef|sparkman|andre_2024|geiger|nber30265')
import pandas as pd, numpy as np, statsmodels.formula.api as smf
rows = []
for m in MODELS:
    for (rec, pr), y in ans[m].items():
        if rec in HOLD or rec not in P or (rec, pr) not in TGT: continue
        x = P[rec]
        if CL.search(x['survey_id']) or x['question_type'] == 'Conspiracy belief': continue
        rows.append(dict(model=NAMES[m], prompt=pr, qtype=x['question_type'], study=x['survey_id'],
                         country=x['country'] or 'NA', err=abs(y - TGT[(rec, pr)])))
df = pd.DataFrame(rows)
print(len(df), df.groupby('model').size().to_dict())
df['model'] = pd.Categorical(df.model, ['GLM'] + sorted(set(df.model) - {'GLM'}))
df['prompt'] = pd.Categorical(df.prompt, ['plain', 'official', 'memory', 'people', 'predict'])
df['qtype'] = pd.Categorical(df.qtype, ['Factual knowledge', 'Statistical belief', 'Second-order belief'])
md = smf.mixedlm('err ~ C(model) + C(prompt) + C(qtype)', df, groups='study',
                 vc_formula={'country': '0 + C(country)'}).fit(method='lbfgs')
print(md.summary())
out = dict(n=len(df), n_by_model=df.groupby('model', observed=True).size().to_dict(),
           params=md.fe_params.to_dict(), ci=md.conf_int().loc[md.fe_params.index].values.tolist(),
           vc=md.vcomp.tolist(), resid_var=float(md.scale))
cell = df.groupby(['qtype', 'prompt'], observed=True).err.agg(['median', 'size']).reset_index()
out['cells'] = cell.to_dict('records'); print(cell.to_string())
json.dump(out, open('lmm41.json', 'w'), indent=1, default=str)
