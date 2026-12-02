"""Tests for the helpers in scripts/cluster/common.sh that need no cluster: what both
launchers share (names, run id, provenance, the launch record), the target pull.sh
accepts, the patch of uncommitted changes (ED-0007), and the GPU constraint (ED-0027).
Each helper runs in bash, after sourcing common.sh as the scripts do."""

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
COMMON = REPO / "scripts" / "cluster" / "common.sh"
DEFAULTS = REPO / "scripts" / "cluster" / "defaults.sh"
RUN_ID = "20260101-000000-abcd"


def bash(script: str, cwd: Path = REPO, **env: str) -> subprocess.CompletedProcess:
    """Run script after sourcing common.sh, without the per-run variables (SWEEP,
    INPUTS) of the shell that runs the tests, plus env."""
    base = {k: v for k, v in os.environ.items() if k not in {"SWEEP", "INPUTS"}}
    return subprocess.run(
        ["bash", "-c", f'source "{COMMON}"\n{script}'],
        cwd=cwd,
        capture_output=True,
        text=True,
        env={**base, **env},
        check=False,
    )


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"SWEEP": "lr-grid"},
        {"INPUTS": f"other/{RUN_ID}"},
        {"INPUTS": f" other/{RUN_ID}  more_2/{RUN_ID} "},
    ],
)
def test_check_run_names_accepts_good_names(env):
    result = bash("check_run_names e0001-joint_vs-merge", **env)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("name", "env", "message"),
    [
        ("Bad Name", {}, "experiment name:"),
        ("-dash", {}, "experiment name:"),
        ("", {}, "experiment name:"),
        ("test", {"SWEEP": "Bad Sweep"}, "SWEEP:"),
        ("test", {"INPUTS": "not-a-run"}, "INPUTS:"),
        ("test", {"INPUTS": f"exp/{RUN_ID}/extra"}, "INPUTS:"),
        ("test", {"INPUTS": f"Exp/{RUN_ID}"}, "INPUTS:"),
        ("test", {"INPUTS": f"exp/{RUN_ID} exp/20260101-000000"}, "INPUTS:"),
    ],
)
def test_check_run_names_refuses_bad_names(name, env, message):
    result = bash(f'check_run_names "{name}"\necho reached', **env)
    assert result.returncode != 0
    assert "reached" not in result.stdout
    assert message in result.stderr


def test_new_run_id_is_date_time_and_four_hex_digits():
    ids = bash("new_run_id\nnew_run_id").stdout.split()
    assert len(ids) == 2
    for run_id in ids:
        assert re.fullmatch(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{4}", run_id), run_id


def test_capture_provenance_lists_every_untracked_file(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "kept.txt").write_text("one\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "first")
    (repo / "kept.txt").write_text("two\n")
    (repo / "new").mkdir()
    (repo / "new" / "a.txt").write_text("a\n")
    (repo / "new" / "b.txt").write_text("b\n")

    files = f'"{tmp_path}/patch" "{tmp_path}/status"'
    result = bash(f'REPO_ROOT="{repo}"\ncapture_provenance {files}', cwd=repo)

    assert result.returncode == 0, result.stderr
    status = (tmp_path / "status").read_text()
    # --porcelain=v1 -uall: each untracked file on its own line, not only its folder.
    assert status.splitlines() == [" M kept.txt", "?? new/a.txt", "?? new/b.txt"]
    patch = (tmp_path / "patch").read_text()
    for name in ["kept.txt", "new/a.txt", "new/b.txt"]:
        assert f"b/{name}" in patch, name


def test_launch_record_is_the_same_for_both_launchers():
    command = 'launch_record {} "{}" hello 0123abc true python -m tsmerge.hello'
    local = bash(command.format("local", RUN_ID), SWEEP="grid", INPUTS=f"a/{RUN_ID}")
    options = ["PROFILE", "ACCOUNT", "PARTITION", "CONSTRAINT", "NODES", "NTASKS"]
    options += ["GPUS", "CPUS", "TIME", "SIGNAL", "REQUEUE", "EXTRA"]
    # The S_* variables reach run_info.py through the function call, as in submit.sh.
    prefix = " ".join(f"S_{name}=x" for name in options)
    cluster = bash(f"{prefix} {command.format('cluster', RUN_ID)}")
    assert local.returncode == 0, local.stderr
    assert cluster.returncode == 0, cluster.stderr
    local_record, cluster_record = json.loads(local.stdout), json.loads(cluster.stdout)
    assert list(local_record) == list(cluster_record)
    assert local_record["sweep"] == "grid"
    assert local_record["inputs"] == [f"a/{RUN_ID}"]
    assert local_record["git_commit"] == "0123abc"
    assert local_record["git_dirty"] is True
    assert local_record["slurm"] is None
    assert cluster_record["slurm"]["account"] == "x"
    lock = hashlib.sha256((REPO / "uv.lock").read_bytes()).hexdigest()
    uv = subprocess.run(
        ["uv", "--version"], capture_output=True, text=True, check=True
    ).stdout.split()[1]
    for record in (local_record, cluster_record):
        assert record["uv_lock_sha256"] == lock
        assert record["uv_version"] == uv


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("", ""),
        ("hello", "hello"),
        ("hello/", "hello"),
        (f"hello/{RUN_ID}", f"hello/{RUN_ID}"),
        (f"hello/{RUN_ID}//", f"hello/{RUN_ID}"),
    ],
)
def test_pull_target_accepts_an_experiment_or_a_run(target, expected):
    result = bash(f'pull_target "{target}"')
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == expected


