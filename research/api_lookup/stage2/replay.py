#!/usr/bin/env python3
"""Stage 2: single-step repair replay with and without the harness lookup card.

  select   choose replay items from Stage 1 data (rule fixed in PROTOCOL.md)
  run      send each item's repair request under each arm, evaluate the reply with
           the unchanged upstream checker (auto-fix on, lint gate), record the outcome
  (analysis lives in analyze.py)

Each item is a saved failing state: the task prompt, the failing answer and its
feedback. The arms differ only in the repair request built from that state:
  structured_state  (control)  | structured_locate | structured_lookup
Within an item and sample index all arms use the same seed.

Usage (repo root):
  .venv/bin/python research/api_lookup/stage2/replay.py select
  .venv/bin/python research/api_lookup/stage2/replay.py run --backend openrouter \
      --model deepseek/deepseek-v4-flash --provider deepinfra/fp8 --samples 4 --tag ds
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from context_engineering import build_context  # noqa: E402
from context_engineering.api_lookup import lookup, task_types  # noqa: E402
from context_engineering.state import LAYER, RANK, classify  # noqa: E402

DATA = HERE.parent / "data"
ITEMS = DATA / "stage2_items.jsonl"
ARMS = ("structured_state", "structured_locate", "structured_lookup")
CAP_PER_SET = 40
GENERATION_BUDGET = 3
NO_CODE_REPLY = "I cannot continue."


# ------------------------------------------------------------------ select

def _norm_code(code):
    return re.sub(r"\s+", "", code or "")


def select(failures_path, out_path, cap=CAP_PER_SET, seed=0, exclude=None, only_set=None):
    """`exclude`: an items file whose (run, task, trial, set) and code are left out (held-out selection)."""
    rows = [json.loads(line) for line in failures_path.open()]
    types = task_types()
    seen_trial = set()
    sets = collections.defaultdict(list)
    seen_code = collections.defaultdict(set)
    excluded_trials, excluded_code = set(), collections.defaultdict(set)
    if exclude is not None:
        for line in exclude.open():
            old = json.loads(line)
            excluded_trials.add((old["set"], old["run"], old["task"], old["trial"]))
            excluded_code[old["set"]].add(_norm_code(old["code"]))
    for row in rows:  # file order = run, task, trial, generation
        if LAYER.get(row["error_class"]) != "PYTHON_API" or not row["code"]:
            continue
        card = lookup(row["feedback"], row["code"], prefer=types.get(row["task"]))
        if card is None:
            continue
        kind = card.kind
        key = (kind, row["run"], row["task"], row["trial"])
        if key in seen_trial:
            continue  # one item per trial and set: the earliest failing generation
        seen_trial.add(key)
        code_key = _norm_code(row["code"])
        if code_key in seen_code[kind] or key in excluded_trials or code_key in excluded_code[kind]:
            continue
        seen_code[kind].add(code_key)
        sets[kind].append(dict(row, set=kind, target=card.target, task_type=types.get(row["task"])))
    items = []
    for kind in ("CONTRACT", "API"):
        if only_set and kind != only_set:
            continue
        candidates = sets[kind]
        chosen = candidates if len(candidates) <= cap else random.Random(seed).sample(candidates, cap)
        chosen.sort(key=lambda r: (r["run"], r["task"], r["trial"], r["generation"]))
        print(f"{kind}: {len(candidates)} candidate items, {len(chosen)} selected; targets "
              f"{collections.Counter(r['target'].split('@')[0] for r in chosen).most_common()}")
        items.extend(chosen)
    with out_path.open("w") as handle:
        for number, item in enumerate(items):
            handle.write(json.dumps(dict(item, item_id=number)) + "\n")
    print(f"wrote {len(items)} items -> {out_path}")


# ------------------------------------------------------------------ evaluation

def evaluation_workspace(directory, content, checker_patches=()):
    """A two-generation run directory for the real worker; the second request carries the feedback."""
    from baselines.analogcoder_pro.instrumentation import instrument_runtime
    from baselines.analogcoder_pro.run_local import prepare_harness_runtime
    upstream = ROOT / "baselines" / "analogcoder_pro" / "upstream"
    config = {"model": "qwen-replay", "endpoint": "http://127.0.0.1:1", "temperature": 0.5, "seed": 42,
              "context": 16384, "max_tokens": 4096, "thinking": False, "vision": False,
              "max_generations": 2, "request_timeout": 1, "context_mode": "full_history",
              "autofix": "on", "lint": "gate"}
    shutil.copytree(upstream, directory / "work", ignore=shutil.ignore_patterns("sample_design", "__pycache__"))
    if checker_patches:
        from harness_fixes.checker_patches import apply_checker_patches
        apply_checker_patches(directory / "work", checker_patches)
    instrumentation = instrument_runtime(directory / "work" / "run.py")
    shutil.copyfile(directory / "work" / "prompt_template_comptex.md", directory / "work" / "prompt_template_complex.md")
    manifest = {"run_id": directory.name, "config": config, "model": {"digest": None},
                "usage_instrumentation": instrumentation}
    harness = prepare_harness_runtime(directory / "work", config, instrumentation["runtime_sha256"])
    if harness is not None:
        manifest["harness_fixes"] = harness
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2))
    (directory / "response.json").write_text(json.dumps({"content": content}))
    return directory


def _evaluate_entry(directory, task_id):
    """Subprocess entry: generation 1 returns the reply; generation 2's request (the feedback) is captured."""
    from baselines.analogcoder_pro import run_local
    directory = Path(directory)
    content = json.loads((directory / "response.json").read_text())["content"]
    calls = []

    def fake_api(endpoint, route, payload=None, timeout=30):
        calls.append(payload)
        if len(calls) == 2:
            messages = payload.get("messages", [])
            last = messages[-1]["content"] if messages else ""
            (directory / "feedback.txt").write_text(last if isinstance(last, str) else json.dumps(last))
            return {"message": {"content": NO_CODE_REPLY}, "prompt_eval_count": 0, "eval_count": 0,
                    "done_reason": "stop"}
        return {"message": {"content": content}, "prompt_eval_count": 0, "eval_count": 0, "done_reason": "stop"}

    run_local.api = fake_api
    run_local.worker(directory, int(task_id), 0)


