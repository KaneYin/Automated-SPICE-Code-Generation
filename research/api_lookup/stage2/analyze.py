#!/usr/bin/env python3
"""Stage 2 analysis, fixed in PROTOCOL.md before any replay result was seen.

For each set (CONTRACT, API) and each pair of arms, the per-item rate is the mean
of the outcome over that item's samples without runner errors; the effect is the
mean over items of the paired difference, with a 95% item-bootstrap interval
(10,000 resamples, seed 0) and a task-cluster bootstrap as a sensitivity check.

Usage: .venv/bin/python research/api_lookup/stage2/analyze.py --tag ds [--tag qwen ...]
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path
import random
import statistics

DATA = Path(__file__).resolve().parent.parent / "data"
COMPARISONS = {
    "CONTRACT": [("structured_lookup", "structured_state", "H2"), ("structured_lookup", "structured_locate", "H2b"),
                 ("structured_locate", "structured_state", "explore"),
                 ("structured_lookup_v2", "structured_lookup", "H2c"),
                 ("structured_lookup_v2", "structured_state", "explore")],
    "API": [("structured_lookup", "structured_state", "H1")],
}
OUTCOMES = ("cleared", "passed")


def load(tag):
    records = [json.loads(line) for line in (DATA / f"stage2_results_{tag}.jsonl").open()]
    return records


def per_item(records, outcome):
    """{(item, arm): mean outcome over samples without runner errors}."""
    values = collections.defaultdict(list)
    for r in records:
        if r.get("error") is None:
            values[(r["item_id"], r["arm"])].append(1.0 if r[outcome] else 0.0)
    return {key: statistics.mean(v) for key, v in values.items()}


def bootstrap(diffs, clusters=None, resamples=10000, seed=0):
    rng = random.Random(seed)
    if not diffs:
        return float("nan"), float("nan")
    if clusters is None:
        means = []
        for _ in range(resamples):
            sample = [diffs[rng.randrange(len(diffs))] for _ in diffs]
            means.append(statistics.mean(sample))
    else:
        groups = collections.defaultdict(list)
        for d, c in zip(diffs, clusters):
            groups[c].append(d)
        keys = list(groups)
        means = []
        for _ in range(resamples):
            sample = [d for _ in keys for d in groups[keys[rng.randrange(len(keys))]]]
            means.append(statistics.mean(sample))
    means.sort()
    return means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1]


FILTER_TARGETS = ("LowPass.py:9", "HighPass.py:9", "BandPass.py:9", "BandStop.py:9")


def copied_checker_line(record):
    """The reply put the checker's invalid `ac_value=1` call in its own code (raised there, not in the checker)."""
    return (not record.get("passed") and record.get("next_class") == "PYTHON_ERROR"
            and "Unknown argument ac_value" in (record.get("next_feedback") or ""))


def analyze(records, label, subset=None):
    if subset == "filters":
        records = [r for r in records if r["target"] in FILTER_TARGETS]
        label += " [filter items]"
    print(f"\n=== {label}: {len(records)} replies, runner errors {sum(r.get('error') is not None for r in records)}, "
          f"cost ${sum(r.get('cost') or 0 for r in records):.4f}")
    items = {r["item_id"]: r for r in records}
    rows = []
    for set_name, comparisons in COMPARISONS.items():
        set_items = sorted(i for i, r in items.items() if r["set"] == set_name)
        if not set_items:
            continue
        arms = sorted({r["arm"] for r in records if r["set"] == set_name})
        for outcome in OUTCOMES:
            table = per_item([r for r in records if r["set"] == set_name], outcome)
            rates = {arm: statistics.mean([table[(i, arm)] for i in set_items if (i, arm) in table])
                     for arm in arms if any((i, arm) in table for i in set_items)}
            print(f"{set_name} {outcome}: " + ", ".join(f"{arm}={rate:.3f}" for arm, rate in rates.items())
                  + f"  (items={len(set_items)})")
            for treatment, control, name in comparisons:
                paired = [i for i in set_items if (i, treatment) in table and (i, control) in table]
                diffs = [table[(i, treatment)] - table[(i, control)] for i in paired]
                if not diffs:
                    continue
                low, high = bootstrap(diffs)
                clow, chigh = bootstrap(diffs, clusters=[items[i]["task"] for i in paired])
                better = sum(d > 0 for d in diffs)
                worse = sum(d < 0 for d in diffs)
                print(f"  {name:8s} {treatment} - {control}: {statistics.mean(diffs):+.3f} "
                      f"[{low:+.3f}, {high:+.3f}] item-boot; [{clow:+.3f}, {chigh:+.3f}] task-cluster; "
                      f"items better/worse/tied {better}/{worse}/{len(diffs) - better - worse}")
                rows.append({"label": label, "set": set_name, "outcome": outcome, "hypothesis": name,
                             "treatment": treatment, "control": control, "effect": statistics.mean(diffs),
                             "ci_low": low, "ci_high": high, "cluster_low": clow, "cluster_high": chigh,
                             "items": len(diffs), "better": better, "worse": worse})
    # Secondary descriptives
    by_arm = collections.defaultdict(list)
    for r in records:
        if r.get("error") is None:
            by_arm[(r["set"], r["arm"])].append(r)
    for (set_name, arm), group in sorted(by_arm.items()):
        tokens = [r["completion_tokens"] for r in group if isinstance(r.get("completion_tokens"), int)]
        prompt = [r["prompt_tokens"] for r in group if isinstance(r.get("prompt_tokens"), int)]
        resub = sum(bool(r.get("resubmitted_same_code")) for r in group)
        copied = sum(copied_checker_line(r) for r in group)
        same = sum(bool(r.get("same_target")) for r in group)
        print(f"  {set_name:8s} {arm:18s} n={len(group):3d} prompt_tok={statistics.mean(prompt) if prompt else 0:7.0f} "
              f"completion_tok={statistics.mean(tokens) if tokens else 0:6.0f} same_target={same:3d} "
              f"resubmitted={resub:3d} copied_checker_line={copied:3d} next_classes={collections.Counter(r['next_class'] for r in group).most_common(4)}")
    by_target = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in records:
        if r.get("error") is None:
            by_target[r["target"].split("@")[0]][r["arm"]].append(1.0 if r["cleared"] else 0.0)
    print("  cleared by target:")
    for target, arms in sorted(by_target.items(), key=lambda kv: -sum(len(v) for v in kv[1].values())):
        print(f"    {target:28s} " + "  ".join(f"{arm.replace('structured_', '')}={statistics.mean(v):.2f}(n={len(v)})"
                                               for arm, v in sorted(arms.items())))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tag", action="append", required=True)
    parser.add_argument("--out", type=Path, help="Write the comparison rows as CSV")
    parser.add_argument("--filters", action="store_true", help="Also report the filter-checker items alone")
    args = parser.parse_args(argv)
    rows = []
    for tag in args.tag:
        rows += analyze(load(tag), tag)
        if args.filters:
            rows += analyze(load(tag), tag, subset="filters")
    if args.out and rows:
        import csv
        with args.out.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
