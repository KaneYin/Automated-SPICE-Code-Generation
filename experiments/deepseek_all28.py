"""DeepSeek-V4-Flash on all 28 tasks: the 14 hard tasks (Runs 039-040, or 029-030) plus the
other 14 (Runs 057-058). Reads results.json only. summarize_trials.py treats two directories
without -sN shard suffixes as extra trials, so it cannot merge disjoint task sets; this does.

    python3 experiments/deepseek_all28.py

pass@1 = mean over tasks of the per-task pass share; paired difference structured_state minus
full_history with a task bootstrap (10,000 draws, seed 0). Runner errors count as failures.
"""
import json
import random
import re
import statistics
from pathlib import Path

RUNS = Path(__file__).resolve().parents[1] / 'runs' / 'analogcoder_pro'
EASY = ('easy14', '20261203-easy')
PAIRS = {'same day (Runs 039-040 + 057-058)': [('fail14', '20261203-ablate'), EASY],
         'first run (Runs 029-030 + 057-058)': [('fail14', '20261118-1103'), EASY],
         'other 14 tasks only (Runs 057-058)': [EASY]}


def results(mode, parts):
    for kind, stamp in parts:
        path = RUNS / f'api-{mode}-{kind}-x5-af-gate-dsv4flash-deepinfra-{stamp}' / 'results.json'
        yield from json.loads(path.read_text())['results']


def summary(mode, parts):
    per, failed, repaired = {}, 0, 0
    for x in results(mode, parts):
        ok = x['status'] == 'passed'
        per.setdefault(x['task_id'], []).append(ok)
        g = re.search(r'_(\d+)_success\.py$', x.get('success_file') or '')
        if not (ok and g and g.group(1) == '0'):
            failed += 1
            repaired += ok
    return {t: sum(v) / len(v) for t, v in per.items()}, repaired, failed


for label, parts in PAIRS.items():
    full, fr, ff = summary('full_history', parts)
    struct, sr, sf = summary('structured_state', parts)
    tasks = sorted(full)
    diffs = [struct[t] - full[t] for t in tasks]
    rng = random.Random(0)
    boot = sorted(statistics.fmean(diffs[rng.randrange(len(tasks))] for _ in tasks) for _ in range(10_000))
    print(f'{label}: {len(tasks)} tasks; pass@1 full_history {100 * statistics.fmean(full.values()):.1f}%, '
          f'structured_state {100 * statistics.fmean(struct.values()):.1f}%; difference '
          f'{100 * statistics.fmean(diffs):+.1f} pp (95% CI {100 * boot[250]:+.1f} to {100 * boot[9749]:+.1f}); '
          f'tasks better {sum(d > 0 for d in diffs)}, worse {sum(d < 0 for d in diffs)}; '
          f'repair success {fr}/{ff} vs {sr}/{sf}')
