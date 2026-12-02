"""Tests for the argument handling of scripts/render_diagrams.sh and
scripts/render_pages.sh: a wrong argument stops with the usage, before anything runs
(no Docker, no rendering, no files written)."""

import subprocess
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(SCRIPTS / script), *args], capture_output=True, text=True, check=False
    )


@pytest.mark.parametrize(
    "args", [["--chek"], ["changed"], ["--all", "--check"], ["-h"]]
)
def test_render_diagrams_refuses_unknown_arguments(args):
    result = run("render_diagrams.sh", *args)
    assert result.returncode == 2
    assert "usage:" in result.stderr


@pytest.mark.parametrize("args", [["--scale"], ["--scale", "big", "key"], []])
def test_render_pages_refuses_missing_or_bad_arguments(args):
    result = run("render_pages.sh", *args)
    assert result.returncode == 1
    assert "usage:" in result.stderr or "--scale takes a number" in result.stderr
