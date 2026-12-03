"""Shared loaders, statistics and plot style for the VIZ figures.

Everything here reads saved run artifacts under runs/analogcoder_pro/ only.
No model calls, no network. The runs/ directory is local (ignored by Git), so
these scripts reproduce the figures on the machine that holds the runs.
"""
from __future__ import annotations

import glob
import json
import os
import random
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs" / "analogcoder_pro"
# VIZ_THEME=academic: serif font, grayscale plus two dark accents, separate output folder
THEME = os.environ.get("VIZ_THEME", "default")
OUT = Path(__file__).resolve().parent / ("figures_academic" if THEME == "academic" else "figures")
DATA_OUT = Path(__file__).resolve().parent / "data"

# ---------------------------------------------------------------- modes / color
MODES = ["full_history", "latest_feedback", "llm_summary", "structured_state", "structured_ledger"]
LABEL = {
    "full_history": "Full history (baseline)",
    "latest_feedback": "Latest feedback",
    "llm_summary": "LLM summary",
    "structured_state": "Structured state",
    "structured_ledger": "Structured ledger",
}
SHORT = {
    "full_history": "Full history",
    "latest_feedback": "Latest fb.",
    "llm_summary": "LLM summary",
    "structured_state": "Struct. state",
    "structured_ledger": "Struct. ledger",
}
# Baseline is neutral gray; the four alternatives use slots validated with the
# dataviz validator (light mode, adjacent CVD dE >= 13, normal-vision dE >= 19.6).
COLOR = {
    "full_history": "#8a8985",
    "latest_feedback": "#eda100",
    "llm_summary": "#e87ba4",
    "structured_state": "#2a78d6",
    "structured_ledger": "#1baf7a",
}
MARKER = {m: "o" for m in MODES}
ACCENT, ACCENT2 = "#d50032", "#2a78d6"  # highlight series (fig 1 worst case, fig 8 auto-fix on)
if THEME == "academic":
    COLOR = {
        "full_history": "#3a3a3a",
        "latest_feedback": "#8c8c8c",
        "llm_summary": "#bdbdbd",
        "structured_state": "#1f3864",
        "structured_ledger": "#a50021",
    }
    MARKER = {"full_history": "o", "latest_feedback": "s", "llm_summary": "^",
              "structured_state": "D", "structured_ledger": "v"}
    ACCENT, ACCENT2 = "#a50021", "#1f3864"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#8a8985"
GRID = "#e4e3df"
UIC_RED = "#d50032"


def style():
    plt.rcParams.update({
        "font.family": ["Times New Roman", "serif"] if THEME == "academic" else "Arial",
        "mathtext.fontset": "stix" if THEME == "academic" else "dejavusans",
        "font.size": 11,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK2,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlecolor": INK,
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "legend.frameon": False,
        "figure.dpi": 100,
        "savefig.dpi": 220,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
    })


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    if THEME == "academic":  # slides carry the source line as a caption instead
        for t in list(fig.texts):
            t.remove()
    fig.savefig(path)
    plt.close(fig)
    return path


def write_csv(name, header, rows):
    DATA_OUT.mkdir(parents=True, exist_ok=True)
    path = DATA_OUT / f"{name}.csv"
    with path.open("w") as f:
        f.write(",".join(header) + "\n")
        for r in rows:
            f.write(",".join(str(x) for x in r) + "\n")
    return path


# ---------------------------------------------------------------- loading
@dataclass
class Call:
    phase: str
    gen: int | None
    inp: int
    out: int
    finish: str | None
    cost: float


@dataclass
class Attempt:
    task: int
    trial: int
    status: str
    passed: bool
    first: bool  # passed on the first answer (generation 0)
    calls: list[Call] = field(default_factory=list)

    @property
    def inp(self):
        return sum(c.inp for c in self.calls)

    @property
    def out(self):
        return sum(c.out for c in self.calls)

    @property
    def cost(self):
        return sum(c.cost for c in self.calls)


def _load_calls(d: Path, task: int, trial: int) -> list[Call]:
    calls = []
    for p in sorted(glob.glob(str(d / f"usage/calls/task_{task}/trial_{trial}/call_*.json"))):
        j = json.loads(Path(p).read_text())
        u = j.get("usage") or {}
        raw = j.get("raw_usage") or {}
        cost = raw.get("cost") if isinstance(raw, dict) else None
        calls.append(Call(
            phase=j.get("phase"),
            gen=j.get("generation_index"),
            inp=u.get("input_tokens") or 0,
            out=u.get("output_tokens") or 0,
            finish=j.get("finish_reason"),
            cost=float(cost or 0.0),
        ))
    return calls


