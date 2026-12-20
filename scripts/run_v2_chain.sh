#!/bin/bash
# Runs the v2 queue: for each local model in turn, the v2-numeric track then the v2-categorical track,
# 5 samples per cell, no distributions. One model is loaded at a time (run.py frees it between runs).
# Per-run output: results/v2/results_<track>_<model>.jsonl (rows) and results/v2/run_<track>_<model>.log (console).
# Chain log: results/v2/run_chain.log with start/end timestamps, exit codes and row counts. A failed run is
# recorded and the chain moves on to the next run; nothing is retried.
# Usage: scripts/run_v2_chain.sh [model ...]   (default: qwen3.5-9b gpt-oss-20b qwen3.8-27b)
cd "$(dirname "$0")/.." || exit 1
PY="${PY:-/Users/tanya/code/misperception-bench/.venv/bin/python}"
MODELS=("$@"); [ ${#MODELS[@]} -eq 0 ] && MODELS=(qwen3.5-9b gpt-oss-20b qwen3.8-27b)
mkdir -p results/v2
LOG=results/v2/run_chain.log
stamp() { date "+%Y-%m-%dT%H:%M:%S"; }
echo "$(stamp) chain start models=${MODELS[*]} n=5 distributions=off" >> "$LOG"
T0=$(date +%s)
for m in "${MODELS[@]}"; do
  for track in v2-numeric v2-categorical; do
    out="results/v2/results_${track}_${m}.jsonl"
    con="results/v2/run_${track}_${m}.log"
    echo "$(stamp) start track=$track model=$m -> $out" >> "$LOG"
    t0=$(date +%s)
    "$PY" run.py --track "$track" --models "$m" --n 5 --replay-cached --results "$out" > "$con" 2>&1
    rc=$?
    rows=$( [ -f "$out" ] && wc -l < "$out" | tr -d ' ' || echo 0 )
    echo "$(stamp) end   track=$track model=$m exit=$rc rows=$rows seconds=$(( $(date +%s) - t0 ))" >> "$LOG"
  done
done
echo "$(stamp) chain end total_seconds=$(( $(date +%s) - T0 ))" >> "$LOG"
