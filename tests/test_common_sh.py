"""Tests for the helpers in scripts/cluster/common.sh that need no cluster: the target
pull.sh accepts, the patch of uncommitted changes (ED-0007), and the GPU constraint
(ED-0027). Each helper runs in bash, after sourcing common.sh as the scripts do."""

import hashlib
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
COMMON = REPO / "scripts" / "cluster" / "common.sh"
DEFAULTS = REPO / "scripts" / "cluster" / "defaults.sh"
RUN_ID = "20260101-000000-abcd"


def bash(script: str, cwd: Path = REPO) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", "-c", f'source "{COMMON}"\n{script}'],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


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
