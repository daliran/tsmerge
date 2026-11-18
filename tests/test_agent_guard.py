"""Tests for the agent guard hook (.claude/hooks/agent_guard.py).

The hook is run as a subprocess, exactly as Claude Code runs it: hook input as JSON on
stdin, exit code 2 to block, 0 to allow.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
GUARD = REPO / ".claude" / "hooks" / "agent_guard.py"
REVIEWER = "expert-reviewer"


LOG = Path(tempfile.gettempdir()) / "agent-guard-test.log"


def run_guard(event: dict | str) -> int:
    payload = event if isinstance(event, str) else json.dumps(event)
    result = subprocess.run(
        [sys.executable, str(GUARD)],
        input=payload,
        capture_output=True,
        text=True,
        check=False,
        env={
            "CLAUDE_PROJECT_DIR": str(REPO),
            "PATH": "",
            "AGENT_GUARD_LOG": str(LOG),
        },
    )
    return result.returncode


def bash(command: str, agent: str | None = REVIEWER) -> dict:
    event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(REPO)}
    if agent:
        event["agent_type"] = agent
    return event


def write(path: str, agent: str | None = REVIEWER) -> dict:
    event = {"tool_name": "Write", "tool_input": {"file_path": path}, "cwd": str(REPO)}
    if agent:
        event["agent_type"] = agent
    return event


@pytest.mark.parametrize(
    "command",
    [
        "ssh ailb squeue",
        "rsync -az a/ ailb:b/",
        "scp ailb:x .",
        "squeue -u me",
        "sbatch job.sbatch",
        "scripts/cluster/submit.sh hello python x.py",
        "cd scripts && cluster/submit.sh hello x",
        "bash scripts/cluster/pull.sh hello",
        "./scripts/start-session.sh",
        "FOO=1 scripts/cluster/status.sh",
        "echo ok; ssh ailb hostname",
        "echo $(ssh ailb hostname)",
        "timeout 10 ssh ailb true",
        "scripts/cluster/logs.sh 123",
        "scripts/run_local.sh hello python -m tsmerge.hello",
        "scripts/render_diagrams.sh --all",
    ],
)
def test_blocks_cluster_commands_for_reviewers(command):
    assert run_guard(bash(command)) == 2


@pytest.mark.parametrize(
    "command",
    [
        "grep -c ssh docs/engineering/cluster.md",
        "cat scripts/cluster/submit.sh",
        "shellcheck -x scripts/cluster/submit.sh scripts/cluster/pull.sh",
        "bash -n scripts/cluster/job.sbatch",
        "scripts/check.sh",
        "uv run --frozen ruff check .",
        "git log --oneline -5 -- scripts/cluster/",
    ],
)
def test_allows_reading_and_checking(command):
    assert run_guard(bash(command)) == 0


def test_ignores_other_agents():
    assert run_guard(bash("ssh ailb hostname", agent=None)) == 0
    assert run_guard(bash("ssh ailb hostname", agent="general-purpose")) == 0


def test_aggregator_is_guarded_too():
    assert run_guard(bash("ssh ailb hostname", agent="expert-review-aggregator")) == 2


def test_writes_only_under_the_review_folder():
    assert run_guard(write(str(REPO / "outputs/expert-reviews/x/roles/a.md"))) == 0
    assert run_guard(write(str(REPO / "scripts/check.sh"))) == 2
    assert run_guard(write("/tmp/elsewhere.md")) == 2


FIXER = "expert-review-fixer"


@pytest.mark.parametrize(
    "path",
    [
        "docs/research/knowledge/glossary.md",
        "docs/engineering/questions/EQ-0015-new.md",
        "README.md",
        "tsmerge/hello.py",
        "outputs/expert-reviews/x/changes.md",
    ],
)
def test_fixer_writes_inside_the_repository(path):
    assert run_guard(write(str(REPO / path), agent=FIXER)) == 0


@pytest.mark.parametrize(
    "path",
    [
        "CLAUDE.md",
        "CLAUDE.local.md",
        "docs/engineering/decisions/ED-0011-expert-review-guard.md",
        "docs/research/decisions/RD-0001-literature.md",
        ".env",
        "uv.lock",
        ".git/config",
        "outputs/runs/x/run.json",
    ],
)
def test_fixer_never_writes_protected_files(path):
    assert run_guard(write(str(REPO / path), agent=FIXER)) == 2


def test_fixer_stays_in_the_repository_and_off_the_cluster():
    assert run_guard(write("/tmp/elsewhere.md", agent=FIXER)) == 2
    assert run_guard(bash("ssh ailb hostname", agent=FIXER)) == 2
    assert run_guard(bash("scripts/render_diagrams.sh --all", agent=FIXER)) == 2


def test_fixer_may_edit_the_decisions_index():
    path = REPO / "docs/engineering/decisions/README.md"
    assert run_guard(write(str(path), agent=FIXER)) == 0


CONSOLIDATOR = "docs-consolidator"
CHECKER = "docs-consolidate-checker"


@pytest.mark.parametrize(
    "path",
    [
        "docs/research/knowledge/glossary.md",
        "docs/engineering/decisions/ED-0011-expert-review-guard.md",
        "README.md",
        "scripts/README.md",
        "CONTRIBUTING.md",
        "outputs/docs-consolidations/2026-11-18/plan.md",
    ],
)
def test_consolidator_writes_the_docs(path):
    assert run_guard(write(str(REPO / path), agent=CONSOLIDATOR)) == 0


@pytest.mark.parametrize(
    "path",
    [
        "CLAUDE.md",
        "CLAUDE.local.md",
        "tsmerge/hello.py",
        "scripts/check.sh",
        ".claude/skills/expert-review/SKILL.md",
        "outputs/expert-reviews/x/report.md",
        ".env",
    ],
)
def test_consolidator_never_writes_code_or_instructions(path):
    assert run_guard(write(str(REPO / path), agent=CONSOLIDATOR)) == 2


def test_consolidate_checker_writes_only_its_run_folder():
    folder = REPO / "outputs/docs-consolidations/x/check.md"
    assert run_guard(write(str(folder), agent=CHECKER)) == 0
    assert run_guard(write(str(REPO / "docs/README.md"), agent=CHECKER)) == 2
    assert run_guard(bash("ssh ailb hostname", agent=CHECKER)) == 2


def test_fails_closed_on_unreadable_input():
    assert run_guard("not json") == 2


def test_logs_every_checked_call():
    LOG.unlink(missing_ok=True)
    run_guard(bash("grep -c ssh docs/engineering/cluster.md"))
    run_guard(bash("ssh ailb hostname"))
    run_guard(bash("ssh ailb hostname", agent=None))  # not a review agent: not logged
    lines = LOG.read_text().splitlines()
    assert len(lines) == 2
    assert "\tallowed\t" in lines[0] and "\tblocked\t" in lines[1]
