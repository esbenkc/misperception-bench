"""(1) Bare-zero count for the added models, (2) how many set A allocation rows the strict parser can score.
Rule fixed before the count: a model is out of the ranking when >= 20 % of its valid numeric answers are exactly 0
on the version 5 numeric Predict tasks OR on the version 4.1 scalar tasks. No model calls. Writes zero.json."""
import json, collections, glob, os
from load import *
slugs = SLUGS
NUM5 = [j for j in jobs if j['kind'] == 'v5p' and 'size' not in tasks[j['task']] and 'letters' not in tasks[j['task']]]
ARR5 = [j for j in jobs if j['kind'] == 'v5p' and 'size' in tasks[j['task']]]
T41 = json.load(open(REPO / 'results/v4.1/tasks.json')); T41 = list(T41.values()) if isinstance(T41, dict) else T41
TXT = {(t['prompt'], t['text']): t['records'] for t in T41}
out = {}
for s in slugs:
    raw = raw_of(s)
    def p5(j):
        if j['id'] not in raw: return None
        r = raw[j['id']]; t = tasks[j['task']]; v = parse5(r['first'], t)
        if v is None: v = parse5(r['answer'], t)
        return None if v is None else (v if isinstance(v, list) else [v])
    n5 = [p5(j) for j in NUM5]; n5 = [v for v in n5 if v is not None]
    a5 = [p5(j) for j in ARR5]; a5 = [v for v in a5 if v is not None]
    v5, a41, cnt = load(s, False)
    z41 = collections.Counter(); n41 = collections.Counter()
    for (k, pr), y in a41.items(): n41[pr] += 1; z41[pr] += (y == 0)
    # allocation rows: jobs whose text maps to a multi-record v4.1 task
    arr = collections.Counter()
    for j in jobs:
        if j['kind'] not in ('plain', 'people'): continue
        recs = TXT.get((j['kind'], j['text']))
        if not recs or len(recs) < 2: continue
        arr['jobs_' + j['kind']] += 1
        if j['id'] not in raw: continue
        r = raw[j['id']]; v = R.parse(r['first'], len(recs)) or R.parse(r['answer'], len(recs))
        arr['strict_' + j['kind']] += v is not None
    out[s] = dict(v5_numeric_n=len(n5), v5_numeric_zero=sum(v[0] == 0 for v in n5),
                  v5_array_n=len(a5), v5_array_allzero=sum(all(x == 0 for x in v) for v in a5),
                  v5_array_cells=sum(len(v) for v in a5), v5_array_zero_cells=sum(x == 0 for v in a5 for x in v),
                  v41_n=dict(n41), v41_zero=dict(z41), v41_scalar_n=sum(n41.values()), v41_scalar_zero=sum(z41.values()), alloc=dict(arr))
    o = out[s]; o['share_v5'] = round(100 * o['v5_numeric_zero'] / max(1, o['v5_numeric_n']), 1); o['share_v41'] = round(100 * o['v41_scalar_zero'] / max(1, o['v41_scalar_n']), 1)
    o['fails'] = o['share_v5'] >= 20 or o['share_v41'] >= 20
    print(s, o['v5_numeric_zero'], '/', o['v5_numeric_n'], o['share_v5'], '|', o['v41_scalar_zero'], '/', o['v41_scalar_n'], o['share_v41'], '| allzero arrays', o['v5_array_allzero'], '| zero cells %.1f' % (100 * o['v5_array_zero_cells'] / max(1, o['v5_array_cells'])), '|', dict(arr), flush=True)
json.dump(out, open(HERE / 'zero.json', 'w'), indent=1)
