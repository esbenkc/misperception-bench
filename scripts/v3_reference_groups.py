"""Reproduce grouped coverage and list the starting evidence for each v3 question."""
import csv
import gzip
import json
import sys
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from survey_archive import survey_inputs
import v2data


def group_id(key):
    for prefix in ("eib_q10_", "perceived_share_cc_", "unicef_cc_climate_change_definition_"):
        if key.startswith(prefix):
            return prefix.rstrip("_")
    return {"immigrant_share_non_eu_born_band": "immigrant_share_non_eu_born",
            "oecd_qk5_qk6_simple_and_compound_interest": "oecd_qk6_compound_interest"}.get(key, key)


def reference(row):
    if row.get("truth_type") in ("same_survey", "external_survey"):
        return "Survey response"
    if row["item_id"] == "immigrants_more_legal_or_illegal":
        return "Proxy"
    if row.get("truth_type") == "official" or row.get("truth_flag") == "official_statistic_band":
        return "Official statistic"
    return "Answer key"


def main():
    with gzip.open(ROOT / "results/v4/raw_runs/cumulative/v2.1/pairs.jsonl.gz") as f:
        old = list(map(json.loads, f))
    baseline = {r["item_id"] for r in old}
    markets = {r["country_iso3"] for r in old if len(r["country_iso3"]) == 3} | {"USA", "GBR"}
    groups = defaultdict(list)
    for path in sorted((survey_inputs() / "v3").glob("*/pairs*.csv")):
        dictionary = path.parent / "items.yaml"
        items = v2data.read_items_yaml(dictionary) if dictionary.exists() else {}
        with path.open() as f:
            for row in csv.DictReader(f):
                key = row["item_id"]
                row["keep"] = items.get(key, {}).get("include_in_main") != "false"
                row["country_row"] = row["keep"] and row.get("unit_type") != "region"
                row["market"] = row.get("country_iso3") or row["unit_id"]
                groups[group_id(key)].append(row)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["question_group", "reference", "merged_rows", "after_exclusions",
                     "country_rows", "markets_retained", "new_vs_v21", "sources", "item_ids",
                     "retained_reference_flags", "excluded_flags", "example_reference"])
    totals = Counter()
    for key, rows in sorted(groups.items()):
        kept = [r for r in rows if r["country_row"]]
        first = (kept or rows)[0]
        evidence = {reference(r) for r in rows}
        assert len(evidence) == 1
        kind = evidence.pop()
        def flags(rr):
            return " | ".join(sorted({r.get("truth_flag") or r.get("definition_match") or
                                      "OECD toolkit" for r in rr}))
        writer.writerow([key, kind, len(rows), sum(r["keep"] for r in rows), len(kept),
                         len({r["market"] for r in kept}), key not in baseline,
                         " | ".join(sorted({r["source_id"] for r in rows})),
                         " | ".join(sorted({r["item_id"] for r in rows})),
                         flags(kept), flags(r for r in rows if not r["keep"]),
                         first.get("t_source") or first["truth_source"]])
        if kept:
            totals[kind, "retained"] += 1
            totals[kind, "new"] += key not in baseline
            totals[kind, "rows"] += len(kept)
    print(totals, file=sys.stderr)
    for field in (None, "keep", "country_row"):
        selected = [r for rows in groups.values() for r in rows if not field or r[field]]
        codes = {r["market"] for r in selected}
        questions = {group_id(r["item_id"]) for r in selected}
        print(field, len(selected), len(questions), len(codes), len(questions-baseline),
              len(codes-markets), file=sys.stderr)


if __name__ == "__main__":
    main()
