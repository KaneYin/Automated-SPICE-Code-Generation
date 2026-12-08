#!/usr/bin/env python3
"""Re-simulate every saved answer on the filter tasks (10-13) with the pinned and the fixed checker.

Question: how many failures on these tasks were real circuit failures, and how many
were produced by the filter checkers' crashing fallback
(harness_fixes/checker_patches.py, patch `filter-fallback`)?

Scope: every saved run with auto-fix on and the lint gate (`*af-gate*`, smoke runs
excluded), every model, every context mode, every generation that contains code.
Each distinct (task, answer) is evaluated by the real worker (auto-fix on, lint gate)
with the pinned checker. Only an answer whose pinned feedback shows the fallback's
`Unknown argument ac_value` can change under the patch (the patched line runs only
there), so only those are re-evaluated with the patch, plus a random sample of other
failures as a check that nothing else changes. No model calls.

Usage:
  .venv/bin/python research/api_lookup/checker_fix/rescore_all.py --out research/api_lookup/checker_fix/data
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import glob
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "stage2"))

import replay  # noqa: E402
from context_engineering.state import classify  # noqa: E402
from harness_fixes.extract import upstream_extract  # noqa: E402

RUNS = ROOT / "runs" / "analogcoder_pro"
TASKS = (10, 11, 12, 13)
MODELS = (("dsv4flash", "DeepSeek-V4-Flash"), ("gpt6luna", "GPT-6 Luna"), ("llama33-70b", "Llama-3.3-70B"),
          ("qwen36-35b", "Qwen3.6-35B-A3B"), ("qwen35-9b-deepinfra", "qwen3.5-9B (API)"),
          ("qwen35-9b", "qwen3.5:9b (local)"))
FALLBACK_SIGN = "Unknown argument ac_value"


def model_of(run):
    return next(label for tag, label in MODELS if tag in run)


def content_of(record):
    response = record.get("response") or {}
    if response.get("choices"):
        return (response["choices"][0].get("message") or {}).get("content") or ""
    return (response.get("message") or {}).get("content") or ""


def collect():
    rows = []
    for run_dir in sorted(glob.glob(str(RUNS / "*af-gate*"))):
        run = Path(run_dir).name
        if "smoke" in run or not Path(run_dir, "results.json").exists():
            continue
        recorded = {(r["task_id"], r["trial"]): r["status"] == "passed"
                    for r in json.loads(Path(run_dir, "results.json").read_text())["results"]}
        for task in TASKS:
            for trial_dir in sorted(glob.glob(f"{run_dir}/api_calls/task_{task}/trial_*")):
                trial = int(trial_dir.rsplit("_", 1)[1])
                generation = 0
                for path in sorted(Path(trial_dir).glob("call_*.json")):
                    if path.name.endswith("_summary.json"):
                        continue
                    content = content_of(json.loads(path.read_text()))
                    empty, _ = upstream_extract(content)
                    if empty:
                        continue
                    rows.append({"run": run, "model": model_of(run), "mode": run.split("-")[1], "task": task,
                                 "trial": trial, "generation": generation, "call": path.name,
                                 "recorded_trial_pass": recorded.get((task, trial)), "content": content})
                    generation += 1
    return rows


def key_of(task, content):
    return f"{task}:{hashlib.sha256(content.encode()).hexdigest()[:16]}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--check-sample", type=int, default=40)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)

    rows = collect()
    unique = {}
    for row in rows:
        unique.setdefault(key_of(row["task"], row["content"]), (row["task"], row["content"]))
    print(f"{len(rows)} code-bearing generations, {len(unique)} distinct answers, "
          f"{len({r['run'] for r in rows})} runs", flush=True)

    def judge(item, patches=()):
        task, content = item
        passed, feedback, _ = replay.evaluate(task, content, checker_patches=patches)
        return passed, feedback or ""

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        pinned = dict(zip(unique, pool.map(judge, unique.values())))
        print("pinned done", flush=True)
        hit = [k for k, (passed, fb) in pinned.items() if not passed and FALLBACK_SIGN in fb]
        others = [k for k, (passed, fb) in pinned.items() if not passed and FALLBACK_SIGN not in fb]
        sample = random.Random(0).sample(others, min(args.check_sample, len(others)))
        fixed = dict(zip(hit + sample, pool.map(lambda k: judge(unique[k], ("filter-fallback",)), hit + sample)))
        dc25 = dict(zip(hit, pool.map(lambda k: judge(unique[k], ("filter-fallback-dc2v5",)), hit)))

    changed_in_sample = [k for k in sample if fixed[k][0] != pinned[k][0]]
    print(f"fallback-hit answers: {len(hit)}; check sample of other failures: {len(sample)}, "
          f"outcome changed: {len(changed_in_sample)} (expected 0)", flush=True)

    def outcome(key):
        p_pass, p_fb = pinned[key]
        f_pass, f_fb = fixed.get(key, (p_pass, p_fb))
        return {"pinned_pass": p_pass, "pinned_class": "PASS" if p_pass else classify(p_fb)[0],
                "fallback_hit": key in dc25, "fixed_pass": f_pass,
                "fixed_class": "PASS" if f_pass else classify(f_fb)[0],
                "fixed_dc2v5_pass": dc25[key][0] if key in dc25 else f_pass}

    per_answer = []
    for key, (task, content) in unique.items():
        per_answer.append({"key": key, "task": task, **outcome(key)})
    with (args.out / "answers.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(per_answer[0]))
        writer.writeheader()
        writer.writerows(per_answer)
    by_key = {r["key"]: r for r in per_answer}

    generations = []
    for row in rows:
        result = by_key[key_of(row["task"], row["content"])]
        generations.append({k: v for k, v in row.items() if k != "content"} | {k: result[k] for k in result
                                                                                  if k not in ("key", "task")})
    with (args.out / "generations.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(generations[0]))
        writer.writeheader()
        writer.writerows(generations)

    # Trial level: a trial passes if any of its saved generations passes.
    trials = collections.defaultdict(list)
    for g in generations:
        trials[(g["run"], g["model"], g["mode"], g["task"], g["trial"])].append(g)
    trial_rows = []
    for (run, model, mode, task, trial), gens in trials.items():
        gens.sort(key=lambda g: g["generation"])
        trial_rows.append({"run": run, "model": model, "mode": mode, "task": task, "trial": trial,
                           "recorded_pass": gens[0]["recorded_trial_pass"],
                           "pinned_pass": any(g["pinned_pass"] for g in gens),
                           "fixed_pass": any(g["fixed_pass"] for g in gens),
                           "fixed_dc2v5_pass": any(g["fixed_dc2v5_pass"] for g in gens),
                           "first_pinned": gens[0]["pinned_pass"], "first_fixed": gens[0]["fixed_pass"],
                           "hit_fallback": any(g["fallback_hit"] for g in gens),
                           "generations": len(gens)})
    with (args.out / "trials.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(trial_rows[0]))
        writer.writeheader()
        writer.writerows(trial_rows)

    agree = sum(t["recorded_pass"] == t["pinned_pass"] for t in trial_rows if t["recorded_pass"] is not None)
    known = sum(t["recorded_pass"] is not None for t in trial_rows)
    print(f"replay check: pinned trial outcome matches the recorded result in {agree}/{known} trials", flush=True)
    print("pinned pass but fixed fail (expected 0):", sum(g["pinned_pass"] and not g["fixed_pass"] for g in generations))

    failed = [g for g in generations if not g["pinned_pass"]]
    print(f"\nfailing generations (pinned): {len(failed)}; reached the broken fallback: "
          f"{sum(g['fallback_hit'] for g in failed)}; pass once fixed: {sum(g['fixed_pass'] for g in failed)}")
    print("still failing once fixed, by class:",
          collections.Counter(g["fixed_class"] for g in failed if not g["fixed_pass"]).most_common())
    print("fallback hits that still fail once fixed, by class:",
          collections.Counter(g["fixed_class"] for g in failed if g["fallback_hit"] and not g["fixed_pass"]).most_common())

    print("\nper model and mode (trials passing: pinned -> fixed [dc 2.5 variant]; trials that hit the fallback)")
    groups = collections.defaultdict(list)
    for t in trial_rows:
        groups[(t["model"], t["mode"])].append(t)
    for (model, mode), ts in sorted(groups.items()):
        print(f"  {model:20s} {mode:22s} n={len(ts):3d}  {sum(t['pinned_pass'] for t in ts):3d} -> "
              f"{sum(t['fixed_pass'] for t in ts):3d} [{sum(t['fixed_dc2v5_pass'] for t in ts):3d}]  "
              f"hit={sum(t['hit_fallback'] for t in ts)}")


if __name__ == "__main__":
    main()
