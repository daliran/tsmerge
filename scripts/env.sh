# shellcheck shell=bash
# env_value NAME: print one value from the repository's .env (personal values, ED-0014),
# or nothing when .env doesn't set it or doesn't exist.
#
# The one way the scripts read single values from .env: start-session.sh (sourced into
# your interactive shell) and run_local.sh. It sets no shell options and never exits, so
# it is safe in your own shell: .env is read in a subshell, without -e and -u, and
# nothing else from it leaks out. A variable already set in the caller is not taken for
# the .env value. (The cluster scripts load every value at once: load_env in common.sh.)
#
# Source this file by its absolute path: env_value finds .env from where the file is.

env_value() {
  local file="${BASH_SOURCE[0]%/*}/../.env"
  [[ -f $file ]] || return 0
  (
    set +eu
    unset "$1"
    # shellcheck source=/dev/null
    source "$file" >/dev/null || exit
    printf '%s\n' "${!1-}"
  )
}
