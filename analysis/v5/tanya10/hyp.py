import json, statistics as st, collections, pathlib, sys
from load import *
D, QS = json.load(open(pathlib.Path(__file__).parent / "v2_data.json"))
KEYS = [{(x[0], x[1]) for x in D[i]} for i in range(10)]
def mk(i, fn):
    out = []
    for (s, q), rs in by.items():
        if (s, q) not in KEYS[i]: continue
        for m in MODELS:
            e = fn(rs, m)
            if e: out.append([s, q, m, len(e)] + [sum(x[j] for x in e) / len(e) for j in range(len(e[0]))])
    return out
def t1(rs, m):
    e = []
    for r in rs:
        h = H(r); v = val(r, "memory", m)
        if h is None or v is None: continue
        o = [val(r, "memory", x) for x in OPEN if x != m]; o = [x for x in o if x is not None]
        if not o: continue
        e.append([abs(v - h), abs(v - st.mean(o))])
    return e
def cm(rs, m, c="predict", qt=("Personal opinion",)):
    d = collections.defaultdict(lambda: [[], []])
    for r in rs:
        if r["question_type"] not in qt or H(r) is None: continue
        p = val(r, c, m)
        if p is None: continue
        d[r["country"]][0].append(H(r)); d[r["country"]][1].append(p)
    return {k: (st.mean(a), st.mean(b)) for k, (a, b) in d.items()}
def t2(rs, m):
    c = cm(rs, m)
    if len(c) < 20: return []
    return [[st.stdev([a for a, _ in c.values()]), st.stdev([b for _, b in c.values()])]] * len(c)
def t3(rs, m):
    g = {r["respondent_group"]: r for r in rs}
    d, rp = g.get("Democrats"), g.get("Republicans")
    if not d or not rp: return []
    a, b = val(d, "predict", m), val(rp, "predict", m)
    if None in (a, b) or None in (H(d), H(rp)): return []
    return [[abs(a - b), abs(H(d) - H(rp))]] * 2
def pair(c1, c2):
    def f(rs, m):
        e = []
        for r in rs:
            a = H(r) if c1 == "H" else val(r, c1, m)
            b = H(r) if c2 == "H" else val(r, c2, m)
            if a is None or b is None: continue
            e.append([a, b])
        return e
    return f
def t8(rs, m):
    e = []
    for r in rs:
        ref, h, p = num(r["plain_target"]), H(r), val(r, "plain", m)
        if None in (ref, h, p): continue
        e.append([abs(h - ref), abs(p - ref)])
    return e
def t9(rs, m):
    e = []
    for r in rs:
        ref, h, p = num(r["plain_target"]), H(r), val(r, "plain", m)
        if None in (ref, h, p): continue
        e.append([ref, p, h])
    return e
def t10(rs, m):
    rs = sorted(rs, key=lambda r: r["wave"])
    if len(rs) < 10: return []
    ends = rs[:3] + rs[-3:]
    v = [(H(r), val(r, "predict", m)) for r in ends]
    if any(None in x for x in v): return []
    dd = lambda j: st.mean(x[j] for x in v[3:]) - st.mean(x[j] for x in v[:3])
    return [[dd(0), dd(1)]] * 6
FN = [t1, t2, t3, pair("H", "predict"), pair("stance", "H"), pair("H", "stance"), pair("H", "predict"), t8, t9, t10]
def check(rows, i):
    t = {(x[0], x[1], x[2]): x for x in D[i]}
    mm = {(x[0], x[1], x[2]): x for x in rows if x[2] in OPEN}
    both = set(t) & set(mm)
    ok = [k for k in both if t[k][3] == mm[k][3] and all(abs(a - b) < 0.01 for a, b in zip(t[k][4:], mm[k][4:]))]
    bad = [k for k in both if k not in ok][:3]
    return dict(theirs=len(t), mine=len(mm), both=len(both), equal=len(ok)), [(t[k], mm[k]) for k in bad], list(set(t) - set(mm))[:3], list(set(mm) - set(t))[:3]
if __name__ == "__main__":
    which = [int(x) for x in sys.argv[1:]] or range(10)
    for i in which:
        rows = mk(i, FN[i]); c, bad, miss, extra = check(rows, i)
        print("T%d" % (i + 1), c, "frontier rows", sum(x[2] in FRONT for x in rows))
        for b in bad: print("   BAD", b)
        if miss: print("   MISSING", miss)
        if extra: print("   EXTRA", extra)
