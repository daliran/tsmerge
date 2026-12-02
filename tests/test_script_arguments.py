"""Tests for the argument handling of scripts/render_diagrams.sh and
scripts/render_pages.sh: a wrong argument stops with the usage, before anything runs
(no Docker, no rendering, no files written). Also: render_pages.sh's pinned pillow is
the one uv.lock has."""

import re
import subprocess
import tomllib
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


def test_render_pages_pins_the_pillow_of_uv_lock():
    lock = tomllib.loads((SCRIPTS.parent / "uv.lock").read_text())
    locked = {p["name"]: p["version"] for p in lock["package"]}
    script = (SCRIPTS / "render_pages.sh").read_text()
    pinned = re.search(r"--with pillow==(\S+)", script)
    assert pinned, "render_pages.sh pins pillow"
    assert pinned.group(1) == locked["pillow"]
