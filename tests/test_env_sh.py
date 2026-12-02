"""Tests for scripts/env.sh's env_value: one value from .env, read without changing the
caller's shell (start-session.sh runs it in your interactive shell). Each test uses a
copy of env.sh beside its own .env, so the repository's .env is never read."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ENV_SH = Path(__file__).resolve().parents[1] / "scripts" / "env.sh"

DOTENV = """\
# a comment
SSH_KEYS="id_a_github id_b_cluster"
CLUSTER_HOST=ailb
CLUSTER_WORK_DIR='/work/<project account>/tsmerge'
export DATA_DIR=/data/sets
EMPTY=
"""


def env_sh(tmp_path: Path, dotenv: str | None = DOTENV) -> Path:
    (tmp_path / "scripts").mkdir()
    script = tmp_path / "scripts" / "env.sh"
    shutil.copy(ENV_SH, script)
    if dotenv is not None:
        (tmp_path / ".env").write_text(dotenv)
    return script


def bash(script: Path, commands: str) -> subprocess.CompletedProcess:
    """Run commands after sourcing the copy of env.sh, without the .env variables."""
    names = {"SSH_KEYS", "CLUSTER_HOST", "CLUSTER_WORK_DIR", "DATA_DIR", "NOT_IN_ENV"}
    env = {k: v for k, v in os.environ.items() if k not in names}
    return subprocess.run(
        ["bash", "-c", f'source "{script}"\n{commands}'],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("SSH_KEYS", "id_a_github id_b_cluster"),
        ("CLUSTER_HOST", "ailb"),
        ("CLUSTER_WORK_DIR", "/work/<project account>/tsmerge"),
        ("DATA_DIR", "/data/sets"),
        ("EMPTY", ""),
        ("NOT_IN_ENV", ""),
    ],
)
def test_env_value_reads_one_value(tmp_path, name, value):
    result = bash(env_sh(tmp_path), f'printf "[%s]" "$(env_value {name})"')
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"[{value}]"


def test_without_env_file_the_value_is_empty(tmp_path):
    result = bash(env_sh(tmp_path, dotenv=None), 'printf "[%s]" "$(env_value X)"')
    assert result.returncode == 0, result.stderr
    assert result.stdout == "[]"


def test_a_value_in_the_caller_is_not_taken_for_the_env_value(tmp_path):
    commands = 'NOT_IN_ENV=mine\nprintf "[%s]" "$(env_value NOT_IN_ENV)"'
    result = bash(env_sh(tmp_path), commands)
    assert result.stdout == "[]"


def test_the_callers_shell_is_left_as_it_was(tmp_path):
    # Options, variables and the shell itself: the interactive shell start-session.sh
    # runs in keeps going, with nothing from .env in it.
    commands = (
        'before="$-"\n'
        "env_value CLUSTER_HOST >/dev/null\n"
        "env_value NOT_IN_ENV >/dev/null\n"
        '[[ "$-" == "$before" ]] && echo "options kept"\n'
        'echo "host=[${CLUSTER_HOST-}] data=[${DATA_DIR-}]"\n'
        'echo "still running"\n'
    )
    result = bash(env_sh(tmp_path, DOTENV + "set -eu\n"), commands)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "options kept",
        "host=[] data=[]",
        "still running",
    ]


def test_a_broken_env_file_is_an_error(tmp_path):
    script = env_sh(tmp_path, "CLUSTER_HOST=ailb\nfalse\n")
    result = bash(script, "env_value CLUSTER_HOST")
    assert result.returncode != 0
