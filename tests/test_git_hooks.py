"""Tests for the commit-msg hook (.githooks/commit-msg), run as git runs it: with the
path of a file holding the message."""

import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".githooks" / "commit-msg"


def check(tmp_path: Path, message: str) -> int:
    path = tmp_path / "COMMIT_EDITMSG"
    path.write_text(message)
    return subprocess.run(
        [str(HOOK), str(path)], capture_output=True, check=False
    ).returncode


@pytest.mark.parametrize(
    "message",
    [
        "feat(merging): add TIES merge\n",
        "fix: stop val windows overlapping test\n\nWhy, in the body.\n",
        "docs(decisions): add cluster partition decision (ED-0002)\n",
        "refactor!: drop the old runner\n",
        "# a comment git adds\n\nchore: update gitignore\n",
        "test: " + "a" * 66 + "\n",  # 72 characters
        # Messages git writes itself.
        "Merge branch 'main' into topic\n",
        'Revert "feat: add x"\n',
        "fixup! feat: add x\n",
        "squash! feat: add x\n",
        "amend! feat: add x\n",
    ],
)
def test_accepts(tmp_path, message):
    assert check(tmp_path, message) == 0


@pytest.mark.parametrize(
    "message",
    [
        "Added a feature\n",
        "feat: Add x\n",  # capitalized
        "feat: add x.\n",  # trailing period
        "feature: add x\n",  # unknown type
        "test: " + "a" * 67 + "\n",  # 73 characters
        # Look like git's own messages, but aren't.
        "Mergeable changes\n",
        "Reverting things\n",
        "fixup!feat: add x\n",
    ],
)
def test_rejects(tmp_path, message):
    assert check(tmp_path, message) == 1