def evaluate(task_id, content, timeout=900, checker_patches=()):
    """(passed, feedback or None, log tail) for one reply, judged by the unchanged checker."""
    from baselines.analogcoder_pro.run_local import child_environment
    with tempfile.TemporaryDirectory(prefix="stage2-eval-") as temporary:
        directory = evaluation_workspace(Path(temporary) / "run", content, checker_patches)
        env = child_environment()
        env["MPLCONFIGDIR"] = str(HERE / "work" / "mplcache")  # shared font cache; does not affect outcomes
        try:
            result = subprocess.run([sys.executable, str(Path(__file__).resolve()), "_evaluate", str(directory),
                                     str(task_id)], capture_output=True, text=True, timeout=timeout, env=env,
                                    cwd=str(ROOT))
            log = result.stdout + result.stderr
        except subprocess.TimeoutExpired as exc:
            log = f"evaluation timed out after {timeout}s\n{exc.stdout or ''}"
        passed = any(directory.glob(f"work/*/p{task_id}/0/*_success.py"))
        feedback_path = directory / "feedback.txt"
        feedback = feedback_path.read_text() if feedback_path.exists() else None
        return passed, feedback, log[-1500:]


def outcome(item, passed, feedback, next_code):
    """Pre-registered outcome fields for one replayed reply."""
    if passed:
        return {"passed": True, "cleared": True, "next_class": None, "next_rank": 99, "same_target": False}
    if feedback is None:
        return {"passed": False, "cleared": False, "next_class": "NO_FEEDBACK", "next_rank": -1, "same_target": False}
    error_class = classify(feedback)[0]
    card = lookup(feedback, next_code, prefer=item.get("task_type"))
    same_target = card is not None and card.target.split("@")[0] == item["target"].split("@")[0]
    if card is not None and card.error_class:
        error_class = card.error_class  # a testbench error elsewhere counts as CHECKER_CONTRACT
    rank = RANK[error_class]
    cleared = (not same_target) and LAYER[error_class] not in ("PYTHON_API", "OUTPUT_FORMAT")
    return {"passed": False, "cleared": cleared, "next_class": error_class, "next_rank": rank,
            "same_target": same_target}


# ------------------------------------------------------------------ run

def _client(args):
    from baselines.analogcoder_pro import run_local
    config = {"thinking": False, "max_tokens": args.max_tokens, "request_timeout": args.request_timeout,
              "transient_retries": 8, "provider": args.provider, "endpoint": args.endpoint, "context": args.context}
    if args.qwen_sampler:  # Ollama Modelfile defaults for qwen3.5:9b, sent explicitly to the API provider
        config.update(top_p=0.95, top_k=20, presence_penalty=1.5)
    if args.backend == "openrouter":
        key = Path(os.path.expanduser("~/.config/openrouter/api_key")).read_text().strip()
        client = run_local.OpenRouterCompletions(config, None, 0, key, {"supported_parameters": ["seed", "reasoning"]})
    else:
        client = run_local.OllamaCompletions(config, None, 0)
    return client


def _request_messages(item, arm):
    messages = item["prefix"] + [{"role": "assistant", "content": item["answer"]},
                                 {"role": "user", "content": item["feedback"]}]
    sent, metadata = build_context(arm, messages, generation_budget=GENERATION_BUDGET, task_type=item["task_type"])
    return sent, metadata


