# Detached RunPod pilot

These instructions document the pilot setup. For the merged survey release, see [Running cumulative v3](RUNNING.md).

Run the study on a single Pod and bring back verified results later. The Mac can disconnect once the Pod has started the job. The Pod must keep running. Stopping it interrupts the job, and terminating it deletes the volume disk.

## Five models on the volume disk

The five text checkpoints live in `/workspace/misperception/models` on the Pod. The [file manifest](models_gguf.json) records the Hugging Face repository, commit, size and SHA-256 for every file. The Pod copy is `models/manifest.json`. GPT-OSS uses MXFP4 and the other four use Q4_K_M. Preserve these distinctions in model metadata.

| Model | Conversion publisher | Files | GB |
|---|---|---:|---:|
| NVIDIA Nemotron 3.5 Bolt E4B | bartowski | 1 | 5.16 |
| Qwen-SEA-LION-v5-9B | AI Singapore | 1 | 5.78 |
| LFM2.5-24B-A2B | LiquidAI | 1 | 14.53 |
| Qwen4-35B-A3B | ggml-org | 3 | 32.90 |
| GPT-OSS-20B (MXFP4) | ggml-org | 1 | 12.11 |

Keep all three Qwen4 parts together. Use part 00001 as the model path. The seven files together take 70.48 GB. To check the transfer or reverify all seven files without starting inference, run these commands on the Pod.

```bash
cd /workspace/misperception
tail -12 fetch_four.log fetch_gpt.log
cd models
python3 -c 'import json; [print(f["sha256"], " "+f["file"]) for f in json.load(open("manifest.json"))]' | sha256sum --check
```

