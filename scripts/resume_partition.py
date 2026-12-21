"""Resume only the models assigned to an already provisioned v2.1 Pod."""
import sys
import run_gguf as queue

PARTITIONS = {"primary": ("sea-lion-v5-9b", "lfm2.5-24b-a2b"),
              "nemotron": ("nemotron-3.5-bolt-e4b",), "qwen4": ("qwen4-35b-a3b",)}

if __name__ == "__main__":
    queue.MODELS = {k: queue.MODELS[k] for k in PARTITIONS[sys.argv[1]]}
    sys.argv[1:] = ["--start"]
    queue.main()
