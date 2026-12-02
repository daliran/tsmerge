# shellcheck shell=bash
# Shared helpers for the cluster scripts and run_local.sh. Sourced, never run directly.
set -euo pipefail

REPO_ROOT=$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)

# env_value NAME: one value from .env.
# shellcheck source=../env.sh
source "$REPO_ROOT/scripts/env.sh"

# Every ssh and rsync call fails instead of prompting: the shared connection
# must already be open (scripts/start-session.sh).
export RSYNC_RSH="ssh -o BatchMode=yes"

die() {
  echo "error: $*" >&2
  exit 1
}

# Load .env (personal values) and defaults.sh (project settings), and check .env is filled in.
load_env() {
  [[ -f "$REPO_ROOT/.env" ]] || die "missing .env: copy .env.example to .env and fill it in"
  set -a
  # shellcheck source=/dev/null
  source "$REPO_ROOT/.env"
  set +a
  # shellcheck source=defaults.sh
  source "$REPO_ROOT/scripts/cluster/defaults.sh"
  local name
  for name in CLUSTER_HOST CLUSTER_ACCOUNT CLUSTER_HOME_DIR CLUSTER_WORK_DIR; do
    [[ -n "${!name:-}" && "${!name}" != *"<"* ]] || die "$name is not set in .env"
  done
}

require_connection() {
  ssh -O check "$CLUSTER_HOST" 2>/dev/null \
    || die "no open connection to $CLUSTER_HOST: run scripts/start-session.sh first"
}

# Run a command on the cluster's login node. Only light commands belong there.
remote() {
  ssh -o BatchMode=yes "$CLUSTER_HOST" "$@"
}

# Quote arguments so the remote shell receives them unchanged.
q() {
  printf '%q ' "$@"
}

# Copy the working tree to a folder on the cluster: tracked and untracked files,
# without what .gitignore excludes (.env, outputs/, .venv/, ...).
send_code() {
  local dest=$1
  git -C "$REPO_ROOT" ls-files -z --cached --others --exclude-standard \
    | rsync -az --from0 --files-from=- --ignore-missing-args "$REPO_ROOT/" "$CLUSTER_HOST:$dest/"
}

# Every difference between the working tree and HEAD, as one binary-safe patch: edits,
# deletions and new (untracked, not ignored) files. It uses a temporary copy of the index,
# so the real staging area is never touched.
working_tree_patch() {
  local index status=0
  index=$(mktemp)
  cp "$(git -C "$REPO_ROOT" rev-parse --git-path index)" "$index" 2>/dev/null || true
  GIT_INDEX_FILE=$index git -C "$REPO_ROOT" add -A || status=$?
  [[ $status -ne 0 ]] || GIT_INDEX_FILE=$index git -C "$REPO_ROOT" diff --cached --binary HEAD || status=$?
  rm -f "$index"
  return "$status"
}

# Experiment and sweep names, and the run ids submit.sh and run_local.sh create:
# <date>-<time>-<4 hex digits>.
EXPERIMENT_RE='^[a-z0-9][a-z0-9_-]*$'
RUN_ID_RE='^[0-9]{8}-[0-9]{6}-[0-9a-f]{4}$'

# --- What both launchers (run_local.sh, submit.sh) share ----------------------------------

# Check the names a launch is given: the experiment, and SWEEP and INPUTS from the
# environment. Any bad name stops the launch before anything is created.
check_run_names() {
  local input inputs
  [[ $1 =~ $EXPERIMENT_RE ]] \
    || die "experiment name: lowercase letters, digits, '-' and '_' only"
  [[ -z ${SWEEP:-} || $SWEEP =~ $EXPERIMENT_RE ]] \
    || die "SWEEP: lowercase letters, digits, '-' and '_' only"
  read -r -a inputs <<<"${INPUTS:-}"
  for input in "${inputs[@]}"; do
    [[ $input == */* && ${input%%/*} =~ $EXPERIMENT_RE && ${input#*/} =~ $RUN_ID_RE ]] \
      || die "INPUTS: each entry is <experiment>/<run id>, got '$input'"
  done
}

# A new run id, made on your machine: <date>-<time>-<4 random hex digits>.
new_run_id() {
  echo "$(date +%Y%m%d-%H%M%S)-$(od -An -N2 -tx1 /dev/urandom | tr -d ' \n')"
}

