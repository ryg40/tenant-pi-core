# Maintain the Herdr setup

This page is for the maintainer of the kit. It says what is proven about [the setup of Herdr and the question tool](herdr-setup.md), which live checks are open, and how the question extension is pinned.

## What is proven

Both parts have offline checks only. One result does not prove another: a command on `PATH` proves no running server, no session, and no loaded skill. A loaded skill proves no session and no question tool. These two results need no live session:

| Result | How to get it | Values |
| --- | --- | --- |
| Herdr command | `herdr --version` | the version, or no command |
| Herdr skill in the profile | `scripts/pi_update.py qualify`, step `profile-load`, with the Pi of the qualification | passed, failed |

## Live checks that the owner approves

The kit does not run these checks. Get the approval of the owner before each one. Record it as passed, failed, blocked, or not run, and never as passed when it did not run.

| Check | Steps | Status |
| --- | --- | --- |
| The question dialog | It sends a model request. Start the profile in an interactive terminal, and look for an extension error. Ask the agent for one question with two options. The dialog shows both, and your answer reaches the agent | Not run |
| The plain-text fallback | Start a session without the extension or without a terminal. The agent asks in plain text with numbered options | Not run |
| The temporary Herdr session | See [the steps](#the-temporary-herdr-session) | Not run |

### The temporary Herdr session

Warning: do not stop or delete a session that this check did not create, and do not run `herdr server stop`.

Send no prompt to an agent, so that no model request starts. These are the commands of `herdr --help` at version 0.9.5. A missing terminal blocks the check. Not verified: the exact order without a terminal.

1. See the names in use with `herdr session list`, and choose another one for `<name>`.
2. Start the test session with `herdr --session <name>`. The command uses a session that has this name already.
3. Read its state.
4. Stop only this session with `herdr session stop <name>`, then delete it with `herdr session delete <name>`.

## The question extension

- **Version.** `questions` in `config/manifest.json` and the settings template `config/settings.example.json` name the same exact version. `pi update --extensions` does not move it. `scripts/pi_update.py detect` compares it with the registry. [The Pi update checks](pi-update.md#pin) say how to move it.
- **Peers.** The package lists `typebox` under `peerDependencies` with the range `*`, so [the peer correction](host-peer-overrides.md) changes nothing for this version.
- **Review.** It covered the registry data (the name, the license, the one entry `./index.ts`, and the dependency lists) and the changes since the version before, not the whole package. The gaps of `questions` in the manifest name the versions.
- **Setup steps.** A step of the kit must not depend on the question tool.

## The commands

The text of each command is in `packages/tenantext/skills/herdr/commands/<command>.md`. Pi names a prompt after its file, and loads one prompt for each real file. So the plain name links to the file of the skill, and the `tenantext:` name to its copy in `packages/tenantext/shared/commands`.
