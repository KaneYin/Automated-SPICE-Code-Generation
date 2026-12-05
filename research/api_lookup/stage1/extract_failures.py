#!/usr/bin/env python3
"""Pair each failing generation with its feedback and the model's next attempt.

Reads saved API runs (auto-fix on, lint gate) whose repair requests carry the
upstream feedback verbatim (full_history and latest_feedback), and writes one
JSON line per failing generation:

  run, model, mode, task, trial, generation, code, feedback, error_class,
  evidence, next_code, next_error_class (None if the next attempt passed or
  there was no next attempt), next_passed

No model calls. Usage (repo root):
  .venv/bin/python research/api_lookup/stage1/extract_failures.py --out research/api_lookup/data/failures.jsonl
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from context_engineering.state import classify  # noqa: E402
from harness_fixes.extract import upstream_extract  # noqa: E402
from baselines.analogcoder_pro.run_local import has_images, response_choice  # noqa: E402

RUNS = ROOT / "runs" / "analogcoder_pro"


def _text(content):
    if isinstance(content, str):
        return content
    return " ".join(part.get("text", "") for part in content if isinstance(part, dict))


def _sort_key(path):
    return int(path.parts[-3].split("_")[1]), int(path.parts[-2].split("_")[1]), path.name


def _mode(run_dir):
    manifest = run_dir / "manifest.json"
    if manifest.exists():
        config = json.loads(manifest.read_text()).get("config", {})
        return config.get("context_mode", "full_history"), config.get("model", "")
    return None, ""


def _passed_trials(run_dir):
    """{(task, trial): passed} from results.json if present."""
    path = run_dir / "results.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    rows = data if isinstance(data, list) else data.get("results", data.get("rows", []))
    out = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        task = row.get("task_id", row.get("task"))
        trial = row.get("trial", row.get("trial_index", 0))
        passed = row.get("passed", row.get("success"))
        if passed is None and "status" in row:
            passed = row["status"] == "passed"
        if task is not None and passed is not None:
            out[(int(task), int(trial))] = bool(passed)
    return out


def trial_generations(run_dir):
    """{(task, trial): [(answer_text, request_messages_of_this_call)]} for code generations only."""
    trials = collections.defaultdict(list)
    for path in sorted((run_dir / "api_calls").glob("task_*/trial_*/call_*.json"), key=_sort_key):
        if path.name.endswith("_summary.json"):
            continue
        record = json.loads(path.read_text())
        messages = record.get("request", {}).get("messages", [])
        if has_images(messages):
            continue
        response = record.get("response") or {}
        message = response.get("message") or response_choice(response).get("message") or {}
        content = message.get("content") or ""
        if not content.strip():
            continue  # transport failure; upstream retried the same request
        task, trial, _ = _sort_key(path)
        trials[(task, trial)].append((content, messages))
    return trials


def extract(run_dir):
    mode, model = _mode(run_dir)
    if mode not in ("full_history", "latest_feedback"):
        return []
    passed = _passed_trials(run_dir)
    rows = []
    for (task, trial), generations in trial_generations(run_dir).items():
        prefix = generations[0][1][:2]  # system + initial task prompt
        for index, (answer, _) in enumerate(generations):
            if index + 1 >= len(generations):
                continue  # last generation: its feedback was never sent anywhere we can read
            feedback = _text(generations[index + 1][1][-1]["content"])
            error_class, evidence, _, _ = classify(feedback)
            empty, code = upstream_extract(answer)
            next_answer = generations[index + 1][0]
            _, next_code = upstream_extract(next_answer)
            if index + 2 < len(generations):
                next_feedback = _text(generations[index + 2][1][-1]["content"])
                next_class = classify(next_feedback)[0]
                next_passed = False
            else:
                next_class = None
                next_passed = passed.get((task, trial))
            rows.append({
                "run": run_dir.name, "model": model, "mode": mode, "task": task, "trial": trial,
                "generation": index, "code": "" if empty else code, "answer": answer, "prefix": prefix,
                "feedback": feedback,
                "error_class": error_class, "evidence": evidence, "next_code": next_code,
                "next_error_class": next_class, "next_passed": next_passed,
            })
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--glob", default="api-*af-gate*")
    args = parser.parse_args(argv)
    rows = []
    for run_dir in sorted(RUNS.glob(args.glob)):
        if run_dir.is_dir() and (run_dir / "api_calls").exists():
            rows.extend(extract(run_dir))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    counts = collections.Counter(row["error_class"] for row in rows)
    print(f"{len(rows)} failing generations from {len({r['run'] for r in rows})} runs -> {args.out}")
    for name, count in counts.most_common():
        print(f"  {name:22s}{count}")


if __name__ == "__main__":
    main()
