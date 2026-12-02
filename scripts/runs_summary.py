"""Summarize the runs in outputs/runs/ (local and pulled): status, duration, share of
the time limit, estimated cost.

usage: uv run --locked python scripts/runs_summary.py [<experiment>]

Reads every <runs root>/<experiment>/<run id>/run.json: the runs root is RUNS_ROOT when
set, as the launchers set it, or outputs/runs/. A run.json that can't be read is skipped
with a warning. Mainly useful for choosing time limits (how close runs come to theirs)
and, secondarily, for the budget (ED-0023).

The cost estimates the cluster's billing (docs/engineering/cluster.md): standard hours =
max(CPUs x 0.39, memory GB x 0.06, GPUs x 6.0) x elapsed hours. Memory defaults to
3 GB per CPU, so CPUs or GPUs decide. `all_serial` and local runs are free.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
UNLIMITED = {"UNLIMITED", "INFINITE"}


def runs_root() -> Path:
    """RUNS_ROOT, as the launchers set it, or outputs/runs/ in the repository."""
    return Path(os.environ.get("RUNS_ROOT") or REPO / "outputs" / "runs")


def hours(text: str | None) -> float | None:
    """A Slurm time limit as hours; None when there is none.

    The forms of sbatch's --time: "M", "M:S", "H:M:S", "D-H", "D-H:M", "D-H:M:S".
    "0", "UNLIMITED" and "INFINITE" mean no limit. Anything else raises ValueError.
    """
    if not text:
        return None
    text = text.strip()
    if text.upper() in UNLIMITED:
        return None
    days, dash, rest = text.partition("-")
    if not dash:
        days, rest = "0", text
    parts = rest.split(":")
    if not all(p.isdigit() for p in [days, *parts]) or len(parts) > 3:
        raise ValueError(f"not a Slurm time limit: {text!r}")
    numbers = [int(p) for p in parts]
    if dash:  # D-H, D-H:M, D-H:M:S
        h, m, s = (*numbers, 0, 0)[:3]
    elif len(numbers) == 1:  # M
        h, m, s = 0, numbers[0], 0
    elif len(numbers) == 2:  # M:S
        h, m, s = 0, *numbers
    else:  # H:M:S
        h, m, s = numbers
    total = int(days) * 24 + h + m / 60 + s / 3600
    return total or None


def elapsed_hours(run: dict) -> float | None:
    if not run.get("started_at") or not run.get("ended_at"):
        return None
    start = datetime.fromisoformat(run["started_at"])
    end = datetime.fromisoformat(run["ended_at"])
    return (end - start).total_seconds() / 3600


def standard_hours(run: dict, elapsed: float) -> float:
    slurm = run.get("slurm") or {}
    if run.get("launcher") == "local" or slurm.get("partition") == "all_serial":
        return 0.0
    cpus = int(slurm.get("cpus_per_task") or 0)
    # Runs recorded before the "slurm" section existed: count the GPUs the run saw.
    gpus = int(slurm.get("gpus") or len(run.get("gpus") or []))
    return max(cpus * 0.39, cpus * 3 * 0.06, gpus * 6.0) * elapsed


def main() -> None:
    experiment = sys.argv[1] if len(sys.argv) > 1 else "*"
    runs = runs_root()
    files = sorted(runs.glob(f"{experiment}/*/run.json"))
    if not files:
        sys.exit(f"no runs under {runs}/{experiment}: pull them first (pull.sh)")
    header = (
        f"{'run':<44} {'status':<10} {'gpu':<26} "
        f"{'time':>8} {'limit':>8} {'used':>5} {'stdh':>6}"
    )
    print(header)
    print("-" * len(header))
    total = 0.0
    shown = 0
    for path in files:
        # A run.json that can't be read (half-copied, edited by hand) is reported and
        # skipped: the other runs are still listed.
        try:
            run = json.loads(path.read_text())
            elapsed = elapsed_hours(run)
            limit = hours((run.get("slurm") or {}).get("time"))
            cost = standard_hours(run, elapsed) if elapsed is not None else 0.0
        except (OSError, ValueError, TypeError, AttributeError) as error:
            print(f"warning: skipped {path}: {error}", file=sys.stderr)
            continue
        gpus = run.get("gpus") or []
        gpu = gpus[0].removeprefix("NVIDIA ").removeprefix("GeForce ") if gpus else "-"
        total += cost
        shown += 1
        used = f"{elapsed / limit:.0%}" if elapsed is not None and limit else "-"
        print(
            f"{run.get('experiment', '?') + '/' + run.get('run_id', '?'):<44} "
            f"{run.get('status', '?'):<10} {gpu:<26} "
            f"{(f'{elapsed * 60:.1f}m' if elapsed is not None else '-'):>8} "
            f"{(f'{limit * 60:.0f}m' if limit else '-'):>8} {used:>5} {cost:>6.2f}"
        )
    print(f"\n{shown} runs, about {total:.2f} standard hours in total")


if __name__ == "__main__":
    main()
