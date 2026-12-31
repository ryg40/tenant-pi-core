# Commands and skills

Look up the commands of Walkr, its skills, and what `walkr setup` writes. Walkr has two modes: [Compare](compare.md) and [Feedback](feedback.md). To install it, read [the install guide](../INSTALL.md).

## Commands

- `walkr-compare` runs the Compare commands. `walkr compare ...` is the same.
- `walkr-feedback` runs the Feedback commands. `walkr feedback ...` is the same.
- `walkr setup` installs [the skills](#skills). It starts no server.

Each command shows help with no arguments and with `--help`, `-h` or `help`, and accepts `--version`.
Each `walkr-compare` and `walkr-feedback` command except help and `close` starts the Walkr server in the background when no compatible server runs.
No command opens a chat, loads a Pi extension or requests a model.

### Retired command names

Core, Double, Coinflip, Trainer and the shared GUI are retired since 2026-11-23. The release tag `portable/20261122-548259a` is the last release with their code and their guides.

An older install has links for `walkr-core`, `walkr-double`, `walkr-coinflip` and `walkr-trainer`. Each of them, `walkr <file>` and the other Core commands of `walkr` now print one line that names `walkr-compare` and the tag, and exit with code 2. The installer of the package and `install.sh --upgrade` of the kit remove these links when they point to this clone.

### Retired routes and records

The server has the Compare and Feedback routes, `/theme.css`, `/theme.js` and `/health`. Each other path answers 404 and writes nothing.
The records of a retired mode stay on disk, and no Walkr code reads them: the Core state file `~/.human-review/state.json`, the Double archive `~/.local/.walkr/double` and the Trainer datasets `~/.local/.walkr/trainer`. Remove them by hand when you do not need them.

## Skills

| Skill | Use |
| --- | --- |
| `walkr` | Leads a request that names Walkr to Compare or Feedback |
| `walkr-compare` | Compare. `/walkr compare cfn options` and `/walkr simplify ticket` start its [two workflows](compare.md#two-workflows) |
| `walkr-feedback` | [Feedback](feedback.md) on a component preview, a decision tree or a grill-me walkthrough |
| `walkr-wayfinder` | Charts maps and tickets for deliverables, with a Herdr worker |
| `walkr-grill-me` | Settles one ticket in Feedback, with a Herdr worker |

Writes to a tracker follow the tracker rules of the project.

- **Pi**: type `/walkr` or the name of another skill. These are prompt aliases from a project setup or [a setup for the profile](pi-profile.md). An alias tells the agent to read one skill file, and passes your text as data that gives no rights to tools, chats or extensions. `/skill:walkr` is the skill command of Pi itself.
- **Other agents** read the installed skills by name.

### What setup writes

The [install guide](../INSTALL.md) runs setup for you. To run it alone:

```sh
walkr setup            # this project
walkr setup --global   # your user
```

| Scope | Skills | Pi prompt aliases | Agent guidance |
| --- | --- | --- | --- |
| Project | `.agents/skills` in the current directory | `.pi/prompts` | A short block in `AGENTS.md` |
| Global | `~/.codex/skills`, `~/.agents/skills` | None | None |

Each skill holds the absolute path of your clone, so keep the clone in its place. `walkr setup --help` writes nothing, also with `--global`.

### Install for a Pi profile

A global setup writes no Pi prompt aliases. For them, see [Set up Walkr for a Pi profile](pi-profile.md).

### Conflicts and updates

Setup checks every target before it writes. After a conflict, no file has changed.

- **An update** replaces only files that setup wrote and that you did not change. `.walkr-setup.json` records the hash of each one.
- **A conflict** stops setup with the exact path: a file that you changed, an unknown file of the same name, or a symbolic link at a target. There is no force option. Move or correct the file yourself, then run setup again.
- **A retired skill or prompt** goes when the record names it and it is unchanged, then its empty folder. A changed one stays, and setup prints its path. Setup does not touch a file that no record names.
- **An old `human-review` skill** that setup knows moves to `.walkr-setup-backups/human-review-<hash>` in the same agent directory. Known old guidance in `AGENTS.md` becomes the short Walkr block. Changed guidance stays, and setup prints a warning.

Setup also looks for another skill with a Walkr name. It reads only the selected agent directories and the Pi profile of the call, and follows links there only to read. Check parent directories, other Pi profiles, other resource paths and packages yourself. It reads only a simple form of the skill header, so it can refuse a valid skill, for example one with a quoted `description` over several lines.

Run one setup at a time. A write that fails in the middle is not taken back.

## Compatibility names

Walkr comes from Human Review. These names stay:

- The `HUMAN_REVIEW_*` environment variables.
- The `x-human-review-token` header of the local HTTP API.
- The default state directory `~/.human-review`.

The old `/human-review` skill is not installed.
