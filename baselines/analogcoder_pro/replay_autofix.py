#!/usr/bin/env python3
"""Replay saved model responses through the auto-fix and lint layer. No model calls.

Usage (from the repository root):
    python baselines/analogcoder_pro/replay_autofix.py RUN_DIR [--json OUT] [--tasks N ...]
                                                       [--evaluate changed|all|none]

For every saved generation response in RUN_DIR/api_calls/ (summary and
waveform-analysis calls are skipped), the script extracts the code the way the
upstream runner does, applies auto-fix, and runs the linter. Then, by default
only for responses that auto-fix changed, it evaluates the response twice with
the unchanged upstream checker in a temporary workspace: once with the raw code
and once with auto-fix on. Each evaluation is one generation of the real
worker, with a fake transport that returns the saved response text. The report
shows, per task and response, the rules applied, the lint findings, and whether
the result changed from fail to pass.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_fixes.autofix import autofix  # noqa: E402
from harness_fixes.extract import upstream_extract  # noqa: E402
from harness_fixes.lint import library_subcircuits, lint  # noqa: E402
from baselines.analogcoder_pro.run_local import has_images, response_choice  # noqa: E402

UPSTREAM = HERE / "upstream"


def _call_sort_key(path):
    task = int(path.parts[-3].split("_")[1])
    trial = int(path.parts[-2].split("_")[1])
    return task, trial, path.name


def generation_responses(run_dir, tasks=None):
    """[(task, trial, generation index, call file, response text)] in call order."""
    responses = []
    counters = collections.Counter()
    for path in sorted((Path(run_dir) / "api_calls").glob("task_*/trial_*/call_*.json"), key=_call_sort_key):
        if path.name.endswith("_summary.json"):
            continue  # llm_summary calls are not code generations
        task, trial, _ = _call_sort_key(path)
        if tasks and task not in tasks:
            continue
        record = json.loads(path.read_text())
        messages = record.get("request", {}).get("messages", [])
        if has_images(messages):
            continue  # waveform analysis, not a code generation
        response = record.get("response") or {}
        message = response.get("message") or response_choice(response).get("message") or {}
        content = message.get("content") or ""
        if not content.strip():
            continue  # failed or empty call: upstream retried it
        responses.append((task, trial, counters[(task, trial)], path, content))
        counters[(task, trial)] += 1
    return responses


def evaluation_workspace(directory, task_id, content, autofix_mode=None, lint_mode=None, model="qwen-replay"):
    # Upstream reads the reply via .choices only for model names containing e.g. "qwen".
    """Prepare a one-generation run directory for the real worker. None omits a flag."""
    from baselines.analogcoder_pro.instrumentation import instrument_runtime
    from baselines.analogcoder_pro.run_local import prepare_harness_runtime
    directory = Path(directory)
    config = {"model": model, "endpoint": "http://127.0.0.1:1", "temperature": 0.5, "seed": 42,
              "context": 16384, "max_tokens": 4096, "thinking": False, "vision": False,
              "max_generations": 1, "request_timeout": 1, "context_mode": "full_history"}
    if autofix_mode is not None:
        config["autofix"] = autofix_mode
    if lint_mode is not None:
        config["lint"] = lint_mode
    shutil.copytree(UPSTREAM, directory / "work", ignore=shutil.ignore_patterns("sample_design", "__pycache__"))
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


def run_evaluation(directory, task_id, timeout=600):
    """Run the worker on a prepared workspace; returns (passed, log text)."""
    from baselines.analogcoder_pro.run_local import child_environment
    env = child_environment()
    env["MPLCONFIGDIR"] = str(Path(directory) / "matplotlib")
    try:
        result = subprocess.run([sys.executable, str(Path(__file__).resolve()), "_evaluate", str(directory), str(task_id)],
                                capture_output=True, text=True, timeout=timeout, env=env, cwd=str(ROOT))
        log = result.stdout + result.stderr
    except subprocess.TimeoutExpired as exc:
        log = f"evaluation timed out after {timeout}s\n{exc.stdout or ''}"
    passed = any(Path(directory, "work").glob(f"*/p{task_id}/0/*_success.py"))
    return passed, log


def evaluate(task_id, content, autofix_mode, timeout=600):
    with tempfile.TemporaryDirectory(prefix="replay-autofix-") as temporary:
        workspace = evaluation_workspace(Path(temporary) / "run", task_id, content, autofix_mode=autofix_mode)
        return run_evaluation(workspace, task_id, timeout)[0]


def _evaluate_entry(directory, task_id):
    """Subprocess entry: one generation of the real worker with a fake transport."""
    from baselines.analogcoder_pro import run_local
    content = json.loads((Path(directory) / "response.json").read_text())["content"]

    def fake_api(endpoint, route, payload=None, timeout=30):
        return {"message": {"content": content}, "prompt_eval_count": 0, "eval_count": 0, "done_reason": "stop"}

    run_local.api = fake_api
    run_local.worker(Path(directory), int(task_id), 0)


def replay(run_dir, tasks=None, mode="changed", timeout=600, progress=lambda text: print(text, flush=True)):
    libraries = library_subcircuits([UPSTREAM / "opamp.py"])
    rows = []
    for task, trial, generation, path, content in generation_responses(run_dir, tasks):
        empty, raw = upstream_extract(content)
        row = {"task_id": task, "trial": trial, "generation": generation,
               "call_file": str(path.relative_to(run_dir)), "no_code": bool(empty),
               "rewrites": [], "lint_raw": [], "lint_fixed": [], "evaluated": False,
               "raw_pass": None, "fixed_pass": None, "fail_to_pass": False}
        if not empty:
            fixed = autofix(raw)
            row["rewrites"] = [r.to_dict() for r in fixed.rewrites]
            row["lint_raw"] = [f.to_dict() for f in lint(raw, libraries)]
            row["lint_fixed"] = [f.to_dict() for f in lint(fixed.code, libraries)]
            if mode == "all" or (mode == "changed" and fixed.rewrites):
                if progress:
                    progress(f"evaluating task {task} trial {trial} generation {generation} ({path.name})")
                row["raw_pass"] = evaluate(task, content, "off", timeout)
                row["fixed_pass"] = evaluate(task, content, "on", timeout) if fixed.rewrites else row["raw_pass"]
                row["evaluated"] = True
                row["fail_to_pass"] = row["raw_pass"] is False and row["fixed_pass"] is True
        rows.append(row)
    return rows


def summarize(rows):
    rewrites = collections.Counter(r["rule"] for row in rows for r in row["rewrites"])
    findings = collections.Counter(f["rule"] for row in rows for f in row["lint_fixed"])
    return {"responses": len(rows), "no_code": sum(r["no_code"] for r in rows),
            "responses_with_rewrites": sum(bool(r["rewrites"]) for r in rows),
            "evaluated": sum(r["evaluated"] for r in rows),
            "fail_to_pass": sum(r["fail_to_pass"] for r in rows),
            "pass_to_fail": sum(r["raw_pass"] is True and r["fixed_pass"] is False for r in rows),
            "rewrites_by_rule": dict(rewrites), "lint_findings_after_fix_by_rule": dict(findings)}


def print_report(rows, summary):
    print("| Task | Trial | Gen | Rewrites | Lint after fix | Raw | Fixed | Fail→pass |")
    print("| ---: | ---: | ---: | --- | --- | --- | --- | --- |")
    show = lambda value: "-" if value is None else ("pass" if value else "fail")
    for row in rows:
        if row["no_code"]:
            rewrites, findings = "(no code)", ""
        else:
            rewrites = ", ".join(f"{r['rule']} L{r['line']} `{r['before']}`→`{r['after']}`" for r in row["rewrites"]) or "-"
            findings = ", ".join(f"{f['rule']} L{f['line']}" for f in row["lint_fixed"]) or "-"
        print(f"| {row['task_id']} | {row['trial']} | {row['generation']} | {rewrites} | {findings} | "
              f"{show(row['raw_pass'])} | {show(row['fixed_pass'])} | {'yes' if row['fail_to_pass'] else ''} |")
    print()
    print(json.dumps(summary, indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--json", type=Path, help="Also write rows and summary as JSON")
    parser.add_argument("--tasks", nargs="+", type=int)
    parser.add_argument("--evaluate", choices=("changed", "all", "none"), default="changed",
                        help="Which responses to run through the checker (default: those auto-fix changed)")
    parser.add_argument("--timeout", type=int, default=600, help="Seconds per evaluation")
    args = parser.parse_args(argv)
    if not args.run_dir.is_dir():
        print(f"Run directory not found: {args.run_dir}. Raw runs exist only on the machine that produced them.")
        return 2
    if not (args.run_dir / "api_calls").is_dir():
        print(f"No api_calls/ directory in {args.run_dir}; nothing to replay.")
        return 2
    from baselines.analogcoder_pro.run_local import verify_upstream
    verify_upstream()
    rows = replay(args.run_dir, set(args.tasks) if args.tasks else None, args.evaluate, args.timeout)
    summary = summarize(rows)
    print_report(rows, summary)
    if args.json:
        args.json.write_text(json.dumps({"run_dir": str(args.run_dir), "summary": summary, "rows": rows}, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "_evaluate":
        _evaluate_entry(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(main())
