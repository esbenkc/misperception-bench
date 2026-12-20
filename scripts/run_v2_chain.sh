#!/bin/bash
# Cumulative v2.1 by default. Set VERSION=v2 for historical scoring.
# A fresh output directory keeps replayed cells separate from previous runs.
# Usage: scripts/run_v2_chain.sh [model ...]   (default: qwen3.5-9b gpt-oss-20b qwen3.8-27b)
cd "$(dirname "$0")/.." || exit 1
PY="${PY:-python3}"
MODELS=("$@"); [ ${#MODELS[@]} -eq 0 ] && MODELS=(qwen3.5-9b gpt-oss-20b qwen3.8-27b)
VERSION="${VERSION:-v2.1}"
case "$VERSION" in v2|v2.1) ;; *) echo "Expected v2 or v2.1" >&2; exit 2;; esac
dest=$(mktemp -d "results/chain-$VERSION.XXXXXX") || exit 1
echo "Writing $dest"
LOG="$dest/run_chain.log"
stamp() { date "+%Y-%m-%dT%H:%M:%S"; }
echo "$(stamp) chain start models=${MODELS[*]} n=5 distributions=off" >> "$LOG"
T0=$(date +%s)
for m in "${MODELS[@]}"; do
  for track in "$VERSION-numeric" "$VERSION-categorical"; do
    out="$dest/results_${track}_${m}.jsonl"
    con="$dest/run_${track}_${m}.log"
    echo "$(stamp) start track=$track model=$m -> $out" >> "$LOG"
    t0=$(date +%s)
    "$PY" run.py --track "$track" --models "$m" --n 5 --replay-cached --results "$out" > "$con" 2>&1
    rc=$?
    rows=$( [ -f "$out" ] && wc -l < "$out" | tr -d ' ' || echo 0 )
    echo "$(stamp) end   track=$track model=$m exit=$rc rows=$rows seconds=$(( $(date +%s) - t0 ))" >> "$LOG"
  done
done
echo "$(stamp) chain end total_seconds=$(( $(date +%s) - T0 ))" >> "$LOG"
