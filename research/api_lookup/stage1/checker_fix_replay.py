#!/usr/bin/env python3
"""Exploratory: how many answers fail only because of the filter checkers' crashing fallback?

For every saved failing generation on tasks 10-13 whose feedback is the fallback's
`Unknown argument ac_value=1`, evaluate the same answer twice with the real worker:
(a) the pinned checker (should fail again), (b) a copy of the checker whose fallback
line uses valid PySpice (`circuit.V('in', 'Vin', circuit.gnd, 'dc 0 ac 1')`). Nothing
else changes. No model calls. The pinned upstream is not modified; the patch is applied
only inside a temporary workspace.

Usage: .venv/bin/python research/api_lookup/stage1/checker_fix_replay.py --out research/api_lookup/data/checker_fix.csv
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "stage2"))

import replay  # noqa: E402  (evaluation_workspace, the capture-feedback worker)

BROKEN = "circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)"
FIXED = "circuit.V('in', 'Vin', circuit.gnd, 'dc 0 ac 1')"
FILTERS = ("LowPass", "HighPass", "BandPass", "BandStop")


def evaluate(task, content, patched):
    import subprocess
    from baselines.analogcoder_pro.run_local import child_environment
    with tempfile.TemporaryDirectory(prefix="checker-fix-") as temporary:
        directory = replay.evaluation_workspace(Path(temporary) / "run", content)
        if patched:
            for name in FILTERS:
                path = directory / "work" / "problem_check" / f"{name}.py"
                text = path.read_text()
                assert BROKEN in text
                path.write_text(text.replace(BROKEN, FIXED))
        env = child_environment()
        env["MPLCONFIGDIR"] = str(HERE.parent / "stage2" / "work" / "mplcache")
        subprocess.run([sys.executable, str(HERE.parent / "stage2" / "replay.py"), "_evaluate", str(directory),
                        str(task)], capture_output=True, text=True, timeout=900, env=env, cwd=str(ROOT))
        passed = any(directory.glob(f"work/*/p{task}/0/*_success.py"))
        feedback_path = directory / "feedback.txt"
        feedback = feedback_path.read_text() if feedback_path.exists() else ""
        return passed, feedback


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--failures", type=Path, default=HERE.parent / "data" / "failures.jsonl")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args(argv)
    rows = [json.loads(line) for line in args.failures.open()]
    rows = [r for r in rows if r["task"] in (10, 11, 12, 13) and "Unknown argument ac_value=1" in r["feedback"]
            and BROKEN.replace(" ", "") not in r["code"].replace(" ", "")]

    def one(row):
        original, _ = evaluate(row["task"], row["answer"], patched=False)
        fixed, feedback = evaluate(row["task"], row["answer"], patched=True)
        from context_engineering.state import classify
        return {"run": row["run"], "model": row["model"].split("/")[-1], "mode": row["mode"], "task": row["task"],
                "trial": row["trial"], "generation": row["generation"], "original_pass": original,
                "fixed_pass": fixed, "fixed_class": None if fixed else classify(feedback)[0]}

    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        out = list(pool.map(one, rows))
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(f"{len(out)} answers that hit the crashing fallback")
    print("original checker passes:", sum(r["original_pass"] for r in out))
    print("fixed fallback passes:  ", sum(r["fixed_pass"] for r in out))
    print("by model:", collections.Counter((r["model"], r["fixed_pass"]) for r in out))
    print("fixed-checker failure classes:", collections.Counter(r["fixed_class"] for r in out if not r["fixed_pass"]))


if __name__ == "__main__":
    main()