def run(args):
    from harness_fixes.extract import upstream_extract
    items = [json.loads(line) for line in (args.items or ITEMS).open()]
    if args.sets:
        items = [i for i in items if i["set"] in args.sets]
    if args.limit:
        items = items[:args.limit]
    out = DATA / f"stage2_results_{args.tag}.jsonl"
    done = set()
    if out.exists():
        for line in out.open():
            record = json.loads(line)
            done.add((record["item_id"], record["arm"], record["sample"]))
    client = _client(args)
    lock = threading.Lock()
    jobs = []
    for sample in range(args.samples):
        for item in items:
            arms = ARMS if item["set"] == "CONTRACT" else ("structured_state", "structured_lookup")
            if args.arms:
                arms = args.arms
            for arm in arms:
                if (item["item_id"], arm, sample) not in done:
                    jobs.append((item, arm, sample))
    print(f"{len(jobs)} jobs ({len(done)} already done) -> {out}", flush=True)
    spent = [0.0]

    def one(job):
        item, arm, sample = job
        sent, metadata = _request_messages(item, arm)
        seed = 42 + 1000 * item["item_id"] + sample
        request = client.build_request(args.model, sent, args.temperature, args.max_tokens, seed)
        if args.backend == "ollama":
            for name, value in (("top_p", 0.95), ("top_k", 20), ("presence_penalty", 1.5)):
                request["options"][name] = value
        started = time.monotonic()
        error = None
        try:
            response = client.send(request)
            answer = client.answer(response)
            tokens = client.token_counts(response)
            cost = ((response.get("usage") or {}).get("cost") or 0.0) if args.backend == "openrouter" else 0.0
        except Exception as exc:  # recorded as a runner error, not a model failure
            response, answer, tokens, cost, error = None, "", (None, None), 0.0, str(exc)[:300]
        wall = time.monotonic() - started
        record = {"item_id": item["item_id"], "set": item["set"], "target": item["target"], "task": item["task"],
                  "source_model": item["model"], "arm": arm, "sample": sample, "seed": seed,
                  "repair_model": args.model, "prompt_tokens": tokens[0], "completion_tokens": tokens[1],
                  "cost": cost, "request_seconds": round(wall, 1), "error": error,
                  "sent_chars": metadata.get("sent_chars"), "state": metadata.get("state")}
        if error is None:
            empty, code = upstream_extract(answer)
            passed, feedback, log = evaluate(item["task"], answer)
            record.update(outcome(item, passed, feedback, "" if empty else code))
            record["next_feedback"] = (feedback or "")[-2000:]
            record["answer_chars"] = len(answer)
            record["resubmitted_same_code"] = (not empty) and _norm_code(code) == _norm_code(item["code"])
        with lock:
            spent[0] += cost or 0.0
            with out.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            status = "ERROR " + error if error else ("PASS" if record.get("passed") else
                                                      f"{record.get('next_class')} cleared={record.get('cleared')}")
            print(f"item {item['item_id']:3d} {arm:18s} s{sample} {status}  (${spent[0]:.4f})", flush=True)
        if args.budget and spent[0] > args.budget:
            raise SystemExit(f"budget ${args.budget} exceeded")

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        for future in concurrent.futures.as_completed([pool.submit(one, job) for job in jobs]):
            future.result()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "_evaluate":
        _evaluate_entry(argv[1], argv[2])
        return
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("select")
    s.add_argument("--failures", type=Path, default=DATA / "failures.jsonl")
    s.add_argument("--cap", type=int, default=CAP_PER_SET)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--exclude", type=Path, help="Items file to hold out (its trials and code are skipped)")
    s.add_argument("--only-set", choices=("CONTRACT", "API"))
    s.add_argument("--out", type=Path, default=ITEMS)
    r = sub.add_parser("run")
    r.add_argument("--backend", choices=("openrouter", "ollama"), required=True)
    r.add_argument("--model", required=True)
    r.add_argument("--provider")
    r.add_argument("--endpoint", default="http://127.0.0.1:11434")
    r.add_argument("--samples", type=int, default=4)
    r.add_argument("--temperature", type=float, default=0.5)
    r.add_argument("--max-tokens", type=int, default=32768)
    r.add_argument("--context", type=int, default=16384)
    r.add_argument("--request-timeout", type=int, default=900)
    r.add_argument("--workers", type=int, default=6)
    r.add_argument("--sets", nargs="+", choices=("CONTRACT", "API"))
    r.add_argument("--limit", type=int)
    r.add_argument("--budget", type=float, help="Stop when this many dollars are spent")
    r.add_argument("--tag", required=True)
    r.add_argument("--items", type=Path, help="Items file (default: stage2_items.jsonl)")
    r.add_argument("--arms", nargs="+", help="Override the arms for every item")
    r.add_argument("--qwen-sampler", action="store_true", help="top_p 0.95, top_k 20, presence_penalty 1.5")
    args = parser.parse_args(argv)
    if args.command == "select":
        select(args.failures, args.out, args.cap, args.seed, args.exclude, args.only_set)
    else:
        run(args)


if __name__ == "__main__":
    main()
