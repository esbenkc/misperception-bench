#!/usr/bin/env bash
# Mac-side controls for one RunPod machine. No API credentials or copied SSH keys.
set -euo pipefail
cd "$(dirname "$0")/.."
cmd=${1:-plan}
plan=${2:-pilot}
case "$plan" in pilot|v2|v2.1) ;; *) echo "Choose pilot, v2 or v2.1" >&2; exit 2;; esac
base=/workspace/misperception
run_dir="$base/runs/$plan"
bundle() {
    COPYFILE_DISABLE=1 tar -czf - run.py parse.py providers.py distributions.py v2data.py \
      metrics.py metrics_v2.py metrics_categorical.py models_runpod.yaml \
      scripts/runpod_job.py scripts/runpod_setup.sh scripts/runpod_server.py \
      scripts/run_gguf.py scripts/gguf_single.py models_gguf.json \
      data/pairs.csv data/items.yaml data/pairs_categorical.csv data/categorical/pairs_categorical_v1.csv \
      prompts/*.txt prompts/v2/*.txt prompts/v2/*.json prompts/categorical/*.txt prompts/categorical/*.json \
      data/v2/*/pairs.csv data/v2/*/pairs_categorical.csv data/v2/*/items.yaml
}
case "$cmd" in
    plan) exec python3 scripts/runpod_job.py "$plan" ;;
    bundle) bundle; exit ;;
    setup|start|status|sync) ;;
    *) echo 'Usage: bash scripts/pod.sh plan|bundle|setup|start|status|sync [pilot|v2|v2.1]' >&2; exit 2 ;;
esac
: "${POD_HOST:?Set POD_HOST to root@IP from the TCP SSH command}"
: "${POD_PORT:?Set POD_PORT to the TCP SSH port}"
ssh_args=(-p "$POD_PORT" -o ServerAliveInterval=30)
if [[ -n "${POD_IDENTITY:-}" ]]; then ssh_args+=(-i "$POD_IDENTITY"); fi
remote() { ssh "${ssh_args[@]}" "$POD_HOST" "$@"; }
case "$cmd" in
    setup)
        remote "set -e; mountpoint -q /workspace || { echo 'No /workspace mount'; exit 1; }; mkdir -p $base/study; df -h /workspace; nvidia-smi -L"
        bundle | remote "tar --no-same-owner --warning=no-unknown-keyword -xzf - -C $base/study"
        remote "set -e; cd $base/study; bash scripts/runpod_setup.sh; $base/.venv/bin/python scripts/runpod_job.py pilot"
        ;;
    start)
        remote "cd $base/study && $base/.venv/bin/python scripts/runpod_job.py $plan --start"
        ;;
    status)
        remote "df -h /workspace; nvidia-smi -L; cd $run_dir && ls -lh && tail -n 15 job.log"
        ;;
    sync)
        # Fetch named output files only. Never execute anything copied back.
        dest=$(mktemp -d "results/runpod-${plan}.XXXXXX")
        remote "cat $run_dir/SHA256SUMS" > "$dest/SHA256SUMS"
        count=0
        while read -r digest name; do
            [[ "$digest" =~ ^[[:xdigit:]]{64}$ && "$name" =~ ^pod-(qwen3\.5-9b|sea-lion-v5-9b)-v2(\.1)?-(numeric|categorical)\.jsonl$ ]] || exit 1
            [[ ! -e "$dest/$name" ]] || exit 1
            remote "cat $run_dir/$name" </dev/null > "$dest/$name"
            count=$((count+1))
        done < "$dest/SHA256SUMS"
        if [[ "$plan" = pilot ]]; then test "$count" = 2; else test "$count" = 4; fi
        (cd "$dest" && shasum -a 256 -c SHA256SUMS)
        remote "cat $base/environment.txt" > "$dest/environment.txt"
        remote "cat $run_dir/job.log" > "$dest/job.log"
        echo "Verified local results in $dest"
        ;;
esac
