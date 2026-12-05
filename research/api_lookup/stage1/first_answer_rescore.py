#!/usr/bin/env python3
"""Exploratory: first-answer pass rate on tasks 10-13 with the pinned vs a valid filter fallback.

The first answer's request is identical across modes and its evaluation does not depend on later
repairs, so this re-score is exact for first answers. No model calls.
Usage: .venv/bin/python research/api_lookup/stage1/first_answer_rescore.py --out research/api_lookup/data/first_answer_rescore.csv
"""
from __future__ import annotations
import argparse, collections, concurrent.futures, csv, glob, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
from checker_fix_replay import evaluate  # noqa: E402
from baselines.analogcoder_pro.run_local import has_images, response_choice  # noqa: E402

def first_answers(pattern):
    out = []
    for run in sorted(glob.glob(str(ROOT / "runs" / "analogcoder_pro" / pattern))):
        for task in (10, 11, 12, 13):
            for trial_dir in sorted(glob.glob(f"{run}/api_calls/task_{task}/trial_*")):
                for path in sorted(Path(trial_dir).glob("call_*.json")):
                    if path.name.endswith("_summary.json"):
                        continue
                    record = json.loads(path.read_text())
                    if has_images(record["request"]["messages"]):
                        continue
                    content = ((record.get("response") or {}) and (response_choice(record["response"]).get("message") or {}).get("content")) or ""
                    if content.strip():
                        out.append((Path(run).name, task, int(trial_dir.rsplit("_", 1)[1]), content))
                        break
    return out

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pattern", default="api-*dsv4flash*")
    args = parser.parse_args()
    items = first_answers(args.pattern)
    def one(item):
        run, task, trial, content = item
        return {"run": run, "task": task, "trial": trial,
                "pinned_pass": evaluate(task, content, patched=False)[0],
                "fixed_pass": evaluate(task, content, patched=True)[0]}
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(one, items))
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    print(f"{len(rows)} first answers from {len({r['run'] for r in rows})} runs")
    print("pinned checker passes:", sum(r["pinned_pass"] for r in rows), " valid fallback passes:", sum(r["fixed_pass"] for r in rows))
    print("pinned pass but fixed fail (should be 0):", sum(r["pinned_pass"] and not r["fixed_pass"] for r in rows))
    by_task = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        by_task[r["task"]][0] += 1; by_task[r["task"]][1] += r["pinned_pass"]; by_task[r["task"]][2] += r["fixed_pass"]
    for task, (n, a, b) in sorted(by_task.items()):
        print(f"  task {task}: {a}/{n} -> {b}/{n}")

if __name__ == "__main__":
    main()
