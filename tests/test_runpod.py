"""Exercise the pilot without a GPU, external connections, or writes to the study cache."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import providers
import run
from scripts.runpod_server import command

CONFIG = Path(run.ROOT) / "models_runpod.yaml"
MODELS = run.load_models(CONFIG)


class PodTests(unittest.TestCase):
    def test_server_config(self):
        for model in MODELS:
            flags = command(model)
            self.assertIn("--host 127.0.0.1", flags)
            self.assertIn("--revision " + model["revision"], flags)
            self.assertIn("--served-model-name " + providers.pod_alias(model), flags)

    def test_wrong_server(self):
        with patch.object(providers, "_pod_request", return_value={"data": [{"id": "other"}]}):
            with self.assertRaises(providers.ProviderError):
                providers.check_pod(MODELS[0])

    def test_matched_9b(self):
        keys = []
        for m in MODELS[:2]:
            s = run.settings_for(m, 1)
            self.assertEqual(s["seed"], 1001)
            self.assertEqual(s["dtype"], "bfloat16")
            self.assertFalse(json.loads(s["thinking_kwargs"])["enable_thinking"])
            self.assertEqual((s["temperature"], s["top_p"]), (0.7, 0.8))
            keys.append(run.cache_key(m, "hello", 1, s))
            self.assertNotEqual(keys[-1], run.cache_key(m, "hello", 1, dict(s, revision="changed")))
        self.assertNotEqual(*keys)

    def test_both_tracks(self):
        for m in MODELS[:2]:
            for track, n in [("v2-numeric", 56), ("v2-categorical", 72)]:
                alias = providers.pod_alias(m)
                def fake(route, body=None):
                    if route == "/models":
                        return {"data": [{"id": alias}]}
                    self.assertEqual(route, "/chat/completions")
                    self.assertEqual(body["model"], alias)
                    self.assertEqual(body["chat_template_kwargs"], {"enable_thinking": False})
                    prompt = body["messages"][0]["content"]
                    text = "A" if "letter" in prompt.lower() else "42"
                    return {"model": alias, "choices": [{"message": {"content": text}, "finish_reason": "stop"}]}
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder)/"output.jsonl"
                    args = ["run.py", "--track", track, "--models-file", str(CONFIG),
                            "--models", m["model_id"], "--smoke", "--replay-cached", "--results", str(path)]
                    with patch.object(run, "CACHE_DIR", folder), patch("sys.argv", args), \
                            patch.object(providers, "_pod_request", side_effect=fake), \
                            contextlib.redirect_stdout(io.StringIO()):
                        run.main()
                    rows = [json.loads(line) for line in path.read_text().splitlines()]
                    self.assertEqual(len(rows), n)
                    self.assertEqual({r["parse_status"] for r in rows}, {"ok"})
                    self.assertEqual({r["served_model"] for r in rows}, {alias})
                    self.assertEqual({r["prompt_type"] for r in rows}, set(run.PROMPT_TYPES))
