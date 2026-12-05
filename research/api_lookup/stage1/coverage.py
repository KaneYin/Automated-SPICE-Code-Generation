#!/usr/bin/env python3
"""Stage 1: offline coverage of the harness lookup on saved PYTHON_API-layer failures.

For every failing generation whose failure class is in the PYTHON_API layer, run
`context_engineering.api_lookup.lookup` and record whether the gate fired, the
card kind and target. Also records where the exception was raised (model code,
checker code, lint only) and, as a relevance proxy for API cards, whether the
model's next attempt (under the baseline) used one of the card's suggestions.

No model calls. Usage (repo root):
  .venv/bin/python research/api_lookup/stage1/coverage.py \
      --failures research/api_lookup/data/failures.jsonl --out research/api_lookup/data/stage1_coverage.csv
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from context_engineering.api_lookup import _in_code, generated_frames, lookup, task_types  # noqa: E402
from context_engineering.state import LAYER  # noqa: E402


def origin(row):
    frames = generated_frames(row["feedback"])
    if not frames:
        return "lint" if "[LINT-" in row["feedback"] else "no_traceback"
    return "model" if _in_code(frames[-1][1], row["code"]) else "checker"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--failures", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--examples", type=Path, help="Write one example card per target here (markdown)")
    args = parser.parse_args(argv)
    rows = [json.loads(line) for line in args.failures.open()]
    api_rows = [r for r in rows if LAYER.get(r["error_class"]) == "PYTHON_API"]
    out = []
    examples = {}
    for row in api_rows:
        card = lookup(row["feedback"], row["code"], prefer=task_types().get(row["task"]))
        used = None
        if card is not None and card.suggestions:
            next_code = row.get("next_code") or ""
            used = any(s.split(".")[-1] in next_code for s in card.suggestions)
        record = {
            "run": row["run"], "model": row["model"].split("/")[-1], "task": row["task"], "trial": row["trial"],
            "generation": row["generation"], "error_class": row["error_class"], "origin": origin(row),
            "card": card.kind if card else "NONE", "target": card.target if card else "",
            "card_chars": len(card.text) if card else 0, "suggestions": "|".join(card.suggestions) if card else "",
            "next_used_suggestion": used, "next_error_class": row["next_error_class"],
            "next_passed": row["next_passed"],
            "next_same_class": row["next_error_class"] == row["error_class"],
        }
        out.append(record)
        if card is not None and card.target not in examples:
            examples[card.target] = (row, card)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)

    print(f"PYTHON_API-layer failing generations: {len(out)}")
    table = collections.Counter((r["origin"], r["card"]) for r in out)
    for (where, kind), n in sorted(table.items()):
        print(f"  origin={where:13s} card={kind:9s} {n}")
    for where in ("checker", "model", "lint"):
        subset = [r for r in out if r["origin"] == where]
        if subset:
            fired = sum(r["card"] != "NONE" for r in subset)
            print(f"coverage[{where}]: {fired}/{len(subset)} = {fired / len(subset):.1%}")
    traceback_rows = [r for r in out if r["origin"] in ("checker", "model")]
    fired = sum(r["card"] != "NONE" for r in traceback_rows)
    print(f"coverage[traceback rows]: {fired}/{len(traceback_rows)} = {fired / max(1, len(traceback_rows)):.1%}")
    targets = collections.Counter(r["target"].split("@")[0] for r in out if r["card"] != "NONE")
    print("top targets:", targets.most_common(12))
    uncovered = collections.Counter((r["origin"], r["error_class"]) for r in out if r["card"] == "NONE")
    print("uncovered:", uncovered.most_common())
    if args.examples:
        lines = ["# Example lookup cards (one per target)\n"]
        for target, (row, card) in sorted(examples.items()):
            lines += [f"## {target}  ({row['model'].split('/')[-1]}, task {row['task']}, {row['error_class']})",
                      "", "```", card.text, "```", ""]
        args.examples.write_text("\n".join(lines))


if __name__ == "__main__":
    main()