The [llama.cpp b13526 CUDA build](https://github.com/ggml-org/llama.cpp/releases/tag/b13526) is installed under `/workspace/misperception/tools/b13526`. Its archive digest is in `release.json`. Running `/workspace/misperception/tools/b13526/llama-b13526/llama-server --list-devices` detected the L40S. This check loads no weights. Prompt formatting, model loading and response parsing remain untested.

The vLLM pilot below uses a separate pair of BF16 checkpoints and downloads its own weights. It does **not** read the GGUF files. Check the volume quota before using it alongside this collection. Use separate model IDs, output folders and cache keys for any future GGUF runs. Record the llama.cpp build and sampling settings with each result.

## V3 additions on the existing Pods

All paths here are relative to `/workspace/misperception`. The deployed `v3-study` directory contains the country-level source tables, the pinned model manifest and the v3 runner. The v3 release was rebuilt and checked against the local question catalogue on each Pod. Jobs run detached and use `runs/v3-gguf/<partition>/` on the persistent volume.

| Pod | Partition | Models | Start condition |
|---|---|---|---|
| Original | `primary` | SEA-LION, then Liquid | Local v2.1 verification complete |
| Original | `gpt` | GPT-OSS-20B MXFP4, low effort, 512 tokens | Same, separate loopback server on port 18082 |
| Nemotron | `nemotron` | Nemotron 3.5 Bolt E4B | Local v2.1 verification complete |
| Qwen4 | `qwen4` | Qwen4 35B A3B | Local v2.1 verification complete |

Each model has 33,160 distinct calls, 43,280 expanded responses, and 144 question-by-prompt scores. The proxy stays in a separate sensitivity category. Use `tail -5 runs/v3-gguf/*/job.log` to check progress. A completed partition writes `SHA256SUMS` for the compressed response files, settings, question-level scores and summary. Verify in the partition directory with `sha256sum -c SHA256SUMS`. A worker waits up to four hours for the previous report manifest. A failed job can be resumed from its checkpoints on the same Pod with `.venv/bin/python -u v3-study/scripts/v3_pod.py PARTITION --start` from the base directory under a detached session. Use the assigned partition name.

On the original Pod, the combined OpenRouter worker runs v2.1 followed by the 36 new questions. It shares the $1.50 rolling hourly and $5 overall application thresholds across both versions and restores previous charges when resumed. Check `runs/v2.1-openrouter/job.log` and then `runs/v3-openrouter/job.log`. The continuous worker replaces completed requests up to 24 concurrent requests and spaces dispatches by at least 40 ms. It flushes progress about every 48 completions. Keep the original Pod running through both GPU and hosted verification. The scripts do not stop Pods.

The local launcher reads `OPENROUTER_API_KEY` from the Git-ignored, owner-only `.env` in this Mac worktree. Keep this worktree when changing branches. If the worker is interrupted, run `python3 scripts/hosted_local.py --host GATEWAY` here using the original Pod's SSH gateway destination. This starts `combined-study/scripts/hosted_continuous.py --start --with-v3` on the Pod and sends the key via its hidden prompt. No clipboard is needed for a restart. The Pod worker detaches and keeps its copy in memory.

## Quality monitoring and bounded retries

The pilot keeps baseline generations and retries separate. All current workers write under `/workspace/misperception/runs/quality-1`. The monitors read complete checkpoint lines every 45 seconds. The `live-*.csv` files summarize distinct calls by model, track and prompt, and `watch-*.log` records changes in flags. The monitor only reports issues. It does not stop the study or send external notifications.

* At 50 or more calls, flag response coverage below 90%, truncation or decline rates of 5% or more, and zeros on at least 80% of 50 or more valid replies. These are operational review thresholds. A zero alone never triggers a retry.
* A verified baseline produces a second quality table including possible parsing errors. The format check rejects prose containing incidental numbers, detects obvious declines, normalizes minus signs and checks the displayed answer options. A complete signed value like a calendar year in an inflation response gets flagged for review. Review flags, declines, safety blocks and valid answers stay out of the retry queue. Scores and answer keys do not select requests.
* A truncated generation gets an increased token limit on the original prompt and seed (64 to 256, 512 to 1,024 or 1,024 to 2,048). If still malformed, one explicit format reminder is allowed. Empty, malformed and out-of-range answers start at the reminder. No more than two additional generations are requested per distinct cache key. Temporary transport failures use the original providers' bounded backoff.
* The GPU follow-up waits for verified files and obtains the same device lock as the partition. The initial four v2.1 Nemotron format retries used the matching active server. Hosted retries wait for both verified versions and include previous checkpoint charges in the shared $1.50/hour and $5 application limits. If a limit or provider error stops retries, earlier attempts remain on disk. Pods continue billing while running.
* Within `<version>/<model>/`, `quality.csv` describes original replies, `attempts.jsonl` records each follow-up prompt, settings, final text and disposition, and `summary.json` separates distinct requests from expanded records. The separate `sensitivity.jsonl.gz` uses conservative parsing and the first usable retry for each failed cache key. Its original raw text, settings and cache key refer to the baseline. Consult the attempts log for follow-up provenance. Join using `cache_key`. Never concatenate the sensitivity file with baseline results. Use `sha256sum -c SHA256SUMS` in that directory to verify publication.

To resume a GPU follow-up run `.venv/bin/python -u quality-study/scripts/quality_worker.py PARTITION --start` from the Pod base in a detached session. For hosted follow-up use `python3 scripts/hosted_local.py --quality --host GATEWAY` on the Mac. For this deployment the quality directory contains the same runner modules as the main study plus the v2 option mappings. The read-only monitor is launched separately as `.venv/bin/python quality-study/watch/quality_watch.py PARTITION VERSION`. Monitors expire after six hours if the baseline remains unfinished.

## Full v2.1 GGUF run

### Current three-Pod assignment

The original Pod runs SEA-LION and Liquid. The two added L40S Pods each run one model with `scripts/gguf_single.py`, using the same quantization, revisions, sampling and scoring settings. Each Pod writes an independent copy of the output directory on its own persistent volume. Verify each partition before combining them. The expected counts are 107,560 rows on the original Pod and 53,780 on each new Pod. The 16 preflight answers for each reassigned model on the original Pod are excluded from the published results. The original Pod writes progress to `runs/v2.1-gguf/job.log` and the handover and validation messages to `handover.log`. The new Pods write to `launch.log` and `runs/v2.1-gguf/validation.log`.

Run the sync command below once per gateway after its report manifest exists. Treat the three returned directories as separate partitions. A second copy of any partition would duplicate responses.

### Hosted models

The original Pod also runs an independent, CPU-only OpenRouter client under `/workspace/misperception/hosted-study`. Its log, checkpoint and compressed results live under `/workspace/misperception/runs/v2.1-openrouter`. Stopping that Pod interrupts the client even if the local GPU is idle. From the Pod terminal, resume with `cd /workspace/misperception && .venv/bin/python hosted-study/scripts/hosted.py --start`. The hidden prompt accepts an OpenRouter key. The client does not save the key to disk.

Each of GPT-OSS-120B, DeepSeek V4.1 Flash and GLM-5.3 Flash receives 35,795 distinct calls for 53,780 scored rows. The initial 48 pilot calls count toward these totals. GPT-OSS and GLM use low reasoning with a 1,024-token ceiling. GLM rejected disabled reasoning. DeepSeek uses disabled reasoning and a 64-token ceiling. Only the final answer is scored. Reasoning tokens still count toward billed usage. The worker checks reported charges between batches, pacing near $1.50 per rolling hour and pausing near $5 total. These are application thresholds. In-flight calls and provider billing adjustments can affect the final charge. Set an API key limit for a hard provider-side budget.

### Original single-Pod workflow

The detached queue writes to `/workspace/misperception/runs/v2.1-gguf`. Each of the four new models has 35,795 distinct calls covering 53,780 response rows. GPT-OSS-20B is already in the historical MLX archive. The main worker holds the job lock, resumes checkpoints by request key and verifies each compressed output. During SEA-LION a temporary second server on loopback port 18081 advances Liquid checkpoints with the same settings. It checks the active stage between blocks and has a 20-minute limit. Its log denominators refer to individual blocks. Only the main queue publishes final files.

The postprocessor waits for the lock, retries an incomplete queue once and creates `REPORTS.sha256` after validating the identities, counts and hashes. Use the Connect tab's SSH gateway destination in the following commands.

```bash
GATEWAY='REPLACE_WITH_POD_AND_USER@ssh.runpod.io'
python3 scripts/runpod_gateway.py "$GATEWAY" status v2.1-gguf
# After validation.log says FINISHED
python3 scripts/runpod_gateway.py "$GATEWAY" sync v2.1-gguf
```

Sync creates a fresh local results directory with the combined responses, quality counts, settings, both metrics reports and the checksum manifest. Inspect parse failures and truncation before analysis. The job keeps running after the Mac disconnects. The GPU continues billing after the queue finishes until the Pod is stopped. Deleting the Pod also deletes the attached volume disk.

## Matched BF16 pilot

The matched 9B configuration and study files are in `/workspace/misperception/study`. The verified connection uses the interactive **SSH gateway**. Direct TCP authentication failed during setup. Use the gateway hostname from Connect, including the part before the @ sign. The check and status commands do not start inference.

```bash
GATEWAY='REPLACE_WITH_POD_AND_USER@ssh.runpod.io'
python3 scripts/runpod_gateway.py "$GATEWAY" check
# Only after deciding to start inference
python3 scripts/runpod_gateway.py "$GATEWAY" start pilot
python3 scripts/runpod_gateway.py "$GATEWAY" status pilot
# Once SHA256SUMS exists
python3 scripts/runpod_gateway.py "$GATEWAY" sync pilot
```

After a restart, verify the mount and GPU again. Keep the Pod until local sync has verified the output. This Pod uses the older `runpodctl stop pod` syntax. The console Stop button also releases the GPU.

## Provision and prepare a new Pod with direct TCP access

Choose one on-demand L40S (48 GB), the RunPod PyTorch template with CUDA 13.2, a 50 GB container disk and a 100 GB volume disk at `/workspace`. Enable full SSH over TCP. Keep the model server private. Configure a stop time in RunPod if available to cap idle billing. The job itself does not automatically stop or terminate your Pod.

On the Mac, in this worktree, use the address and mapped port shown under Connect → SSH over exposed TCP. Check the SSH host key when first connecting.

```bash
export POD_HOST='root@REPLACE_WITH_PUBLIC_IP'
export POD_PORT='REPLACE_WITH_MAPPED_PORT'
# If needed, set POD_IDENTITY to the local identity file path from the SSH command.
bash scripts/pod.sh plan pilot
bash scripts/pod.sh setup
```

Setup transfers the runner, the v1 and v2 item tables and templates, and the scoring scripts. It excludes Git history, previous results, PDFs, raw data, local models, and environment files. The Pod checks the mount and GPU, installs vLLM 0.35.0 in a separate environment with Python 3.11–3.14, records dependencies, and dry-runs the pilot. This does not launch model inference. Allow setup to finish before closing the Mac.

## Start, check and recover

Only the start command loads model weights and runs inference. The server binds to loopback on the Pod. The worker and server run in detached sessions. After starting, check status for the launch message before disconnecting.

```bash
bash scripts/pod.sh start pilot
bash scripts/pod.sh status pilot
# After completion, with the Pod still accessible
bash scripts/pod.sh sync pilot
```

- Remote results and logs live in `/workspace/misperception/runs/pilot/`. Results are written during the run to .partial files, checked for row count and model identity, and renamed to .jsonl after each track. Check the parse status counts in job.log.
- Weights live in `/workspace/misperception/hf`. The response cache is in `/workspace/misperception/study/results/cache`. After interruption, confirm the Pod address and port and start the same plan again. Completed outputs are checked and skipped. Unfinished tables are rebuilt from the cache with repeated survey rows restored.
- Sync copies only completed result sets, verifies each SHA-256 digest, and copies the dependency snapshot and job log to a new local `results/runpod-pilot.*` folder. It does not stop or terminate anything. If the Pod was stopped, start it again to sync. Check all copies before termination. Storage charges continue while stopped.
- After checking the pilot, use the same commands with `v2.1` in place of `pilot` for 107,560 rows across two models, two tracks, four prompts and five samples. One checkpoint is loaded at a time. The benchmark reuses identical cached pilot cells. If changing settings, use a fresh output directory to avoid mixing analyses.

## Model and sample choices

The 80-row pilot pairs Qwen-SEA-LION-v5-9B with Qwen3.5-9B, both BF16 with thinking disabled, temperature 0.7, top-p 0.8, and 64 output tokens. The two survey items cover climate willingness and vaccine intentions. Five Southeast Asian countries occur in both sources (Indonesia, Malaysia, Philippines, Thailand, Vietnam). Brazil, Germany, India, Japan and the United States provide comparison cases. The pilot is a pipeline check using English prompts, with one sample per cell. It cannot establish a regional training effect.

The other entries in models_runpod.yaml are candidates outside these two plans. Validate parsing before using more models. Liquid's 24B BF16 weights require a larger GPU with room for cache and runtime. Qwen4 is deferred because its full checkpoint contains about 56.8B parameters, exceeding 48 GB in BF16, and the pinned vLLM registry does not list its native architecture. The v2 and v2.1 plans both include v1 and exclude v3. Use v2 only for historical OECD scoring.

[SSH](https://docs.runpod.io/pods/configuration/use-ssh) · [Storage](https://docs.runpod.io/pods/storage/types) · [Lifecycle](https://docs.runpod.io/pods/pod-lifecycle) · [vLLM](https://github.com/vllm-project/vllm/releases/tag/v0.35.0)
