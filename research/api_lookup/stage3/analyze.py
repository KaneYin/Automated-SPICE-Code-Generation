#!/usr/bin/env python3
"""Stage 3 (H3) analysis as fixed in PROTOCOL.md.

Attempt-level pass per arm and block; differences with a 95% bootstrap CI where
attempts are resampled within task (10,000 resamples, seed 0). Also input tokens per
attempt and, per arm, trials that hit a CONTRACT lookup target and their recovery.

Usage: .venv/bin/python research/api_lookup/stage3/analyze.py --stamp 20261205-0002
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
from pathlib import Path
import random
import statistics
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
RUNS = ROOT / "runs" / "analogcoder_pro"
ARMS = ("full_history", "structured_state", "structured_lookup")


def load(stamp, arm, block, prefix="h3", tag="dsv4flash-deepinfra"):
    matches = glob.glob(str(RUNS / f"api-{arm}-{prefix}{block}-x*-af-gate-{tag}-{stamp}"))
    if not matches:
        return []
    data = json.loads((Path(matches[0]) / "results.json").read_text())
    return [dict(r, run_dir=matches[0]) for r in data["results"]]


def boot_diff(a, b, resamples=10000, seed=0):
    """a, b: {task: [0/1,...]}; resample attempts within task."""
    rng = random.Random(seed)
    tasks = sorted(set(a) & set(b))
    diffs = []
    for _ in range(resamples):
        sa = [x for t in tasks for x in (rng.choice(a[t]) for _ in a[t])]
        sb = [x for t in tasks for x in (rng.choice(b[t]) for _ in b[t])]
        diffs.append(statistics.mean(sa) - statistics.mean(sb))
    diffs.sort()
    point = statistics.mean([x for t in tasks for x in a[t]]) - statistics.mean([x for t in tasks for x in b[t]])
    return point, diffs[int(0.025 * resamples)], diffs[int(0.975 * resamples) - 1]


def by_task(rows):
    out = collections.defaultdict(list)
    for r in rows:
        out[r["task_id"]].append(1 if r["status"] == "passed" else 0)
    return out


def contract_hits(rows):
    """(trials with a CONTRACT failure, of which passed) using the lookup on each repair request's feedback."""
    from context_engineering.api_lookup import lookup, task_types
    from context_engineering.state import parse_attempts
    hit = recovered = 0
    for r in rows:
        call_dir = Path(r["run_dir"]) / "api_calls" / f"task_{r['task_id']}" / f"trial_{r['trial']}"
        found = False
        for path in sorted(call_dir.glob("call_*.json")):
            record = json.loads(path.read_text())
            messages = record["request"]["messages"]
            text = json.dumps(messages)
            if "Unknown argument ac_value" in text or "vin1_name" in text or "'Vrfp'" in text:
                found = True
                break
        if found:
            hit += 1
            recovered += r["status"] == "passed"
    return hit, recovered


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stamp", required=True)
    parser.add_argument("--prefix", default="h3", help="Run-name prefix (h3 for Stage 3, h4 for Stage 4)")
    parser.add_argument("--tag", default="dsv4flash-deepinfra", help="Model tag in the run name")
    args = parser.parse_args(argv)
    data = {(arm, block): load(args.stamp, arm, block, args.prefix, args.tag) for arm in ARMS for block in "AB"}
    print("arm               block  passes/attempts  runner_err  input_tok/attempt  output_tok/attempt  cost")
    for (arm, block), rows in data.items():
        if not rows:
            continue
        passed = sum(r["status"] == "passed" for r in rows)
        errors = sum(r["status"] not in ("passed", "failed") for r in rows)
        pin = statistics.mean(r.get("prompt_tokens") or 0 for r in rows)
        pout = statistics.mean(r.get("completion_tokens") or 0 for r in rows)
        results = json.loads((Path(rows[0]["run_dir"]) / "results.json").read_text())
        print(f"{arm:18s} {block}      {passed:3d}/{len(rows):3d} ({passed / len(rows):5.1%})   {errors:3d}"
              f"        {pin:8.0f}          {pout:8.0f}     ${results.get('cost_usd', results.get('cost', 0)) or 0}")
    print()
    for name, treat, ctrl, blocks in (("H3", "structured_lookup", "structured_state", "A"),
                                      ("H3-s1", "structured_lookup", "full_history", "A"),
                                      ("H3-s2", "structured_lookup", "structured_state", "AB"),
                                      ("block-B", "structured_lookup", "structured_state", "B"),
                                      ("block-B", "structured_lookup", "full_history", "B"),
                                      ("explore", "full_history", "structured_state", "A"),
                                      ("explore", "structured_lookup", "full_history", "AB")):
        a = by_task([r for b in blocks for r in data[(treat, b)]])
        c = by_task([r for b in blocks for r in data[(ctrl, b)]])
        if not (set(a) & set(c)):
            continue
        point, low, high = boot_diff(a, c)
        print(f"{name:8s} {treat} - {ctrl} [{blocks}]: {point:+.3f} [{low:+.3f}, {high:+.3f}]")
    print()
    for arm in ARMS:
        rows = data[(arm, "A")] + data[(arm, "B")]
        if not rows:
            continue
        hit, recovered = contract_hits(rows)
        print(f"{arm:18s} trials with a checker-contract failure: {hit}, passed after it: {recovered}")
    print("\nper task, block A:")
    for task in (10, 11, 12, 13):
        print(f"  task {task}: " + "  ".join(
            f"{arm.replace('structured_', '')}={sum(by_task(data[(arm, 'A')])[task])}/{len(by_task(data[(arm, 'A')])[task])}"
            for arm in ARMS if data[(arm, "A")]))


if __name__ == "__main__":
    main()
