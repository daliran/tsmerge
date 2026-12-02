"""Tests for scripts/cluster/run_info.py's end phase: the status every run ends with
(ED-0006), written without losing the rest of run.json."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "cluster" / "run_info.py"


def end(record: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "end", str(record), *args],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    ("args", "status", "exit_code"),
    [
        (["0"], "completed", 0),
        (["3"], "failed", 3),
        (["143", "timeout"], "timeout", 143),
        (["143", "canceled"], "canceled", 143),
        (["143", "stopped"], "stopped", 143),
    ],
)
def test_end_records_the_status(tmp_path, args, status, exit_code):
    record = tmp_path / "run.json"
    record.write_text(json.dumps({"run_id": "x", "status": "running"}))
    assert end(record, *args).returncode == 0
    info = json.loads(record.read_text())
    assert info["status"] == status
    assert info["exit_code"] == exit_code
    assert info["run_id"] == "x", "the other fields are kept"
    assert info["ended_at"].endswith("+00:00")
    assert [p.name for p in tmp_path.iterdir()] == ["run.json"], "no temporary file"


def test_unknown_phase_is_refused(tmp_path):
    record = tmp_path / "run.json"
    record.write_text("{}")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "finish", str(record)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert record.read_text() == "{}"