def _api_cost(d: Path, task: int, trial: int) -> float:
    """Sum of OpenRouter usage.cost over the raw call records (0 for local runs)."""
    total = 0.0
    for p in glob.glob(str(d / f"api_calls/task_{task}/trial_{trial}/call_*.json")):
        r = (json.loads(Path(p).read_text()).get("response") or {})
        total += float((r.get("usage") or {}).get("cost") or 0.0)
    return total


def load_dir(d: Path, trial_offset: int = 0, with_cost: bool = False) -> dict[tuple[int, int], Attempt]:
    out = {}
    for x in json.loads((d / "results.json").read_text())["results"]:
        g = re.search(r"_(\d+)_success\.py$", x.get("success_file") or "")
        passed = x["status"] == "passed"
        a = Attempt(task=x["task_id"], trial=x["trial"] + trial_offset, status=x["status"],
                    passed=passed, first=passed and bool(g and g.group(1) == "0"))
        a.calls = _load_calls(d, x["task_id"], x["trial"])
        if with_cost:
            c = _api_cost(d, x["task_id"], x["trial"])
            if a.calls:
                # attach the attempt's cost to its first call so Attempt.cost is right
                a.calls[0].cost = c
                for k in a.calls[1:]:
                    k.cost = 0.0
        out[(a.task, a.trial)] = a
    return out


def mode_of(name: str) -> str:
    m = re.match(r"(?:api|mh16k|ctx3|mh)-([a-z_]+?)-(?:all|fail14|capped|remaining|rerun|qwen|af)", name)
    if not m:
        raise ValueError(name)
    return m.group(1)


def is_complete(d: Path) -> bool:
    """True once the runner has finished every planned attempt (results.json is written as it goes)."""
    j = json.loads((d / "results.json").read_text())
    return j.get("finished_attempts", 0) >= j.get("planned_attempts", 0)


def load_group(pattern: str, with_cost: bool = False,
               complete_only: bool = False) -> dict[str, dict[tuple[int, int], Attempt]]:
    """Merge every directory matching the glob by context mode.

    Shards of one mode are merged; a '...-rerun-t<N>-...' directory replaces
    trial N of the same tasks (it was rerun with --trials 1 and the seed that
    reproduces trial N, see EXPERIMENT_LOG.md, Runs 034-038).
    """
    groups: dict[str, dict] = defaultdict(dict)
    reruns = []
    for d in sorted(RUNS.glob(pattern)):
        if not (d / "results.json").exists():
            continue
        if complete_only and not is_complete(d):
            continue
        m = re.search(r"-rerun-t(\d+)-", d.name)
        if m:
            reruns.append((d, int(m.group(1))))
            continue
        groups[mode_of(d.name)].update(load_dir(d, with_cost=with_cost))
    for d, t in reruns:
        groups[mode_of(d.name)].update(load_dir(d, trial_offset=t, with_cost=with_cost))
    return dict(groups)


# ---------------------------------------------------------------- statistics
def per_task(atts: dict[tuple[int, int], Attempt], tasks=None):
    by = defaultdict(list)
    for (t, _), a in atts.items():
        if tasks is None or t in tasks:
            by[t].append(a)
    return dict(sorted(by.items()))


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased estimator used by AnalogCoder / AnalogCoder-Pro: 1 - C(n-c,k)/C(n,k)."""
    from math import comb
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def task_pass_at_k(atts, k, tasks=None):
    pt = per_task(atts, tasks)
    return {t: pass_at_k(len(v), sum(a.passed for a in v), k) for t, v in pt.items()}


def bootstrap_mean(values: list[float], reps=10000, seed=0):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(rng.choice(values) for _ in range(n)) / n for _ in range(reps))
    return sum(values) / n, means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def paired_diff(a_by_task: dict[int, float], b_by_task: dict[int, float], reps=10000, seed=0):
    """Mean over tasks of (a - b), with a task-bootstrap 95% CI."""
    ts = sorted(set(a_by_task) & set(b_by_task))
    diffs = [a_by_task[t] - b_by_task[t] for t in ts]
    return bootstrap_mean(diffs, reps, seed)
