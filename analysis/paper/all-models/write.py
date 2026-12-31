"""Writes fig1-all.json and fig2-all.json (display names) and the key main.bench.all of ../data/fig1.json.
The other keys of ../data/fig1.json are not changed. Run after all.py, all.py noalloc and zero.py."""
import json, hashlib, pathlib, shutil, copy
H = pathlib.Path(__file__).resolve().parent
a = json.load(open(H / 'bench-all-noalloc.json')); b = json.load(open(H / 'bench-all.json')); z = json.load(open(H / 'zero.json'))
NAME = {'anthropic/claude-haiku-4.5': 'Haiku 4.5', 'anthropic/claude-haiku-5.5': 'Haiku 5.5', 'anthropic/claude-opus-4.5': 'Opus 4.5',
 'anthropic/claude-opus-4.8': 'Opus 4.8', 'anthropic/claude-opus-5.6': 'Opus 5.6', 'anthropic/claude-sonnet-4.5': 'Sonnet 4.5',
 'anthropic/claude-sonnet-5.6': 'Sonnet 5.6', 'deepseek/deepseek-chat-v3-0324': 'DeepSeek V3 (0324)', 'google/gemini-2.5-flash-lite': 'Gemini 2.5 Flash-Lite',
 'google/gemini-3.1-pro-preview': 'Gemini 3.1 Pro Preview', 'google/gemini-3.5-flash': 'Gemini 3.5 Flash', 'google/gemini-3.8-flash': 'Gemini 3.8 Flash',
 'google/gemini-helium': 'Gemini Helium', 'google/gemma-3-27b-it': 'Gemma 3 27B', 'meta-llama/llama-3.1-8b-instruct': 'Llama 3.1 8B',
 'meta-llama/llama-3.3-70b-instruct': 'Llama 3.3 70B', 'meta-llama/llama-4-maverick': 'Llama 4 Maverick', 'meta/muse-spark-1.3': 'Muse Spark 1.3',
 'meta/muse-wonder': 'Muse Wonder', 'mistralai/mistral-5-flash': 'Mistral 5 Flash', 'mistralai/mistral-large-2512': 'Mistral Large 3 (2512)',
 'openai/gpt-4.1': 'GPT-4.1', 'openai/gpt-4o-mini': 'GPT-4o mini', 'openai/gpt-5': 'GPT-5', 'openai/gpt-5-mini': 'GPT-5 mini', 'openai/gpt-5.2': 'GPT-5.2',
 'openai/gpt-5.4': 'GPT-5.4', 'openai/gpt-5.6-sol': 'Sol 5.6', 'openai/gpt-6-astra': 'Astra 6', 'openai/gpt-6-luna': 'Luna 6', 'openai/gpt-6.1-terra': 'Terra 6.1',
 'openai/gpt-6.2-astra': 'Astra 6.2', 'openai/gpt-6.2-sol': 'Sol 6.2', 'qwen/qwen-2.5-72b-instruct': 'Qwen2.5 72B', 'qwen/qwen3-235b-a22b-2507': 'Qwen3 235B',
 'qwen/qwen3.8-max-0902': 'Qwen3.8 Max', 'qwen/qwen4-max': 'Qwen4 Max', 'thinkingmachines/inkling': 'Inkling', 'x-ai/grok-4.3': 'Grok 4.3',
 'z-ai/glm-5.3': 'GLM 5.3', 'z-ai/glm-5.4': 'GLM 5.4'}
# Score 1 must not move between the two runs
for m in a['ranked']: assert a['models'][m]['pooled'] == b['models'][m]['pooled'], m
assert a['ranked'] == b['ranked'] and a['units'] == b['units']
nm = lambda m: NAME.get(m, m)
assert len({nm(m) for m in b['models']}) == len(b['models'])
fails = [s for s in b['ranked'] if s in z and z[s]['fails']]; assert not fails, fails
models = {}
for m, x in b['models'].items():
    d = copy.deepcopy(x); d['paper_model'] = x['source'] == 'paper'
    if m in z: d['zero'] = {k: z[m][k] for k in ('v5_numeric_n', 'v5_numeric_zero', 'share_v5', 'v41_scalar_n', 'v41_scalar_zero', 'share_v41', 'fails')}
    if 'score2' in a['models'][m]: d['score2_without_alloc_rows'] = a['models'][m]['score2']
    models[nm(m)] = d
