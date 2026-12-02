#!/usr/bin/env bash
# shellcheck disable=SC2317  # the handlers run from `trap`, which shellcheck can't follow
# Run one command as a recorded local run: the same run folder and records as a cluster
# run, in outputs/runs/ (ED-0029).
# usage: scripts/run_local.sh <experiment> <command> [args...]
#   e.g. scripts/run_local.sh hello python -m tsmerge.hello
# Optional, for one run: SWEEP=<id>, INPUTS="<exp>/<run id> ..." (as for submit.sh).
# The command runs from a frozen copy of the code, so you can keep editing while it runs;
# the copy is deleted at the end (commit + provenance/patch.diff rebuild it).
# Ctrl-C (or TERM) stops the run and records it as canceled.
# shellcheck source=cluster/common.sh
source "$(dirname "$0")/cluster/common.sh"

[[ $# -ge 2 ]] || die "usage: $0 <experiment> <command> [args...]"
experiment=$1
shift
check_run_names "$experiment"

# DATA_DIR and RUNS_ROOT: from the environment for one run, else DATA_DIR from .env
# (ED-0020), else the repository's defaults; made absolute, since the command runs from
# the frozen copy. Only DATA_DIR is read from .env: nothing else from it leaks in.
if [[ -z ${DATA_DIR:-} ]]; then
  DATA_DIR=$(env_value DATA_DIR)
fi
DATA_DIR=$(realpath -ms "${DATA_DIR:-$REPO_ROOT/data}")
RUNS_ROOT=$(realpath -ms "${RUNS_ROOT:-$REPO_ROOT/outputs/runs}")
export DATA_DIR RUNS_ROOT
cd "$REPO_ROOT" || exit

commit=$(git rev-parse HEAD 2>/dev/null) || die "the repository has no commit yet"
run_id=$(new_run_id)
run_dir="$RUNS_ROOT/$experiment/$run_id"

# The environment must match uv.lock: fail now rather than run on outdated packages.
uv sync --locked --quiet || die "the environment doesn't match uv.lock (see the error above)"
python="$REPO_ROOT/.venv/bin/python"

# 1. The run folder: `mkdir` without -p for the run itself, so a run never reuses a folder.
mkdir -p "$RUNS_ROOT/$experiment"
mkdir "$run_dir" || die "run folder $run_dir already exists"
# Until run.json is written (step 4 replaces this handler), a failure or Ctrl-C removes
# the half-made folder, as submit.sh does: no folder is left without its record.
trap 'rm -rf "$run_dir"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir "$run_dir/provenance"

# 2. Provenance first, then the frozen code, both from the same working tree (ED-0007).
capture_provenance "$run_dir/provenance/patch.diff" "$run_dir/provenance/git-status.txt" \
  || die "could not record uncommitted changes"
dirty=false
[[ -s $run_dir/provenance/git-status.txt ]] && dirty=true
git ls-files -z --cached --others --exclude-standard \
  | rsync -a --from0 --files-from=- --ignore-missing-args ./ "$run_dir/code/"

echo "run $run_id ($experiment), commit ${commit:0:7} -> ${run_dir#"$REPO_ROOT"/}"
if $dirty; then
  echo "note: uncommitted changes are recorded in provenance/patch.diff"
fi

# 3. run.json: the same launch fields as a cluster run, with no Slurm options (runs.md).
launch_record local "$run_id" "$experiment" "$commit" "$dirty" "$@" >"$run_dir/run.json"

# 4. Run, recording the end whatever happens: an exit handler writes the end record, and
# a signal handler (Ctrl-C, TERM) notes the cancel and stops the command, as job.sbatch
# does on the cluster.
stop_reason=""
child=""
tee_pid=""
finish() {
  local code=$?
  # Wait for tee, so output.log is complete before the run is recorded as ended.
  [[ -z $tee_pid ]] || wait "$tee_pid" 2>/dev/null || true
  "$python" "$REPO_ROOT/scripts/cluster/run_info.py" end "$run_dir/run.json" "$code" \
    ${stop_reason:+"$stop_reason"} || true
  rm -rf "$run_dir/code"
  echo "run $run_id: $(sed -n 's/.*"status": "\(.*\)".*/\1/p' "$run_dir/run.json" | tail -n 1)" \
    "(exit code $code)"
}
on_signal() {
  stop_reason=canceled
  echo "run_local: stopping the command (canceled)" >&2
  if [[ -n $child ]]; then
    kill -TERM "$child" 2>/dev/null || true
    wait "$child" 2>/dev/null || true
  fi
  exit "$1"
}
trap finish EXIT
trap 'on_signal 130' INT  # the conventional exit codes of a process stopped by INT, TERM
trap 'on_signal 143' TERM

export RUN_DIR=$run_dir
export PYTHONUNBUFFERED=1
export VIRTUAL_ENV="$REPO_ROOT/.venv"
export PATH="$VIRTUAL_ENV/bin:$PATH"
"$python" scripts/cluster/run_info.py start "$run_dir/run.json"

cd "$run_dir/code"
# The command runs in the background while this script waits for it: a waiting script
# reacts to a signal at once, which a script running a command in the foreground can't.
# Its output goes to the terminal and output.log through tee; `tee -i` ignores Ctrl-C, so
# the log keeps everything up to the end.
exec {log_fd}> >(tee -i "$run_dir/output.log")
tee_pid=$!
# (Explicit `<&0`: a background command would otherwise read from /dev/null.)
"$@" <&0 >&"$log_fd" 2>&1 &
child=$!
exec {log_fd}>&-
set +e
wait "$child"
code=$?
set -e
exit "$code"
