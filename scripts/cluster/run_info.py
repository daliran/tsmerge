"""Write a run's run.json: its launch record, then its runtime facts.

usage: python run_info.py init <local|cluster> <command> [args...]   (prints run.json)
       python run_info.py start <run.json>
       python run_info.py end <run.json> <exit code> [timeout|canceled|stopped]

- init: the fields known at launch, the same for both launchers (common.sh's
  launch_record, called by run_local.sh and submit.sh). It reads them from the
  environment: RUN_ID, EXPERIMENT, SWEEP_ID, INPUT_RUNS (space-separated), COMMIT,
  DIRTY (true or false), LOCK_HASH, UV_VERSION, and for a cluster run the Slurm options
  in S_PROFILE, S_ACCOUNT, S_PARTITION, S_CONSTRAINT, S_NODES, S_NTASKS, S_GPUS, S_CPUS,
  S_TIME, S_SIGNAL, S_REQUEUE (true or false), S_EXTRA.
- start, end: called by job.sbatch (and run_local.sh) when the run starts and ends.

init and end need only the standard library, and end runs on older Pythons too (no
`X | Y` at runtime, no datetime.UTC): when the job's environment is missing, job.sbatch
records the end with the system's python3.
"""

from __future__ import annotations

import datetime
import json
import os
import platform
import socket
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path


def now() -> str:
    # timezone.utc, not datetime.UTC (Python 3.11+): see the module docstring.
    utc = datetime.timezone.utc  # noqa: UP017
    return datetime.datetime.now(utc).isoformat(timespec="seconds")


def driver_version() -> str | None:
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    lines = out.split()
    return lines[0] if lines else None


def slurm_options(env: Mapping[str, str]) -> dict:
    """The Slurm options a cluster job actually gets, overrides included (submit.sh)."""
    return {
        "profile": env["S_PROFILE"],
        "account": env["S_ACCOUNT"],
        "partition": env["S_PARTITION"],
        "constraint": env["S_CONSTRAINT"] or None,
        "nodes": env["S_NODES"],
        "ntasks": env["S_NTASKS"],
        "gpus": env["S_GPUS"],
        "cpus_per_task": env["S_CPUS"],
        "time": env["S_TIME"],
        "signal": env["S_SIGNAL"],
        "requeue": env["S_REQUEUE"] == "true",
        "extra_options": env["S_EXTRA"] or None,
    }


def launch_facts(launcher: str, command: list[str], env: Mapping[str, str]) -> dict:
    """The run.json written at launch; "slurm" is null for a local run."""
    return {
        "run_id": env["RUN_ID"],
        "experiment": env["EXPERIMENT"],
        "launcher": launcher,
        "sweep": env["SWEEP_ID"] or None,
        "inputs": env["INPUT_RUNS"].split(),
        "command": command,
        "git_commit": env["COMMIT"],
        "git_dirty": env["DIRTY"] == "true",
        "uv_lock_sha256": env["LOCK_HASH"],
        "uv_version": env["UV_VERSION"],
        "slurm": slurm_options(env) if launcher == "cluster" else None,
        "submitted_at": now(),
        "status": "submitted",
    }


def start_facts() -> dict:
    import torch

    return {
        "status": "running",
        "started_at": now(),
        "host": socket.gethostname(),
        "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
        "gpus": [
            torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())
        ],
        "driver": driver_version(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "torch_cuda": torch.version.cuda,
        "cudnn": torch.backends.cudnn.version(),
        "gpu_capability": [
            ".".join(map(str, torch.cuda.get_device_capability(i)))
            for i in range(torch.cuda.device_count())
        ],
    }


def end_facts(exit_code: int, stop_reason: str | None) -> dict:
    """The end record. stop_reason ("timeout", "canceled", "stopped") comes from
    job.sbatch's signal handler; without it, the exit code decides."""
    status = stop_reason or ("completed" if exit_code == 0 else "failed")
    return {"status": status, "exit_code": exit_code, "ended_at": now()}


def main() -> None:
    phase = sys.argv[1] if len(sys.argv) > 1 else ""
    if phase == "init":
        launcher = sys.argv[2] if len(sys.argv) > 2 else ""
        if launcher not in {"local", "cluster"}:
            sys.exit(f"run_info: unknown launcher {launcher!r}: use local or cluster")
        print(json.dumps(launch_facts(launcher, sys.argv[3:], os.environ), indent=2))
        return
    if phase not in {"start", "end"}:
        sys.exit(f"run_info: unknown phase {phase!r}: use init, start or end")
    path = Path(sys.argv[2])
    info = json.loads(path.read_text())
    if phase == "start":
        info.update(start_facts())
    else:
        stop_reason = sys.argv[4] if len(sys.argv) > 4 else None
        info.update(end_facts(int(sys.argv[3]), stop_reason))
    # Write a temporary file, then rename it over run.json: a rename is atomic, so a job
    # stopped mid-write leaves the old or the new record, never a half-written one.
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(info, indent=2) + "\n")
    os.replace(tmp, path)


if __name__ == "__main__":
    main()