@pytest.mark.parametrize(
    "target",
    ["..", "../..", "hello/..", "hello/x", f"hello/{RUN_ID}/code", "/abs", "Hello"],
)
def test_pull_target_refuses_anything_else(target):
    result = bash(f'pull_target "{target}"')
    assert result.returncode != 0
    assert "target:" in result.stderr


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def test_working_tree_patch_has_every_change_and_leaves_the_index_alone(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "kept.txt").write_text("one\n")
    (repo / "staged.txt").write_text("one\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "first")
    (repo / "kept.txt").write_text("two\n")  # edited, not staged
    (repo / "staged.txt").write_text("two\n")
    git(repo, "add", "staged.txt")  # edited and staged
    (repo / "new.txt").write_text("new\n")  # untracked
    (repo / ".gitignore").write_text("ignored.txt\n")
    (repo / "ignored.txt").write_text("secret\n")
    index = repo / ".git" / "index"
    before = hashlib.sha256(index.read_bytes()).hexdigest()

    result = bash(f'REPO_ROOT="{repo}"\nworking_tree_patch', cwd=repo)

    assert result.returncode == 0, result.stderr
    patch = result.stdout
    for name in ["kept.txt", "staged.txt", "new.txt", ".gitignore"]:
        assert f"b/{name}" in patch, name
    assert "b/ignored.txt" not in patch
    assert hashlib.sha256(index.read_bytes()).hexdigest() == before
    assert git(repo, "diff", "--cached", "--name-only").split() == ["staged.txt"]


def test_gpu_constraint_is_the_allowed_list_or_a_subset():
    allowed = bash(f'source "{DEFAULTS}"\ngpu_constraint')
    assert allowed.returncode == 0, allowed.stderr
    assert "gpu_A40_45G" in allowed.stdout.strip().split("|")
    subset = bash(
        f'source "{DEFAULTS}"\nCLUSTER_GPU_SUBSET="gpu_2080_11G gpu_2080Ti_11G" '
        "gpu_constraint"
    )
    assert subset.stdout.strip() == "gpu_2080_11G|gpu_2080Ti_11G"


def test_gpu_constraint_refuses_an_unknown_model():
    result = bash(
        f'source "{DEFAULTS}"\nCLUSTER_GPU_SUBSET="gpu_A40_45G gpu_H100" gpu_constraint'
    )
    assert result.returncode != 0
    assert "gpu_H100" in result.stderr
