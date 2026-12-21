"""Metrics for the v2 numeric track (rows with dataset == "v2" and track == "numeric" in a results file).
Writes results/v2/metrics.md by default.

Same measures as metrics.py, organised by source and item type instead of by Ipsos item:
  quality      ok / refusal / unparseable / out_of_range / truncated per prompt type, pooled and per source
  coverage     pairs with at least one parsed sample per source x prompt type
  flattening   for every item with at least MIN_UNITS units (countries, states, regions or groups): slope of
               f(M_public) on f(H) across units, bootstrap CI, corr, raw SDs; pooled with item fixed effects per
               item type (share-kind items on the logit scale; the rate item on log1p)
  H2a / H2b    lambda = slope of (f(M_plain) - f(T)) on (f(H) - f(T)); compression = slope of f(M_plain) on f(T)
               next to the human slope, per scope: pooled (share-kind items), item_type:*, source:*
  H3           knowing vs saying in raw points: |M_official - T|, |M_public - H|, |M_plain - T|, |M_plain - H|,
               and the median position s of M_plain on the H-T segment (pairs with |H - T| >= 3)
  memory       memory_check within 2 and 5 points of H, corr
f() is the logit of value/100 (clip 0.0005) for share-kind items (item_type share or perception_gap, and the
ESRI 'rate' items that are 0-100 shares), and log(1 + x) for the unbounded inflation rate (scale percent_change),
with x floored at -0.99. H and T are read from the results rows themselves (h_value, t_value), so the file is
self-contained. Run: python3 metrics_v2.py [--results results/v2/results.jsonl] [--out results/v2/metrics.md]
"""
import argparse
import gzip
import json
import os
from collections import defaultdict

import numpy as np

from metrics import boot, demean_by_group, fmt, logit, ols

ROOT = os.path.dirname(os.path.abspath(__file__))
PROMPTS = ["plain", "official", "public_guess", "memory_check"]
MIN_UNITS = 10


def tf(values, kind):
    v = np.asarray(values, dtype=float)
    if kind == "rate":
        return np.log1p(np.maximum(v, -0.99))
    return logit(v)


