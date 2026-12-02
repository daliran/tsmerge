"""Tests for scripts/cluster/run_info.py: the launch record both launchers write (init,
ED-0029), and the status every run ends with (ED-0006), written without losing the rest
of run.json."""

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


# What the launchers pass to init (common.sh's launch_record).
LAUNCH = {
    "RUN_ID": "20260101-000000-abcd",
    "EXPERIMENT": "hello",
    "SWEEP_ID": "",
    "INPUT_RUNS": "",
    "COMMIT": "0123abc",
    "DIRTY": "false",
    "LOCK_HASH": "ff00",
    "UV_VERSION": "0.9.0",
}
# What submit.sh adds for a cluster run: its Slurm options.
SLURM = {
    "S_PROFILE": "gpu",
    "S_ACCOUNT": "account",
    "S_PARTITION": "all_usr_prod",
    "S_CONSTRAINT": "gpu_A40_45G|gpu_L40S_45G",
    "S_NODES": "1",
    "S_NTASKS": "1",
    "S_GPUS": "1",
    "S_CPUS": "6",
    "S_TIME": "01:00:00",
    "S_SIGNAL": "B:TERM@120",
    "S_REQUEUE": "false",
    "S_EXTRA": "--mem=32G",
}


def init(launcher: str, env: dict, *command: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "init", launcher, *command],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_init_writes_the_same_fields_for_both_launchers():
    local = init("local", LAUNCH, "python", "-m", "tsmerge.hello")
    cluster = init("cluster", {**LAUNCH, **SLURM}, "python", "-m", "tsmerge.hello")
    assert local.returncode == 0, local.stderr
    assert cluster.returncode == 0, cluster.stderr
    local_record, cluster_record = json.loads(local.stdout), json.loads(cluster.stdout)
    assert list(local_record) == list(cluster_record)
    for record in (local_record, cluster_record):
        assert record["run_id"] == "20260101-000000-abcd"
        assert record["sweep"] is None
        assert record["inputs"] == []
        assert record["command"] == ["python", "-m", "tsmerge.hello"]
        assert record["git_commit"] == "0123abc"
        assert record["git_dirty"] is False
        assert record["uv_lock_sha256"] == "ff00"
        assert record["uv_version"] == "0.9.0"
        assert record["submitted_at"].endswith("+00:00")
        assert record["status"] == "submitted"
    assert local_record["launcher"] == "local"
    assert local_record["slurm"] is None
    assert cluster_record["launcher"] == "cluster"


def test_init_records_sweep_inputs_and_the_slurm_options():
    inputs = "a/20260101-000000-abcd b/20260101-000000-ef01"
    env = {**LAUNCH, **SLURM, "SWEEP_ID": "grid", "INPUT_RUNS": inputs, "DIRTY": "true"}
    record = json.loads(init("cluster", env, "true").stdout)
    assert record["sweep"] == "grid"
    assert record["inputs"] == inputs.split()
    assert record["git_dirty"] is True
    assert record["slurm"] == {
        "profile": "gpu",
        "account": "account",
        "partition": "all_usr_prod",
        "constraint": "gpu_A40_45G|gpu_L40S_45G",
        "nodes": "1",
        "ntasks": "1",
        "gpus": "1",
        "cpus_per_task": "6",
        "time": "01:00:00",
        "signal": "B:TERM@120",
        "requeue": False,
        "extra_options": "--mem=32G",
    }
    cpu = {**env, "S_PROFILE": "cpu", "S_GPUS": "0", "S_CONSTRAINT": "", "S_EXTRA": ""}
    slurm = json.loads(init("cluster", cpu, "true").stdout)["slurm"]
    assert slurm["constraint"] is None
    assert slurm["extra_options"] is None


def test_init_refuses_an_unknown_launcher():
    result = init("laptop", LAUNCH, "true")
    assert result.returncode != 0
    assert result.stdout == ""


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
