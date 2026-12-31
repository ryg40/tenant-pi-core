#!/bin/sh
# Every start of an agent by the kit runs through this file: credsync-launch.sh <program> [arguments].
# Only this file decides what a start passes. credsync finds the repository from the current folder, adds the approved
# secrets and writes the line of the start into its record. The program starts also when credsync cannot do that.

case ${2-} in
    --help | -h | --version | -v | --list-models) exec "$@" ;;  # a question to the program, not a start
esac
# A launcher that runs another launcher keeps its PID: one start, one line. An agent that starts another agent does not.
if [ "${TENANT_CREDSYNC_PID-}" = "$$" ]; then
    exec "$@"
fi
export TENANT_CREDSYNC_PID=$$
config=${XDG_CONFIG_HOME:-${HOME-}/.config}

# The way back: "launch": {"credsync_every_start": false} in the machine file of the herdr skill (SPAWN.md, 2a).
if [ ! -f .credsync.json ] && grep -Eq '"credsync_every_start"[[:space:]]*:[[:space:]]*false' \
    "${HERDR_SKILL_RESOURCES:-$config/herdr-skill/resources.json}" 2>/dev/null; then
    exec "$@"
fi

if command -v credsync >/dev/null 2>&1; then
    # `run` replaces this process, so a broken credsync would stop the start. `check` shows first that it works here.
    case $(credsync check 2>/dev/null) in
        '{"state":'*)
            # --keep-ambient keeps the ambient environment; a later release can drop the flag.
            exec credsync run --fallback --keep-ambient -- "$@" ;;
    esac
    printf '%s\n' 'credsync: credsync does not work here; starting unchanged; run credsync check' >&2
elif [ -d "$config/tenant-credsync" ]; then
    # The setup of credsync makes this folder, and it stays when the program goes. Without it, nothing is missing.
    printf '%s\n' 'credsync: credsync is missing; starting unchanged; install credsync' >&2
fi
exec "$@"
