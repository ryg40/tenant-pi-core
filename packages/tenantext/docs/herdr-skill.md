# The herdr skill

With the skill `herdr`, an agent controls [Herdr](https://herdr.dev), the terminal multiplexer for coding agents. It uses an agent pane that exists, or starts a new agent from four inputs: harness, role, model and thinking level. [Herdr and the question tool](../../../docs/herdr-setup.md) says what you need first.

You ask the agent in plain words, for example "start a reviewer". A kit profile has the skill and [its commands](../../../docs/herdr-setup.md#the-commands-of-the-herdr-skill) after the install.

## Scripts

The scripts are in `skills/herdr/scripts/` and need only Python 3.

| Function | Script | What it does |
| --- | --- | --- |
| Prepare | `init.py` | Prints who you are. On the first use in a workspace, your tab becomes the `coordinator` tab at position 1. In the Herdr app, the start of a session in the first tab does this by itself |
| Find | `panes.py` | One compact table of the panes in a workspace |
| Use a pane that exists | `ask.py` | Sends one prompt, waits until the agent settles, prints the full reply from the transcript |
| Read | `last-reply.py` | The last complete reply of an agent, not cut by the terminal size |
| Start a new agent | `spawn.py` | Inputs: `--harness`, `--role`, `--model`, `--thinking` |
| Close | `close.py` | Closes subagent panes that the skill started. Refuses all others |
| Move | `move.py` | Moves a session from a Herdr 1 pane into a herdr-core terminal. Without `--go` it only prints the plan |
| Look up | `resources.py` | The catalog of tools and skills with the location that is present on the machine |

`spawn.py --harness` takes `pi`.

In Pi, the tools `herdr_spawn` and `herdr_watch_start` of [herdr-watch](herdr-watch.md) replace the blocking `ask.py`. They return at once and deliver the reply later, so the session stays free.

## Roles

| Role | Focus | Usual file access | Session |
| --- | --- | --- | --- |
| `coordinator` | Plans, delegates, checks results | write | primary |
| `researcher` | Context gatherer, the web first | read | subagent |
| `scout` | Context gatherer, local files and repositories first | read | subagent |
| `worker` | One bounded change, verified | write | subagent |
| `reviewer` | Review of a plan, a diff or code | read | subagent |

- A role is an order of preference with fallbacks, not a set of limits. Each role prompt starts with "The task has priority".
- `spawn.py` removes no tool without `--strict`, except the desktop tools for the read roles and the tools of `SPAWN.md`, "Smaller session starts".
- Each role has its own tab with the role word as its label. The `coordinator` tab is tab 1. A handoff starts the next coordinator below the active coordinator pane.
- An agent name is `<project>-<role>-<n>`, for example `tenantext-scout-2`, and the pane label starts with it. See [`LAYOUT.md`](../skills/herdr/LAYOUT.md).

[`herdr-role-set`](role-set.md) starts the agents of a role set: one harness, model and thinking level for each role of a Herdr space.

## Settings

The skill ships no model choice. These files are optional, and an example of each is in `skills/herdr/`. `XDG_CONFIG_HOME` replaces `~/.config` when it is set.

| File in `~/.config/herdr-skill/` | What it holds |
| --- | --- |
| `models.json` | A default model for each role and harness. A model that you name skips the file, except for the level of a table name without a level. A level that you name wins |
| `model-table.json` | Short names such as `opus5.6xhigh` for a harness, an account and a model ID. An exact model ID is never looked up. See "Model table" in [`SPAWN.md`](../skills/herdr/SPAWN.md#model-table) |
| `resources.json` | Adds or replaces entries of the tool catalog `skills/herdr/resources.json` for this machine, for example a search MCP server or a desktop browser skill. The example is `resources.local.example.json` |
| `place.json` | The machines for `herdr-place` |
| `model-place.json` | The file with sizes and the open systems for `model-place` |

- Without a model from these, `spawn.py` starts no Pi pane (exit 2).
- Each entry of the catalog has an ordered list of locations. The start uses the first one that is present, and leaves out an entry that is absent.

## Helpers for more than one machine

- **`herdr-place`** proposes a machine for a new Herdr space from the free memory, the free disk and the clones of your machines. It changes nothing. With the key `open_until`, it proposes a machine only until that time, and with `null` not at all. A machine without the key is always open. `herdr-place --help` gives the rule and each key.
- **`model-place <model>`** shows on which system a model runs or has room now. The answer is about size only, not whether the model is installed there or how fast it is. The helper reads one file that a collector writes, and asks no system. `model-place --help` gives the rule and each key.
- **`session_usage.py`** writes a JSON file with the agent sessions of a Linux machine, their memory and the number of worktrees. The kit does not install its timer. See [`SESSION-USAGE.md`](../skills/herdr/SESSION-USAGE.md).

## Install the skill for your user

A kit profile needs no extra step. This step is for Pi sessions outside a kit profile.

Warning: the script can replace another link `herdr` in a `skills` folder without a backup.

Run it in `packages/tenantext`:

```bash
skills/herdr/install.sh
```

- It makes `~/.agents/skills/herdr` a link to `skills/herdr` of the clone and links it into `~/.pi/agent/skills/`. It links `/spawn_agent`, `/handoff_coordinator` and `/free-review` into `~/.pi/agent/prompts/`. A pull of the clone updates the skill at once.
- A real folder at `~/.agents/skills/herdr`, or a real file at the path of a command link, first moves to a backup name beside it. Another link at the path of a command stays, with one `skipped:` line.
- The core edition replaces a link to the same file of another copy of the kit, also the links `herdr-role-set`, `herdr-place` and `model-place`, because that copy can start other harnesses.
- Pi can find the skill in more than one place. Its user directory has priority, so Pi loads the linked folder.
