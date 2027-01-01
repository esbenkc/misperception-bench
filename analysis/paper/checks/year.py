import collections, json
from newset import C5, OLD, rows, skill, boot, Q, HERE
def ybin(u):
    y = rows[u]["survey_year"]
    if not y.isdigit(): return "no year"
    y = int(y); return "<=2023" if y <= 2023 else str(y)
gr = collections.defaultdict(list)
for u in C5: gr[ybin(u)].append(u)
D = dict(what='skill per survey-year bin, new v5 common set', units=len(C5), bins={})
for b in sorted(gr):
    us = gr[b]; st = collections.Counter(rows[u]["study"] for u in us)
    D['bins'][b] = dict(n=len(us), n_q=len({Q(u) for u in us}), studies=dict(st.most_common(4)),
                        models={m: dict(skill=round(skill(m, us), 1), ci=boot(us, lambda s, m=m: skill(m, s))) for m in OLD} if len(us) >= 30 else {})
json.dump(D, open(HERE / 'year.json', 'w'), indent=1, ensure_ascii=False)
for b, x in D['bins'].items():
    print(b, x['n'], x['n_q'], x['studies'])
    for m, d in x['models'].items(): print('   ', m, d['skill'], d['ci'])
