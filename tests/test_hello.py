"""Tests for tsmerge/hello.py, the template experiment: its options and a smoke run."""

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

from tsmerge import hello

REPO = Path(__file__).resolve().parents[1]


@dataclass
class WithFlag:
    steps: int = 200
    verbose: bool = False


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        ([], False),
        (["--verbose"], True),
        (["--no-verbose"], False),
    ],
)
def test_bool_settings_are_flags(monkeypatch, argv, expected):
    monkeypatch.setattr(hello, "Config", WithFlag)
    monkeypatch.setattr(sys, "argv", ["hello", *argv])
    # parse() is typed as returning Config; here it builds the stand-in WithFlag.
    assert vars(hello.parse())["verbose"] is expected


def test_zero_steps_is_refused(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["hello", "--steps", "0"])
    with pytest.raises(SystemExit):
        hello.parse()


def test_bool_settings_take_no_value(monkeypatch):
    # With type=bool, "--verbose False" would have been True.
    monkeypatch.setattr(hello, "Config", WithFlag)
    monkeypatch.setattr(sys, "argv", ["hello", "--verbose", "False"])
    with pytest.raises(SystemExit):
        hello.parse()


def test_one_step_on_the_cpu_writes_every_record(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "tsmerge.hello", "--steps", "1", "--device", "cpu"],
        cwd=REPO,
        env={**os.environ, "RUN_DIR": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads((tmp_path / "config.json").read_text())["config"]["steps"] == 1
    metrics = json.loads((tmp_path / "results" / "metrics.json").read_text())
    assert {m["split"] for m in metrics} == {"train", "val"}
    assert (tmp_path / "results" / "history.jsonl").read_text().count("\n") == 1
