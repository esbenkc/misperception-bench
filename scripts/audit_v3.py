"""Audit the shipped v3 rows and answer keys without contacting a model or changing the source data."""
import csv
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from survey_archive import survey_inputs
import v2data
import v3data


def audit():
    sources = json.loads(v3data.SOURCES.read_text(encoding="utf-8"))
    previous = v2data.load_meta()["overrides"]
    selected = [p for track in v3data.SMOKE for p in v3data.rows(track)]
    mapped = {p["item_id"] for p in selected if p["track"] == "categorical"
              and set(p["option_map"].values()) == set(p["options"])}
    totals = Counter()
    missing = set()
    counts = []
    for path in sorted((survey_inputs() / "v3").glob("*/pairs*.csv")):
        sid = path.parent.name
        cat = path.name == "pairs_categorical.csv"
        item_path = path.parent / "items.yaml"
        items = v2data.read_items_yaml(item_path) if item_path.exists() else {}
        if not items:
            missing.add(sid)
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        c = Counter()
        for row in rows:
            key = row["item_id"]
            c["rows"] += 1
            c["missing_item"] += key not in items
            c["excluded"] += items.get(key, {}).get("include_in_main") == "false"
            c["region"] += row.get("unit_type") == "region"
            if cat:
                opts = json.loads(row["options"])
                shares = json.loads(row["pct_per_option"])
                truth = row["truth_option"]
                if (truth not in opts or not row["truth_source"].strip() or not 0 <= float(row["pct_correct"]) <= 100
                        or truth not in shares or abs(shares[truth] - float(row["pct_correct"])) > 0.01
                        or any(not 0 <= value <= 100 for value in shares.values())):
                    raise ValueError((sid, key, "invalid categorical reference"))
                majority = next((k for k, v in shares.items() if v > 50), "no_majority")
                if row["public_majority_option"] != majority:
                    raise ValueError((sid, key, "majority mismatch"))
                c["incomplete_shares"] += set(shares) != set(opts)
                c["needs_option_map"] += (set(opts) == {"correct", "not_correct"}
                                          and key not in mapped and not previous.get(key, {}).get("option_map"))
                c["categorical"] += 1
            else:
                if not row["t_source"].strip() or not all(0 <= float(row[k]) <= 100 for k in ("t_value", "h_value")):
                    raise ValueError((sid, key, "invalid numeric reference"))
                c[row["truth_type"]] += 1
                c["approximate"] += row["definition_match"] == "approximate"
                c["numeric"] += 1
        totals.update(c)
        track = "categorical" if cat else "numeric"
        kept = [p for p in selected if (p["source_id"], p["track"]) == (sid, track)]
        counts.append(dict(source=sid, track=track, registered=int(sid in sources),
                           benchmark_rows=len(kept), benchmark_groups=len({p["question_group"] for p in kept}), **c))
    print("Missing item dictionaries:", sorted(missing), file=sys.stderr)
    print("Totals:", dict(totals), file=sys.stderr)
    fields = ["source", "track", "registered", "rows", "region", "missing_item", "excluded", "incomplete_shares",
              "needs_option_map", "same_survey", "external_survey", "official", "approximate",
              "benchmark_rows", "benchmark_groups"]
    writer = csv.DictWriter(sys.stdout, fields, extrasaction="ignore", restval=0, lineterminator="\n")
    writer.writeheader()
    writer.writerows(counts)


if __name__ == "__main__":
    audit()
