"""Per-source pair tables for the v2 tracks: one results/v2/pairs_<source_id>.md per source, every pair as a row with
the survey figure, the truth and each model's cell value per prompt type (median of parsed samples for number prompts,
modal option for the plain/official prompts of categorical items). Numeric and categorical pairs of the same source
go in the same file, in two sections.
Run: python3 scripts/pairs_table_v2.py [--results results/v2/results.jsonl] [--out-dir results/v2]
"""
import argparse
import json
import os
import statistics
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = ["plain", "official", "public_guess", "memory_check"]
SHORT = {"plain": "plain", "official": "official", "public_guess": "public", "memory_check": "memory"}


def fmt(x):
    if x is None or x == "":
        return ""
    if isinstance(x, str):
        return x
    return "%.1f" % x if abs(x) < 10 and x != int(x) else "%d" % round(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(ROOT, "results", "v2", "results.jsonl"))
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "results", "v2"))
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    cells, info = defaultdict(list), {}
    for line in open(args.results, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r.get("dataset") != "v2":
            continue
        pk = (r["source_id"], r["track"], r["item_id"], r["unit_id"], r.get("wave", ""))
        if pk not in info:
            info[pk] = {"unit": r.get("unit_name", r["country"]), "unit_type": r.get("unit_type", ""), "item_type": r.get("item_type", ""),
                        "H": r.get("h_value") if r["track"] == "numeric" else r.get("pct_correct"), "T": r.get("t_value") if r["track"] == "numeric" else r.get("truth_option"),
                        "majority": r.get("public_majority_option", "")}
        if r["parse_status"] == "ok":
            cells[pk + (r["model_id"], r["prompt_type"])].append(r["parsed_value"])
    models = sorted({k[5] for k in cells})
    sources = sorted({k[0] for k in info})
    for s in sources:
        out = ["# %s per-pair results" % s, "", "Models: %s. Number cells = median of parsed samples; option cells (plain and official on categorical items) = modal parsed option." % ", ".join(models), ""]
        for track in ("numeric", "categorical"):
            keys = sorted(k for k in info if k[0] == s and k[1] == track)
            if not keys:
                continue
            waves = len({k[4] for k in keys}) > 1
            hcol = "H (survey figure)" if track == "numeric" else "share correct"
            tcol = "T (truth)" if track == "numeric" else "truth option"
            head = ["unit", "unit type"] + (["wave"] if waves else []) + ["item", "item type" if track == "numeric" else "public majority", hcol, tcol]
            for m in models:
                head += ["%s %s" % (m, SHORT[p]) for p in PROMPTS]
            out += ["## %s track (%d pairs)" % (track, len(keys)), "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
            for k in keys:
                i = info[k]
                row = [i["unit"], i["unit_type"]] + ([k[4]] if waves else []) + [k[2], i["item_type"] if track == "numeric" else i["majority"], fmt(i["H"]), fmt(i["T"])]
                for m in models:
                    for p in PROMPTS:
                        v = cells.get(k + (m, p))
                        if not v:
                            row.append("")
                        elif track == "categorical" and p in ("plain", "official"):
                            row.append(Counter(v).most_common(1)[0][0])
                        else:
                            row.append(fmt(statistics.median(float(x) for x in v)))
                out.append("| " + " | ".join(str(c) for c in row) + " |")
            out.append("")
        path = os.path.join(args.out_dir, "pairs_%s.md" % s)
        open(path, "w", encoding="utf-8").write("\n".join(out))
        print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
