"""The datasets: where each file comes from, and the check that it is the right one.

usage: python -m tsmerge.datasets [NAME ...]
  Downloads the missing files of the named datasets (all of them by default) into the
  datasets folder (DATA_DIR, or data/), and checks every file against
  tsmerge/datasets.sha256.
"""

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

from tsmerge import run

CHECKSUMS = Path(__file__).with_name("datasets.sha256")

# The Time-Series-Library's copy on Hugging Face, at a fixed revision.
LIBRARY = (
    "https://huggingface.co/datasets/thuml/Time-Series-Library/resolve/"
    "2b66e59ee19dac8f6f19fb5d4997f289fdfea357"
)
# SMD's own repository, at a fixed commit: the library's copy joins the machines.
SMD = (
    "https://raw.githubusercontent.com/NetManAIOps/OmniAnomaly/"
    "7fb0e0acf89ea49908896bcc9f9e80fcfff6baf4/ServerMachineDataset"
)
SMD_MACHINES = ("3-11", "3-4", "1-6", "3-9", "3-1")
# Used only to make two early choices without touching a test file of the experiments
# (docs/research/method/experiments/e0001-references-and-headroom.md).
SMD_CHOICE_MACHINES = ("3-5", "2-9", "3-8", "2-3", "1-1")

FORECASTING = {
    "etth1": "ETT-small/ETTh1.csv",
    "etth2": "ETT-small/ETTh2.csv",
    "weather": "weather/weather.csv",
    "exchange": "exchange_rate/exchange_rate.csv",
    "traffic": "traffic/traffic.csv",
}
ANOMALY = (
    "psm",
    *(f"smd-{machine}" for machine in (*SMD_MACHINES, *SMD_CHOICE_MACHINES)),
    "swat",
)
NAMES = (*FORECASTING, *ANOMALY)


def files(name: str) -> list[str]:
    """The files of a dataset, as paths inside the datasets folder."""
    if name in FORECASTING:
        return [FORECASTING[name]]
    if name == "psm":
        return ["PSM/train.csv", "PSM/test.csv", "PSM/test_label.csv"]
    if name == "swat":
        return ["SWaT/swat_train2.csv", "SWaT/swat2.csv"]
    if name in ANOMALY:
        machine = name.removeprefix("smd-")
        kinds = ("train", "test", "test_label")
        return [f"SMD/{kind}/machine-{machine}.txt" for kind in kinds]
    raise ValueError(f"unknown dataset {name!r}; known: {', '.join(NAMES)}")


def url(file: str) -> str:
    if file.startswith("SMD/"):
        return f"{SMD}/{file.removeprefix('SMD/')}"
    return f"{LIBRARY}/{file}"


# --- Files and checksums ------------------------------------------------------------


def expected_checksums() -> dict[str, str]:
    """File -> SHA-256, from datasets.sha256 (the format of `sha256sum`)."""
    lines = CHECKSUMS.read_text().splitlines()
    return {file: digest for digest, file in (line.split("  ", 1) for line in lines)}


def check(path: Path, file: str) -> str:
    """The checksum of `path`, which must be the one expected for `file`."""
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected_checksums()[file]:
        raise ValueError(f"{path} is not the expected file: its checksum differs")
    return digest


def download(name: str) -> None:
    """Get the missing files of a dataset, and check all of them."""
    for file in files(name):
        path = run.data_dir() / file
        if not path.exists():
            print(f"downloading {file}", file=sys.stderr)
            path.parent.mkdir(parents=True, exist_ok=True)
            # Kept under another name until checked, so a broken download is never read.
            partial = path.with_name(path.name + ".part")
            urllib.request.urlretrieve(url(file), partial)
            check(partial, file)
            partial.rename(path)
        else:
            check(path, file)


def record(name: str) -> dict:
    """What config.json says about a dataset (ED-0009). Checks the files it names."""
    checksums = {file: check(run.data_dir() / file, file) for file in files(name)}
    return {"name": name, "source": url(files(name)[0]), "sha256": checksums}


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("names", nargs="*", metavar="NAME", help=", ".join(NAMES))
    names = parser.parse_args().names or NAMES
    if unknown := set(names) - set(NAMES):
        parser.error(f"unknown datasets: {', '.join(sorted(unknown))}")
    for name in names:
        download(name)
        print(f"{name}: {len(files(name))} file(s) checked")


if __name__ == "__main__":
    main()