ranked = [nm(m) for m in b['ranked']]
s2 = [m for m in models if 'score2' in models[m]]
ALL = dict(what=b['what'], status='exploratory; one sample per model. The keys next to this one are the first-run build and are unchanged.',
           rule=b['rule'], zero_rule='out of the ranking when >= 20 %% of valid numeric answers are exactly 0 on the v5 numeric Predict tasks or on the v4.1 scalar tasks; 0 of 41 new models fail (max %.1f %%)' % max(max(z[s]['share_v5'], z[s]['share_v41']) for s in b['ranked'] if s in z),
           units=b['units'], ranked=ranked, n_ranked=len(ranked), other_country_v5=dict(b['other_country_v5'], model_mae_same_units={nm(k): v for k, v in b['other_country_v5']['model_mae_same_units'].items()}),
           score2=dict(n_models=len(s2), excl0=sum(models[m]['score2']['excl0'] for m in s2), note='new models now include the set A allocation rows (strict parser, array must sum to 100)'),
           models=models)
p = H.parent / 'data/fig1.json'; old = json.load(open(p)); before = json.dumps({k: v for k, v in old['main']['bench'].items() if k != 'all'}, sort_keys=True)
old['main']['bench']['all'] = ALL
assert json.dumps({k: v for k, v in old['main']['bench'].items() if k != 'all'}, sort_keys=True) == before
json.dump(old, open(p, 'w'), indent=1, ensure_ascii=False)
f1 = dict(what='Figure 1 data: pooled Score 1, all ranked models, one common unit set', units=b['units'], rule=b['rule'], other_country_v5=ALL['other_country_v5'],
          rows=[dict(name=m, slug=models[m].get('slug'), paper_model=models[m]['paper_model'], family=models[m].get('family'), date=models[m].get('date'),
                     skill=models[m]['pooled']['skill_flat'], ci=models[m]['pooled']['skill_flat_ci'], v5=models[m]['v5']['skill_flat'], v41=models[m]['v41']['skill_flat'],
                     v5_ci=models[m]['v5']['skill_flat_ci'], v41_ci=models[m]['v41']['skill_flat_ci']) for m in ranked])
f2 = dict(what='Figure 2 data: Score 1 (pooled skill, null when not ranked) against Score 2 (adjusted gap slope)',
          rows=[dict(name=m, slug=models[m].get('slug'), paper_model=models[m]['paper_model'], family=models[m].get('family'), ranked=m in ranked,
                     skill=models[m]['pooled']['skill_flat'] if m in ranked else None, **{k: models[m]['score2'][k] for k in ('gap_adj', 'gap_adj_ci', 'excl0', 'n_gap', 'n_q')}) for m in s2])
json.dump(f1, open(H / 'fig1-all.json', 'w'), indent=1, ensure_ascii=False); json.dump(f2, open(H / 'fig2-all.json', 'w'), indent=1, ensure_ascii=False)
print('ranked', len(ranked), 's2', len(s2), 'excl0', ALL['score2']['excl0'], 'new excl0', sum(models[m]['score2']['excl0'] for m in s2 if not models[m]['paper_model']), 'of', sum(not models[m]['paper_model'] for m in s2))
print('old excl0', sum(a['models'][m]['score2']['excl0'] for m in a['models'] if 'score2' in a['models'][m]))
for m in s2:
    x = models[m]
    if not x['paper_model']:
        o = x['score2_without_alloc_rows']; n = x['score2']
        if o['excl0'] != n['excl0'] or n['n_gap'] < 1400: print(m, o['gap_adj'], o['gap_adj_ci'], o['n_gap'], '->', n['gap_adj'], n['gap_adj_ci'], n['n_gap'], n['n_q'])
    else: assert n if False else x['score2']['gap_adj'] == x['score2']['check_fig1'][0], m
print(ALL['zero_rule'])
