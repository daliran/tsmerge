"""Tests for scripts/run_local.sh: recorded local runs, as subprocesses (ED-0029)."""

import hashlib
import json
import os
import signal
import subprocess
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "run_local.sh"
RUN_ID = "20260101-000000-abcd"


def environment(tmp_path: Path, **extra: str) -> dict:
    """The caller's environment, with runs under tmp_path and no per-run variables
    (SWEEP, INPUTS) leaking in from the shell that runs the tests."""
    env = {k: v for k, v in os.environ.items() if k not in {"SWEEP", "INPUTS"}}
    return {**env, "RUNS_ROOT": str(tmp_path), **extra}


def run_local(tmp_path: Path, *command: str, **env: str) -> tuple[int, dict, Path]:
    result = subprocess.run(
        [str(SCRIPT), "test", *command],
        capture_output=True,
        text=True,
        env=environment(tmp_path, **env),
        check=False,
    )
    run_dirs = list((tmp_path / "test").iterdir())
    assert len(run_dirs) == 1, result.stderr
    run_dir = run_dirs[0]
    return result.returncode, json.loads((run_dir / "run.json").read_text()), run_dir


def fake_programs(tmp_path: Path, **scripts: str) -> str:
    """A PATH with these programs replaced by small shell scripts, first in line."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in scripts.items():
        path = bin_dir / name
        path.write_text(f"#!/usr/bin/env bash\n{body}\n")
        path.chmod(0o755)
    return f"{bin_dir}:{os.environ['PATH']}"


def test_completed_run_is_recorded(tmp_path):
    code, record, run_dir = run_local(
        tmp_path, "python", "-c", "import os; print(os.environ['RUN_DIR'])"
    )
    assert code == 0
    assert record["status"] == "completed"
    assert record["exit_code"] == 0
    assert record["launcher"] == "local"
    assert record["sweep"] is None
    assert record["inputs"] == []
    assert record["command"] == [
        "python",
        "-c",
        "import os; print(os.environ['RUN_DIR'])",
    ]
    assert (run_dir / "output.log").read_text().strip() == str(run_dir)
    assert (run_dir / "provenance" / "patch.diff").exists()
    assert not (run_dir / "code").exists(), "the frozen code is removed at the end"


# The fields of a local run.json, in order: those written at launch (the same as a
# cluster run's, run_info.py init), then those added at start and end (runs.md).
LAUNCH_FIELDS = [
    "run_id",
    "experiment",
    "launcher",
    "sweep",
    "inputs",
    "command",
    "git_commit",
    "git_dirty",
    "uv_lock_sha256",
    "uv_version",
    "slurm",
    "submitted_at",
    "status",
]
RUNTIME_FIELDS = [
    "started_at",
    "host",
    "slurm_job_id",
    "gpus",
    "driver",
    "python",
    "torch",
    "torch_cuda",
    "cudnn",
    "gpu_capability",
    "exit_code",
    "ended_at",
]


def test_run_json_has_every_field_with_its_launch_values(tmp_path):
    code, record, run_dir = run_local(tmp_path, "true")
    assert code == 0
    assert list(record) == LAUNCH_FIELDS + RUNTIME_FIELDS
    assert record["run_id"] == run_dir.name
    assert record["experiment"] == "test"
    assert record["slurm"] is None
    assert record["slurm_job_id"] is None
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert record["git_commit"] == commit
    lock = (REPO / "uv.lock").read_bytes()
    assert record["uv_lock_sha256"] == hashlib.sha256(lock).hexdigest()
    uv = subprocess.run(
        ["uv", "--version"], capture_output=True, text=True, check=True
    ).stdout
    assert record["uv_version"] == uv.split()[1]
    for field in ["submitted_at", "started_at", "ended_at"]:
        assert record[field].endswith("+00:00"), field


def test_failed_run_keeps_the_exit_code(tmp_path):
    code, record, _ = run_local(tmp_path, "python", "-c", "raise SystemExit(3)")
    assert code == 3
    assert record["status"] == "failed"
    assert record["exit_code"] == 3


def test_command_runs_from_the_frozen_code(tmp_path):
    code, _, run_dir = run_local(
        tmp_path,
        "python",
        "-c",
        "import os, tsmerge; print(os.getcwd(), tsmerge.__file__)",
    )
    assert code == 0
    cwd, package = (run_dir / "output.log").read_text().split()
    assert cwd == str(run_dir / "code")
    assert package.startswith(str(run_dir / "code"))


def test_sweep_and_inputs_are_recorded(tmp_path):
    inputs = f"other/{RUN_ID} more/{RUN_ID}"
    code, record, _ = run_local(tmp_path, "true", SWEEP="lr-grid", INPUTS=inputs)
    assert code == 0
    assert record["sweep"] == "lr-grid"
    assert record["inputs"] == inputs.split()


def test_provenance_matches_the_working_tree(tmp_path):
    _, record, run_dir = run_local(tmp_path, "true")
    status = subprocess.run(
        ["git", "status", "--porcelain=v1", "-uall"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    recorded = (run_dir / "provenance" / "git-status.txt").read_text()
    patch = (run_dir / "provenance" / "patch.diff").read_text()
    assert recorded == status
    assert record["git_dirty"] is bool(status)
    assert bool(patch) is bool(status), "a patch exactly when the tree is dirty"


@pytest.mark.parametrize(
    ("name", "env"),
    [
        ("Bad Name", {}),
        ("test", {"SWEEP": "Bad Sweep"}),
        ("test", {"INPUTS": "not-a-run"}),
        ("test", {"INPUTS": f"exp/{RUN_ID}/extra"}),
    ],
)
def test_bad_names_create_nothing(tmp_path, name, env):
    result = subprocess.run(
        [str(SCRIPT), name, "true"],
        capture_output=True,
        env=environment(tmp_path, **env),
        check=False,
    )
    assert result.returncode != 0
    assert not any(tmp_path.iterdir())


def test_an_existing_run_folder_is_never_reused(tmp_path):
    # date and od make the run id: fixed here, so the id is one that already exists.
    path = fake_programs(tmp_path, date="echo 20260101-000000", od="echo ' ab cd'")
    existing = tmp_path / "runs" / "test" / RUN_ID
    existing.mkdir(parents=True)
    (existing / "marker").write_text("another run")
    result = subprocess.run(
        [str(SCRIPT), "test", "true"],
        capture_output=True,
        text=True,
        env=environment(tmp_path / "runs", PATH=path),
        check=False,
    )
    assert result.returncode != 0
    assert "already exists" in result.stderr
    assert [p.name for p in existing.iterdir()] == ["marker"]


def test_a_failed_setup_leaves_no_half_made_folder(tmp_path):
    # rsync copies the frozen code, after the run folder exists and before run.json.
    path = fake_programs(tmp_path, rsync="exit 23")
    runs = tmp_path / "runs"
    result = subprocess.run(
        [str(SCRIPT), "test", "true"],
        capture_output=True,
        text=True,
        env=environment(runs, PATH=path),
        check=False,
    )
    assert result.returncode != 0
    assert not any((runs / "test").iterdir()), result.stderr


# Prints a line, then waits; on TERM (what the runner sends it) prints a last line and
# exits 0: that last line must reach output.log.
WAITING = (
    "import signal, sys, time\n"
    "def stop(*_):\n"
    "    print('stopping', flush=True)\n"
    "    sys.exit(0)\n"
    "signal.signal(signal.SIGTERM, stop)\n"
    "print('started', flush=True)\n"
    "time.sleep(60)\n"
)


@pytest.mark.parametrize(
    ("stop", "exit_code"),
    [
        # Ctrl-C: the terminal sends INT to the whole process group.
        (lambda process: os.killpg(process.pid, signal.SIGINT), 130),
        # TERM to the runner only, e.g. `kill <pid>`.
        (lambda process: process.send_signal(signal.SIGTERM), 143),
    ],
    ids=["ctrl-c", "term"],
)
def test_a_stopped_run_is_recorded_as_canceled(tmp_path, stop, exit_code):
    process = subprocess.Popen(
        [str(SCRIPT), "test", "python", "-c", WAITING],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=environment(tmp_path),
        start_new_session=True,
    )
    try:
        deadline = time.monotonic() + 60
        logs = []
        while time.monotonic() < deadline:
            logs = list(tmp_path.glob("test/*/output.log"))
            if logs and "started" in logs[0].read_text():
                break
            time.sleep(0.1)
        else:
            pytest.fail("the run never started")
        stop(process)
        assert process.wait(timeout=30) == exit_code
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
    run_dir = logs[0].parent
    record = json.loads((run_dir / "run.json").read_text())
    assert record["status"] == "canceled"
    assert record["exit_code"] == exit_code
    assert (run_dir / "output.log").read_text().split() == ["started", "stopping"]
    assert not (run_dir / "code").exists()