# The uncommitted changes at launch, both from the same working tree (ED-0007): the
# patch (working_tree_patch) and git's status, every untracked file listed on its own.
# usage: capture_provenance <patch file> <status file>
capture_provenance() {
  working_tree_patch >"$1" || return
  git -C "$REPO_ROOT" status --porcelain=v1 -uall >"$2"
}

# Print a new run's run.json as both launchers write it at launch (run_info.py init):
# identity, code and environment, status "submitted". submit.sh passes the Slurm options
# in S_* variables. Always uv's Python without the project's environment: init needs only
# the standard library, and submit.sh doesn't need a local .venv.
# usage: launch_record <launcher> <run id> <experiment> <commit> <dirty> <command> [args...]
launch_record() {
  local launcher=$1 run_id=$2 experiment=$3 commit=$4 dirty=$5
  shift 5
  RUN_ID=$run_id EXPERIMENT=$experiment SWEEP_ID=${SWEEP:-} INPUT_RUNS=${INPUTS:-} \
    COMMIT=$commit DIRTY=$dirty \
    LOCK_HASH=$(sha256sum "$REPO_ROOT/uv.lock" | cut -d' ' -f1) \
    UV_VERSION=$(uv --version | cut -d' ' -f2) \
    uv run --no-project python "$REPO_ROOT/scripts/cluster/run_info.py" init "$launcher" "$@"
}

# What pull.sh copies: empty (every run), <experiment>, or <experiment>/<run id>.
# Trailing slashes are dropped; anything else (e.g. `..`) is refused.
pull_target() {
  local target=$1
  while [[ $target == */ ]]; do target=${target%/}; done
  if [[ -n $target && ! $target =~ $EXPERIMENT_RE ]]; then
    local experiment=${target%%/*} run_id=${target#*/}
    [[ $target == */* && $experiment =~ $EXPERIMENT_RE && $run_id =~ $RUN_ID_RE ]] \
      || die "target: <experiment> or <experiment>/<run id>, got '$1'"
  fi
  echo "$target"
}

# The GPU features for --constraint: the allowed list, or the subset of it given in
# CLUSTER_GPU_SUBSET for one submission (e.g. one GPU family for a comparable sweep, ED-0027).
gpu_constraint() {
  local features=("${CLUSTER_GPU_FEATURES[@]}") feature
  if [[ -n ${CLUSTER_GPU_SUBSET:-} ]]; then
    read -r -a features <<<"$CLUSTER_GPU_SUBSET"
    for feature in "${features[@]}"; do
      [[ " ${CLUSTER_GPU_FEATURES[*]} " == *" $feature "* ]] \
        || die "CLUSTER_GPU_SUBSET: $feature is not an allowed GPU model (defaults.sh)"
    done
  fi
  local IFS='|'
  echo "${features[*]}"
}

# Compare the two lists in defaults.sh with the partition's actual GPU models.
# An allowed model that is gone is an error. A model in neither list is new: it is
# reported, so the lists (and ED-0001, ED-0027) get reviewed.
check_gpu_features() {
  local available feature missing=() new=()
  local known=" ${CLUSTER_GPU_FEATURES[*]} ${CLUSTER_GPU_EXCLUDED[*]} "
  local listing
  listing=$(remote "sinfo -p $(q "$CLUSTER_PARTITION") -h -o %f") \
    || die "could not read the GPU models of $CLUSTER_PARTITION from the cluster (sinfo failed)"
  available=$(tr ',' '\n' <<<"$listing" | grep '^gpu_' | sort -u || true)
  [[ -n $available ]] \
    || die "no GPU models found in partition $CLUSTER_PARTITION: check its name in defaults.sh"
  for feature in "${CLUSTER_GPU_FEATURES[@]}"; do
    grep -qx "$feature" <<<"$available" || missing+=("$feature")
  done
  while read -r feature; do
    [[ $known == *" $feature "* ]] || new+=("$feature")
  done <<<"$available"
  if [[ ${#new[@]} -gt 0 ]]; then
    echo "warning: new GPU models in $CLUSTER_PARTITION, neither allowed nor excluded: ${new[*]}" >&2
    echo "         not used until added to scripts/cluster/defaults.sh (review ED-0001 and ED-0027)" >&2
  fi
  [[ ${#missing[@]} -eq 0 ]] \
    || die "allowed GPU models no longer in $CLUSTER_PARTITION: ${missing[*]}: update scripts/cluster/defaults.sh"
}
