# Puts the v4.1 and pooled Score 1 (bench41.json) into main.bench in bench.json.
# Run after bench.py (which rewrites bench.json) and bench41.py. Adds keys only; no existing key changes.
import json, pathlib
W = pathlib.Path(__file__).resolve().parent; b = json.load(open(W / 'bench41.json'))
R = [m for m, d in b['models'].items() if 'pooled' in d]
add = dict(
  score1_v41=dict(release='v4.1', prompt='predict', repeat=1, climate_rows='excluded, as in the paper',
                  units_common=b['v41_units']['common'], questions_common=b['v41_units']['questions'], surveys=b['v41_units']['surveys'],
                  countries=b['v41_units']['countries'], types=b['v41_units']['types'],
                  flat_guess='100 * named options / options; 50 for a number answer', other_country=b['v41_other_country'],
                  models={m: b['models'][m]['v41'] for m in b['models']},
                  with_climate={m: b['models'][m]['v41_with_climate'] for m in R}, with_climate_units=b['v41_with_climate_units']['common']),
  score1_pooled=dict(what='v5 leaderboard units + v4.1 common units, unit-weighted, cluster bootstrap over questions',
                     models={m: dict(b['models'][m]['pooled'], mean_of_releases=b['models'][m]['mean_of_releases']) for m in R}),
  score1_rank=b['rank'])
for p in (W / 'bench.json',):
    d = json.load(open(p)); before = json.dumps({k: v for k, v in d['main']['bench'].items() if k not in add}, sort_keys=True)
    d['main']['bench'].update(add)
    assert before == json.dumps({k: v for k, v in d['main']['bench'].items() if k not in add}, sort_keys=True)
    json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False); print('ok', p.name, sorted(add))
