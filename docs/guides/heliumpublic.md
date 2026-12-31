# The Helium browser seat

The `heliumpublic` module is one skill and one command for a remote Helium browser, the seat, over SSH with a key only. The command drives `agent-browser` in the seat over the Chrome DevTools Protocol (CDP), copies screenshots back to you and runs prompts with the Pi of the seat.

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- Python 3.11 or later and `ssh`.
- The seat and the SSH key. The kit installs no seat, writes no config file and stores no SSH key.
- Your settings (`host`, `port`, `user`, `keyFile`, `knownHostsFile`, `cdpPort`, `piLauncher`) in `~/.config/heliumpublic/config.json`. `HELIUMPUBLIC_*` variables override them. The file is `$XDG_CONFIG_HOME/heliumpublic/config.json` when that variable is absolute, or `$HELIUMPUBLIC_CONFIG`.

Without the config file and a required variable, the command starts no SSH call, names the missing path on stderr and exits 4. See [the package README](../../packages/heliumpublic/README.md) for the config schema and exit codes.

## Add heliumpublic

Do [add a module](modules.md#add-a-module) with `heliumpublic` in the `--with` list. The installer asks nothing and makes no SSH connection. It adds the package and links `~/.local/bin/heliumpublic` as in [What the installation writes](optional-modules.md#what-the-installation-writes).

## Use heliumpublic

Warning: A screenshot replaces an existing file at the output path.

| Form | What it does |
| --- | --- |
| `heliumpublic [--] <agent-browser arguments>` | Acts on the remote seat, not on this computer: runs `agent-browser --cdp <cdpPort> --idle-timeout 2h <arguments>` in the seat, prints its output and returns its exit code. After 2 h with no command, the session daemon exits; Helium and its tabs stay. |
| `heliumpublic screenshot [options] [selector] [local-path]` | Captures the page and copies the file back. |
| `heliumpublic screen-task "<prompt>"` | Runs `<piLauncher> -p "<prompt>"` in the seat, waits and prints the reply. |

- **The screenshot** goes only to `local-path`, or to a generated name in the current directory when you omit it. The command prints the local path (on stderr with `--json`).
- **One positional argument** is `local-path` only when it contains `/` or ends with `.png`, `.jpg`, `.jpeg` or `.webp`; otherwise it is `selector`.
- **Each form** uses one SSH call with strict host-key checking and shell-quoted remote arguments. See [the forms](../../packages/heliumpublic/README.md#forms) and [the SSH options](../../packages/heliumpublic/README.md#configuration).

## Remove heliumpublic

1. Delete the `packages/heliumpublic` entry from the `packages` list of `<profile>/settings.json`.
2. Only when no other profile uses heliumpublic: delete the link `~/.local/bin/heliumpublic` when `readlink` shows a target in the clone.

Your config file `~/.config/heliumpublic/config.json` stays.
