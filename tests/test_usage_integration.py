"""Offline checks for Pro stage patches and the unchanged native transport."""
import ast
from io import BytesIO
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from baselines.analogcoder_pro.instrumentation import HELPER, instrument_source
from baselines.analogcoder_pro import run_local
from usage_accounting.aggregate import load_calls
from usage_accounting.recorder import Recorder, current_context, call_context

ROOT = Path(__file__).resolve().parents[1]


class ProInstrumentationTests(unittest.TestCase):
    def test_five_explicit_stages_preserve_provider_arguments(self):
        source = (ROOT / "baselines/analogcoder_pro/upstream/run.py").read_text()
        patched, provenance = instrument_source(source)
        self.assertEqual(provenance["call_sites"], 5)
        self.assertNotEqual(provenance["source_sha256"], provenance["runtime_sha256"])
        wrappers = [n for n in ast.walk(ast.parse(patched)) if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Name) and n.func.id == "_usage_invoke"]
        observed = []

        def create(**kwargs):
            observed.append((kwargs, current_context()))
            return "answer"

        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        env = dict(client=client, client_vlm=client, args=SimpleNamespace(model="qwen", temperature=.5),
                   optimize_prompt="original optimization prompt", messages=[{"role": "user", "content": "original prompt"}],
                   vlm_model="qwen", messages_vlm=[{"role": "user", "content": "waveform"}], code_id=2)
        exec(HELPER, env)
        phases = set()
        for wrapper in wrappers:
            original_call = wrapper.args[1].body
            before = eval(compile(ast.Expression(original_call), "original", "eval"), env)
            original_kwargs = observed[-1][0]
            result = eval(compile(ast.Expression(wrapper), "instrumented", "eval"), env)
            kwargs, context = observed[-1]
            self.assertEqual(result, before)
            self.assertEqual(kwargs, original_kwargs)
            phases.add(context["phase"])
            if context["phase"] == "initial_generation":
                self.assertEqual(context["generation_index"], 0)
            if context["phase"] == "repair_generation":
                self.assertEqual(context["generation_index"], 2)
            if context["phase"] == "waveform_analysis":
                self.assertEqual(context["diagnoses_generation_index"], 2)
            self.assertEqual(current_context(), {})
        self.assertEqual(phases, {"initial_generation", "repair_generation", "waveform_analysis", "retrieval", "optimization"})
        with self.assertRaises(RuntimeError):
            instrument_source(source + "\n")

    def test_native_payload_seed_and_empty_answer_usage(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            calls = directory / "api_calls/task_1/trial_0"
            calls.mkdir(parents=True)
            config = dict(thinking=False, context=4096, max_tokens=64,
                          endpoint="http://localhost:11434", request_timeout=5)
            recorder = Recorder(directory, "ollama", task_id=1, trial_id=0)
            adapter = run_local.OllamaCompletions(config, calls, 100, recorder=recorder)
            response = dict(message={"content": ""}, prompt_eval_count=20,
                            prompt_eval_cached_count=12, eval_count=5, done_reason="length")
            messages = [{"role": "user", "content": "unchanged"}]
            with patch.object(run_local, "api", return_value=response) as transport:
                with call_context("initial_generation", generation_index=0):
                    with self.assertRaisesRegex(RuntimeError, "no answer"):
                        adapter.create(model="qwen", messages=messages, temperature=.5)
            payload = transport.call_args.args[2]
            self.assertEqual(payload["messages"], messages)
            self.assertEqual(payload["options"], dict(temperature=.5, num_ctx=4096, num_predict=64, seed=100))
            record = load_calls(directory)[0]
            self.assertEqual(record["status"], "completed")
            self.assertEqual(record["usage"]["input_tokens"], 20)
            self.assertEqual(record["usage"]["cached_input_tokens"], 12)
            self.assertEqual(record["phase"], "initial_generation")
            self.assertEqual(json.loads((calls / "call_001.json").read_text())["response"], response)

    def test_missing_usage_and_transport_error(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            calls = directory / "api_calls/task_1/trial_0"
            calls.mkdir(parents=True)
            config = dict(thinking=False, context=4096, max_tokens=64,
                          endpoint="http://localhost:11434", request_timeout=5)
            recorder = Recorder(directory, "ollama", task_id=1, trial_id=0)
            adapter = run_local.OllamaCompletions(config, calls, 100, recorder=recorder)
            with patch.object(run_local, "api", return_value={"message": {"content": "answer"}}):
                answer = adapter.create(model="qwen", messages=[], temperature=.5)
                self.assertFalse(hasattr(answer, "usage"))
            with patch.object(run_local, "api", side_effect=TimeoutError("timeout")):
                with self.assertRaises(TimeoutError):
                    adapter.create(model="qwen", messages=[], temperature=.5)
            records = load_calls(directory)
            self.assertEqual(records[0]["usage"]["input_tokens"], None)
            self.assertEqual(records[1]["status"], "error")


class OpenRouterTransportTests(unittest.TestCase):
    def test_sampling_parameters_are_sent_only_when_set(self):
        base = dict(thinking=False, max_tokens=4096, request_timeout=5)
        with tempfile.TemporaryDirectory() as temporary:
            unset = run_local.OpenRouterCompletions(base, Path(temporary), 100, "test-key", {})
            request = unset.build_request("m", [], .5, 10, 1)
            for name in ("top_p", "top_k", "presence_penalty"):
                self.assertNotIn(name, request)
            config = dict(base, top_p=.95, top_k=20, presence_penalty=1.5)
            request = run_local.OpenRouterCompletions(config, Path(temporary), 100, "test-key", {}) \
                .build_request("m", [], .5, 10, 1)
            self.assertEqual((request["top_p"], request["top_k"], request["presence_penalty"]), (.95, 20, 1.5))

    def test_provider_pin_is_sent_without_fallback(self):
        base = dict(thinking=False, max_tokens=4096, request_timeout=5)
        with tempfile.TemporaryDirectory() as temporary:
            unpinned = run_local.OpenRouterCompletions(base, Path(temporary), 100, "test-key", {})
            self.assertNotIn("provider", unpinned.build_request("m", [], .5, 10, 1))
            pinned = run_local.OpenRouterCompletions(dict(base, provider="deepinfra/fp8"), Path(temporary),
                                                     100, "test-key", {})
            request = pinned.build_request("m", [], .5, 10, 1)
            self.assertEqual(request["provider"], {"only": ["deepinfra/fp8"], "allow_fallbacks": False})

    def test_rate_limit_is_recorded_without_retry(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            calls = directory / "api_calls/task_1/trial_0"
            calls.mkdir(parents=True)
            config = dict(thinking=False, max_tokens=4096, request_timeout=5)
            recorder = Recorder(directory, "openrouter", task_id=1, trial_id=0)
            adapter = run_local.OpenRouterCompletions(config, calls, 100, "test-key", {}, recorder)
            body = {"error": {"metadata": {
                "limit_source": "upstream_provider_shared_pool",
                "provider_name": "Google AI Studio",
                "raw": "private provider payload",
            }}}
            error = HTTPError(run_local.OPENROUTER_ENDPOINT, 429, "rate limit",
                              {"Retry-After": "30", "X-RateLimit-Reset": "1794985200000"},
                              BytesIO(json.dumps(body).encode()))
            with patch.object(run_local, "api", side_effect=error) as transport:
                with self.assertRaisesRegex(RuntimeError, "OpenRouter HTTP 429, Retry-After: 30"):
                    adapter.create(model="google/gemma-4-31b-it:free", messages=[], temperature=.5)
            transport.assert_called_once()
            record, = load_calls(directory)
            self.assertEqual(record["status"], "error")
            self.assertIsNone(record["usage"]["input_tokens"])
            raw_record = json.loads((calls / "call_001.json").read_text())
            self.assertEqual(raw_record["error"], record["error"])
            self.assertIn("X-RateLimit-Reset: 1794985200000", record["error"])
            self.assertIn("limit_source: upstream_provider_shared_pool", record["error"])
            self.assertIn("provider: Google AI Studio", record["error"])
            self.assertNotIn("private provider payload", record["error"])

    def test_transient_errors_are_retried_when_enabled(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            calls = directory / "api_calls/task_1/trial_0"
            calls.mkdir(parents=True)
            config = dict(thinking=False, max_tokens=4096, request_timeout=5, transient_retries=2)
            recorder = Recorder(directory, "openrouter", task_id=1, trial_id=0)
            adapter = run_local.OpenRouterCompletions(config, calls, 100, "test-key", {}, recorder)

            def limited():
                body = {"error": {"metadata": {"limit_source": "upstream_provider_shared_pool"}}}
                return HTTPError(run_local.OPENROUTER_ENDPOINT, 429, "rate limit", {"Retry-After": "40"},
                                 BytesIO(json.dumps(body).encode()))
            success = {"choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}],
                       "usage": {"prompt_tokens": 3, "completion_tokens": 1}}
            with patch.object(run_local, "api", side_effect=[limited(), limited(), success]) as transport, \
                    patch.object(run_local.time, "sleep") as sleep:
                adapter.create(model="m", messages=[], temperature=.5)
            self.assertEqual(transport.call_count, 3)
            self.assertEqual([c.args[0] for c in sleep.call_args_list], [40, 40])  # Retry-After > 15, 30
            raw_record = json.loads((calls / "call_001.json").read_text())
            self.assertEqual(len(raw_record["transport_retries"]), 2)
            self.assertEqual(raw_record["response"], success)
            record, = load_calls(directory)
            self.assertNotEqual(record["status"], "error")

            broken = json.JSONDecodeError("Expecting value", "\n" * 8 + "x", 44)
            tls = run_local.ssl.SSLError("bad record mac")
            with patch.object(run_local, "api", side_effect=[broken, tls, success]) as transport, \
                    patch.object(run_local.time, "sleep"):
                adapter.create(model="m", messages=[], temperature=.5)
            self.assertEqual(transport.call_count, 3)
            with patch.object(run_local, "api", side_effect=TimeoutError("read timed out")) as transport:
                with self.assertRaises(TimeoutError):
                    adapter.create(model="m", messages=[], temperature=.5)
            transport.assert_called_once()

            with patch.object(run_local, "api", side_effect=[limited(), limited(), limited()]), \
                    patch.object(run_local.time, "sleep"):
                with self.assertRaisesRegex(RuntimeError, "OpenRouter HTTP 429"):
                    adapter.create(model="m", messages=[], temperature=.5)


if __name__ == "__main__":
    unittest.main()
