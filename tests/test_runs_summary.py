"""Tests for scripts/runs_summary.py: Slurm time limits, cost, and the table."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "runs_summary.py"
_spec = importlib.util.spec_from_file_location("runs_summary", SCRIPT)
assert _spec is not None and _spec.loader is not None
runs_summary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runs_summary)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Every form of sbatch's --time (https://slurm.schedmd.com/sbatch.html).
        ("90", 1.5),  # minutes
        ("90:30", 1.5 + 30 / 3600),  # minutes:seconds
        ("01:00:00", 1.0),  # hours:minutes:seconds
        ("24:00:00", 24.0),
        ("2-12", 60.0),  # days-hours
        ("1-02:30", 26.5),  # days-hours:minutes
        ("1-00:00:30", 24 + 30 / 3600),  # days-hours:minutes:seconds
        # No limit.
        ("UNLIMITED", None),
        ("INFINITE", None),
        ("0", None),
        ("", None),
        (None, None),
    ],
)
def test_hours_reads_every_slurm_form(text, expected):
    result = runs_summary.hours(text)
    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize("text", ["1:2:3:4", "1-2:3:4:5", "abc", "1-", "-5", "1.5"])
def test_hours_refuses_what_slurm_refuses(text):
    with pytest.raises(ValueError):
        runs_summary.hours(text)


@pytest.mark.parametrize(
    ("run", "expected"),
    [
        # One GPU and 6 CPUs: the GPU decides (6.0 > 6 x 0.39 and 6 x 3 x 0.06).
        ({"launcher": "cluster", "slurm": {"cpus_per_task": "6", "gpus": "1"}}, 12.0),
        # CPU only: the CPUs decide.
        ({"launcher": "cluster", "slurm": {"cpus_per_task": "4", "gpus": "0"}}, 3.12),
        # Free: local runs, and all_serial.
        ({"launcher": "local", "slurm": None}, 0.0),
        ({"launcher": "cluster", "slurm": {"partition": "all_serial"}}, 0.0),
        # No "slurm" section: the GPUs the run saw.
        ({"launcher": "cluster", "gpus": ["A40"]}, 12.0),
    ],
)
def test_standard_hours(run, expected):
    assert runs_summary.standard_hours(run, 2.0) == pytest.approx(expected)


def write_run(root: Path, run_id: str, record: dict | str) -> None:
    folder = root / "exp" / run_id
    folder.mkdir(parents=True)
    text = record if isinstance(record, str) else json.dumps(record)
    (folder / "run.json").write_text(text)


def test_reads_runs_root_and_skips_unreadable_records(tmp_path):
    write_run(
        tmp_path,
        "20260101-000000-aaaa",
        {
            "experiment": "exp",
            "run_id": "20260101-000000-aaaa",
            "status": "completed",
            "launcher": "cluster",
            "started_at": "2026-01-01T00:00:00+00:00",
            "ended_at": "2026-01-01T00:30:00+00:00",
            "slurm": {"time": "60", "cpus_per_task": "6", "gpus": "1"},
        },
    )
    write_run(tmp_path, "20260101-000000-bbbb", "{ half-copied")
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        env={**os.environ, "RUNS_ROOT": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "skipped" in result.stderr and "bbbb" in result.stderr
    row = next(line for line in result.stdout.splitlines() if "aaaa" in line)
    assert row.split()[-4:] == ["30.0m", "60m", "50%", "3.00"]
    assert "1 runs, about 3.00 standard hours" in result.stdout