def load(path, variant="v1"):
    cells = defaultdict(list)        # (model, source, item, unit, prompt) -> parsed values
    pairs = {}                       # (source, item, unit) -> info
    status = defaultdict(lambda: defaultdict(int))  # (model, source, prompt) -> status -> n
    reader = gzip.open if str(path).endswith(".gz") else open
    for line in reader(path, "rt", encoding="utf-8"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not r.get("analysis_included", True):
            continue
        if r.get("dataset") != "v2" or r.get("track") != "numeric" or r.get("prompt_variant", "v1") != variant:
            continue
        pk = (r["source_id"], r["item_id"], r["unit_id"], r.get("wave", ""))   # a unit can appear in several survey waves
        pairs.setdefault(pk, {"H": float(r["h_value"]), "T": float(r["t_value"]), "kind": r.get("kind", "share"), "item_type": r.get("item_type", "share"),
                              "unit_type": r.get("unit_type", "country"), "unit": r.get("unit_name", ""), "truth_type": r.get("truth_type", "")})
        status[(r["model_id"], r["source_id"], r["prompt_type"])][r["parse_status"]] += 1
        if r["parse_status"] == "ok":
            cells[(r["model_id"],) + pk + (r["prompt_type"],)].append(float(r["parsed_value"]))
    return cells, pairs, status


def quality_table(L, status, model, sources):
    L += ["### Response quality", "", "| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |", "|---|---|---|---|---|---|---|---|"]
    for scope in ["pooled"] + sources:
        for pt in PROMPTS:
            st = defaultdict(int)
            for (m, s, p), d in status.items():
                if m == model and p == pt and (scope == "pooled" or s == scope):
                    for k, v in d.items():
                        st[k] += v
            n = sum(st.values())
            if n:
                L.append("| %s | %s | %d | %s |" % (scope, pt, n, " | ".join("%.0f%%" % (100.0 * st.get(k, 0) / n) for k in ["ok", "refusal", "unparseable", "out_of_range", "truncated"])))
    L.append("")


def model_metrics(model, cells, pairs, status, rng, reps):
    L = ["## %s" % model, ""]
    summary = {"model": model}
    med = {k[1:]: float(np.median(v)) for k, v in cells.items() if k[0] == model and v}   # (source,item,unit,prompt) -> median
    sources = sorted({k[0] for k in pairs})
    quality_table(L, status, model, sources)

    # coverage
    L += ["### Coverage (pairs with at least one parsed sample)", "", "| source | pairs | plain | official | public_guess | memory_check |", "|---|---|---|---|---|---|"]
    for s in sources:
        keys = [k for k in pairs if k[0] == s]
        counts = [sum(1 for k in keys if k + (pt,) in med) for pt in PROMPTS]
        L.append("| %s | %d | %s |" % (s, len(keys), " | ".join(str(c) for c in counts)))
    L.append("")

    # flattening per item with >= MIN_UNITS units
    L += ["### Flattening: slope of f(M_public) on f(H) across units, items with %d+ units" % MIN_UNITS, "",
          "Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).", "",
          "| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    items = sorted({(k[0], k[1]) for k in pairs})
    pooled = defaultdict(lambda: ([], [], []))  # item_type -> (x, y, groups)
    for s, item in items:
        keys = [k for k in pairs if k[0] == s and k[1] == item and k + ("public_guess",) in med]
        if len({k[2] for k in keys}) < MIN_UNITS:   # distinct units, not unit x wave rows
            continue
        kind, itype = pairs[keys[0]]["kind"], pairs[keys[0]]["item_type"]
        raw_mp = np.array([med[k + ("public_guess",)] for k in keys]); raw_h = np.array([pairs[k]["H"] for k in keys])
        mp, h = tf(raw_mp, kind), tf(raw_h, kind)
        b, a = ols(h, mp)
        ci = boot(lambda idx: ols(h[idx], mp[idx])[0], len(keys), rng, reps)
        corr = float(np.corrcoef(h, mp)[0, 1]) if np.std(mp) > 0 and np.std(h) > 0 else float("nan")
        uts = "/".join(sorted({pairs[k]["unit_type"] for k in keys}))
        L.append("| %s | %s | %s | %s | %d | %s | [%s, %s] | %s | %s | %s | %s |" % (s, item, itype, uts, len(keys), fmt(b), fmt(ci[0]), fmt(ci[1]), fmt(corr),
                                                                                      fmt(float(np.std(raw_mp, ddof=1)), 1), fmt(float(np.std(raw_h, ddof=1)), 1), fmt(float(np.mean(np.abs(raw_mp - raw_h))), 1)))
        x, y, g = pooled[itype if kind != "rate" else "rate"]
        x += list(h); y += list(mp); g += [s + ":" + item] * len(keys)
    for itype, (x, y, g) in sorted(pooled.items()):
        if len(x) < MIN_UNITS:
            continue
        x, y = np.array(x), np.array(y)
        b, _ = ols(demean_by_group(x, g), demean_by_group(y, g))

        def ps(idx, x=x, y=y, g=g):
            gg = [g[i] for i in idx]
            return ols(demean_by_group(x[idx], gg), demean_by_group(y[idx], gg))[0]
        ci = boot(ps, len(x), rng, reps)
        L.append("| pooled (item FE) | all %s items | %s | | %d | %s | [%s, %s] | | | | |" % (itype, itype, len(x), fmt(b), fmt(ci[0]), fmt(ci[1])))
        summary["flat_" + itype] = b
    L.append("")

    # scopes for the pair-level analyses
    item_types = sorted({p["item_type"] for p in pairs.values()})
    scopes = [("pooled share-kind", lambda p: p["kind"] != "rate")] + [("item_type:" + t, (lambda p, t=t: p["item_type"] == t)) for t in item_types] + \
             [("source:" + s, (lambda p, s=s: s == p["_source"])) for s in sources]
    for k, p in pairs.items():
        p["_source"] = k[0]

    def scoped(fn, prompts):
        return [k for k, p in pairs.items() if fn(p) and all(k + (pt,) in med for pt in prompts)]

    # lambda and compression
    L += ["### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale", "",
          "| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |", "|---|---|---|---|---|---|---|---|"]
    for name, fn in scopes:
        keys = scoped(fn, ["plain"])
        if len(keys) < 5:
            continue
        kinds = {pairs[k]["kind"] for k in keys}
        if len(kinds) > 1:  # never mix logit and log1p in one fit
            keys = [k for k in keys if pairs[k]["kind"] != "rate"]
        kind = pairs[keys[0]]["kind"]
        mp = tf([med[k + ("plain",)] for k in keys], kind); h = tf([pairs[k]["H"] for k in keys], kind); t = tf([pairs[k]["T"] for k in keys], kind)
        lam, _ = ols(h - t, mp - t)
        ci = boot(lambda idx: ols((h - t)[idx], (mp - t)[idx])[0], len(keys), rng, reps)
        bm, am = ols(t, mp); bh, ah = ols(t, h)
        L.append("| %s | %d | %s | [%s, %s] | %s | %s | %s | %s |" % (name, len(keys), fmt(lam), fmt(ci[0]), fmt(ci[1]), fmt(bm), fmt(am), fmt(bh), fmt(ah)))
        if name == "pooled share-kind":
            summary.update({"lambda": lam, "slope_model": bm, "slope_human": bh})
        elif name == "item_type:rate":
            summary.update({"lambda_rate": lam, "slope_model_rate": bm, "slope_human_rate": bh})
    L.append("")

    # H3
    L += ["### H3 knowing vs saying (raw points)", "", "| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |", "|---|---|---|---|---|---|---|"]
    for name, fn in scopes:
        keys = scoped(fn, ["plain", "official", "public_guess"])
        if len(keys) < 5:
            continue
        H = np.array([pairs[k]["H"] for k in keys]); T = np.array([pairs[k]["T"] for k in keys])
        Mo = np.array([med[k + ("official",)] for k in keys]); Mp = np.array([med[k + ("public_guess",)] for k in keys]); Ml = np.array([med[k + ("plain",)] for k in keys])
        gap = np.abs(H - T) >= 3
        s_pos = float(np.median((Ml[gap] - T[gap]) / (H[gap] - T[gap]))) if gap.sum() >= 3 else float("nan")
        L.append("| %s | %d | %s | %s | %s | %s | %s |" % (name, len(keys), fmt(float(np.mean(np.abs(Mo - T))), 1), fmt(float(np.mean(np.abs(Mp - H))), 1), fmt(float(np.mean(np.abs(Ml - T))), 1), fmt(float(np.mean(np.abs(Ml - H))), 1), fmt(s_pos)))
        if name == "pooled share-kind":
            summary.update({"official_err": float(np.mean(np.abs(Mo - T))), "public_err": float(np.mean(np.abs(Mp - H))), "plain_err": float(np.mean(np.abs(Ml - T))), "s_plain": s_pos})
        elif name == "item_type:rate":
            summary.update({"public_err_rate": float(np.mean(np.abs(Mp - H))), "plain_err_rate": float(np.mean(np.abs(Ml - T)))})
    L.append("")

    # memory
    L += ["### Memorization check (memory_check vs H)", "", "| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |", "|---|---|---|---|---|"]
    for name, fn in scopes:
        keys = scoped(fn, ["memory_check"])
        if len(keys) < 5:
            continue
        H = np.array([pairs[k]["H"] for k in keys]); Mm = np.array([med[k + ("memory_check",)] for k in keys])
        w2, w5 = float(np.mean(np.abs(Mm - H) <= 2)), float(np.mean(np.abs(Mm - H) <= 5))
        corr = float(np.corrcoef(Mm, H)[0, 1]) if np.std(Mm) > 0 and np.std(H) > 0 else float("nan")
        L.append("| %s | %d | %.0f%% | %.0f%% | %s |" % (name, len(keys), 100 * w2, 100 * w5, fmt(corr)))
        if name == "pooled share-kind":
            summary["memory_within2"] = w2
    L.append("")
    return L, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(ROOT, "results", "v2", "results.jsonl"))
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "v2", "metrics.md"))
    ap.add_argument("--variant", default="v1")
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    cells, pairs, status = load(args.results, args.variant)
    models = sorted({k[0] for k in cells})
    lines = ["# v2 numeric track metrics", "", "Source: `%s` (%d pairs with truth across %d sources). Cell value = median of parsed samples. "
             "f = logit of value/100 (clip 0.0005) for share-kind items, log(1 + x) for the inflation rate. Flattening uses items with %d or more units; "
             "pooled fits demean within item (item fixed effects). Lambda and compression pool share-kind items only; the rate item is reported separately."
             % (os.path.relpath(args.results, ROOT), len(pairs), len({k[0] for k in pairs}), MIN_UNITS), ""]
    summaries = []
    for m in models:
        L, s = model_metrics(m, cells, dict(pairs), status, rng, args.boot)
        lines += L
        summaries.append(s)
    head = ["| model | lambda (share-kind) | model slope | human slope | flatten slope share items | flatten slope perception_gap items | abs(M_official - T) | abs(M_public - H) | abs(M_plain - T) | s(M_plain) | memory within 2 | lambda rate | model slope rate | human slope rate | abs(M_public - H) rate (pts) |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        head.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            s["model"], fmt(s.get("lambda")), fmt(s.get("slope_model")), fmt(s.get("slope_human")), fmt(s.get("flat_share")), fmt(s.get("flat_perception_gap")),
            fmt(s.get("official_err"), 1), fmt(s.get("public_err"), 1), fmt(s.get("plain_err"), 1), fmt(s.get("s_plain")),
            "n/a" if s.get("memory_within2") is None else "%.0f%%" % (100 * s["memory_within2"]),
            fmt(s.get("lambda_rate")), fmt(s.get("slope_model_rate")), fmt(s.get("slope_human_rate")), fmt(s.get("public_err_rate"), 1)))
    lines = lines[:4] + ["## Summary", ""] + head + [""] + lines[4:]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    open(args.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(head))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
