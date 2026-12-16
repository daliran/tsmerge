"""Tests for tsmerge/datasets.py: the files and their checksums, without internet."""

import hashlib

import pytest

from tsmerge import datasets


@pytest.fixture
def folder(tmp_path, monkeypatch):
    """An empty datasets folder, and a checksum file that can be rewritten."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(datasets, "CHECKSUMS", tmp_path / "datasets.sha256")
    return tmp_path / "data"


def put(folder, file: str, text: str) -> None:
    path = folder / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    with datasets.CHECKSUMS.open("a") as stream:
        stream.write(f"{hashlib.sha256(text.encode()).hexdigest()}  {file}\n")


def test_every_file_has_a_checksum():
    needed = {file for name in datasets.NAMES for file in datasets.files(name)}
    assert needed == set(datasets.expected_checksums())


def test_a_changed_file_is_refused(folder):
    file = datasets.files("etth1")[0]
    put(folder, file, "date,a\n2020,1\n")
    assert datasets.record("etth1")["sha256"].keys() == {file}
    (folder / file).write_text("date,a\n2020,2\n")
    with pytest.raises(ValueError, match="checksum"):
        datasets.record("etth1")


def test_a_broken_download_is_never_kept(folder, monkeypatch):
    file = datasets.files("etth1")[0]
    put(folder, file, "the right content")
    (folder / file).unlink()

    def broken(_url, path):
        path.write_text("half a fi")

    monkeypatch.setattr(datasets.urllib.request, "urlretrieve", broken)
    with pytest.raises(ValueError, match="checksum"):
        datasets.download("etth1")
    assert not (folder / file).exists()
