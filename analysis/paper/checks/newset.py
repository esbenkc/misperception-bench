import math, collections, pathlib, random, json, sys
from memory import U, P, M, C as C_OLD, H, Q, flat, rows, MODELS as OLD
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'all-models'))
from load import load
BA = json.load(open(HERE.parent / 'all-models/bench-all.json'))
NEW = [m for m in BA['ranked'] if BA['models'][m].get('slug')]
assert len(C_OLD)==5548 and len(NEW)==41
V = {m: P[m] for m in OLD}
for s in NEW: V[s] = load(s)[0]
R = BA['ranked']
C5 = [u for u in U if all(V[m][u] is not None for m in R)]
assert len(C5) == BA['units']['v5_common'] == 4356, len(C5)
def skill(m, us):
    return 100 * (1 - sum(abs(V[m][u] - H(u)) for u in us) / sum(abs(flat(u) - H(u)) for u in us))
for m in R: assert round(skill(m, C5), 1) == BA['models'][m]['v5']['skill_flat'], m
def boot(us, f, n=1000, seed=8663):
    by = collections.defaultdict(list)
    for u in us: by[Q(u)].append(u)
    qs = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n):
        s = [u for q in rng.choices(qs, k=len(qs)) for u in by[q]]
        try: out.append(f(s))
        except ZeroDivisionError: pass
    out.sort(); k = len(out); return [round(out[int(.025 * k)], 1), round(out[int(.975 * k) - 1], 1)]
if __name__ == "__main__":
    D = dict(what='noise floor and memory filter on the new v5 common set', units=len(C5), questions=len({Q(u) for u in C5}), checks='C5 = 4,356 and v5 skill of all 50 models equal bench-all.json')
    num = lambda u: (rows[u].get('n') or '').replace(',', '').strip()
    def nfblock(C):
        nf = [u for u in C if num(u).isdigit() and int(num(u)) > 0]
        exp = [100 * math.sqrt(2 / math.pi) * math.sqrt(max(H(u), 0.0) * max(100 - H(u), 0.0) / 1e4 / int(num(u))) for u in nf]
        e = sum(exp) / len(exp); fa = sum(abs(flat(u) - H(u)) for u in C) / len(C); fn = sum(abs(flat(u) - H(u)) for u in nf) / len(nf)
        return dict(units_with_n=len(nf), of=len(C), expected_abs_sampling_error=round(e, 3), median_n=sorted(int(num(u)) for u in nf)[len(nf) // 2],
                    flat_mae_all=round(fa, 2), flat_mae_units_with_n=round(fn, 2), ceiling_vs_flat_all=round(100 * (1 - e / fa), 1),
                    ceiling_vs_flat_same_units=round(100 * (1 - e / fn), 1), studies=dict(collections.Counter(rows[u]['study'] for u in nf).most_common()))
    D['noise_floor'] = dict(new=nfblock(C5), old_check=nfblock(C_OLD))
    best = min(R, key=lambda m: sum(abs(V[m][u] - H(u)) for u in C5))
    D['best_v5'] = dict(model=best, mae=round(sum(abs(V[best][u] - H(u)) for u in C5) / len(C5), 3))
    rem = lambda m, u, th: M[m][u] is not None and abs(M[m][u] - H(u)) <= th
    D['memory'] = dict(ranked_first_run=9, added_without_memory=41, models={})
    for m in OLD:
        d = {}
        for name, C in (('new', C5), ('old', C_OLD)):
            keep = [u for u in C if not rem(m, u, 2.0)]
            d[name] = dict(base=round(skill(m, C), 1), kept=len(keep), removed_pct=round(100 * (len(C) - len(keep)) / len(C), 1), skill=round(skill(m, keep), 1),
                           ci=boot(keep, lambda s: skill(m, s)), memory_within2_pct=round(100 * sum(rem(m, u, 2.0) for u in C) / len(C), 1),
                           predict_within2_pct=round(100 * sum(abs(V[m][u] - H(u)) <= 2 for u in C) / len(C), 1),
                           th1=round(skill(m, [u for u in C if not rem(m, u, 1.0)]), 1), th5=round(skill(m, [u for u in C if not rem(m, u, 5.0)]), 1))
        D['memory']['models'][m] = d
    D['predict_within2_pct_added'] = {BA['models'][m].get('slug'): round(100 * sum(abs(V[m][u] - H(u)) <= 2 for u in C5) / len(C5), 1) for m in NEW}
    json.dump(D, open(HERE / 'newset.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(D['noise_floor'], indent=0)); print(D['best_v5'])
    for m, d in D['memory']['models'].items(): print(m, 'NEW', d['new'], '\n   OLD', d['old'])
