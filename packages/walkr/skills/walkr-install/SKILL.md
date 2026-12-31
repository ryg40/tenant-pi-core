---
name: walkr-install
description: Guide an agent through installing Walkr from a clone for a user - the Walkr commands and agent skills. Use when a user asks to install, set up, update or uninstall Walkr. Ask questions and follow INSTALL.md.
---

# Install Walkr for a user

Read [INSTALL.md](../../INSTALL.md) first. It holds the order, the commands and the checks. This is a question list, not a second install flow.

Use your question tool, or plain text. Offer two to four concrete options, with the recommended option first. Ask before each change to the machine: an install, a new directory, a link. Never run `install.sh` with `sudo`.

## Questions

- "Which Node.js do you want Walkr to use?" Ask when several installs exist or `node --version` is below 20.19.0. Options: the newest installed Node (recommended), install a newer Node first. Follow [the prerequisites](../../INSTALL.md#prerequisites).
- "Where is the clone, or where do I clone it?" Ask only when unclear. Options: `~/tenant-pi` for a clone of the kit (recommended), a directory that the user names. Follow [the clone](../../INSTALL.md#clone).
- "Where do the command links go?" Options: `~/.local/bin` (recommended), another directory on `PATH` (`--bin-dir`). Say when the directory is not on `PATH`. Follow [the options](../../INSTALL.md#options).
- "Where do the agent skills go?" Options: this project (`--project <dir>`, recommended when the user works in one project), all projects of the user (`--global`), no skills (`--skip-setup`). Follow [where the skills go](../../INSTALL.md#where-the-skills-go).
- "Run a dry run first?" Options: yes (recommended), no. A yes is `--dry-run` with the same options. Show its output before the real run.

Then run `install.sh` with the answers and `--yes`. When a link name is in use, or setup reports a conflict, stop and ask. Do not move or delete a file of the user without a separate yes. Follow [troubleshooting](../../INSTALL.md#troubleshooting).

## Uninstall

A user can have more than one Walkr install. Ask these questions before you remove anything:

1. "Which install do you want to remove?" Options:
   - The install by the kit (`install.sh --with walkr`): follow `docs/guides/modules.md` in the clone of the kit, section "Remove walkr". It replaces the steps of INSTALL.md.
   - The install by the `install.sh` of Walkr, for one project or for all projects: ask for the project and for its `--bin-dir`. Follow the steps of [uninstall](../../INSTALL.md#uninstall).
   - An install with `--skip-setup` or a manual install: ask for the folder of its command links. Follow [other installs](../../INSTALL.md#other-installs).
   - An install by a program: ask which options the program gave to the setup: `global`, `home`, `piAgentDir` and the project. Without `home`, ask which user ran the program. Follow [other installs](../../INSTALL.md#other-installs) and use only these folders.

   When the user does not know, show the hint in [uninstall](../../INSTALL.md#uninstall) and stop. Remove nothing until the user names the install.
2. "What do you want to remove?" Ask only for an install by the `install.sh` of Walkr or a manual install. The kit has its own guide, and a program makes no links. Options: everything of this install, or the command links only. For links only, do step 1 of [uninstall](../../INSTALL.md#uninstall). For a manual install, also check the links as [other installs](../../INSTALL.md#other-installs) says. The skills and the clone stay.
3. "Which other Walkr installs stay?" Keep the command links, the skills and the clone that they use, by the conditions in steps 1, 4 and 5 of [uninstall](../../INSTALL.md#uninstall).

Then show the user each file and link that you will remove, and each step that you skip. Start after a yes.

A yes to "remove everything" covers only what the setup wrote. Stop and ask again, with the text or the file list in the question, when you find one of these:

- Text in the Walkr block of `AGENTS.md` that is not in `src/setup.js`. Keep it until the user decides.
- A changed skill file. Keep it until the user decides.
- A clone that step 5 lets you delete. Show its lists, also when they are empty. Keep the clone until the user confirms that nothing in it is needed.

## Checks

1. `walkr --help` prints the help. This proves that the link and `PATH` work.
2. Check each skill in the install guide's list under [Where the skills go](../../INSTALL.md#where-the-skills-go). With `--skip-setup`, record this check as "not run".
3. Optional, with a yes from the user: `walkr-compare open` prints the address of the Compare page. Follow [the first comparison](../../INSTALL.md#first-comparison).

Record each check that did not run as "not run".

## Report

End with this shape:

```text
Clone: <path>
Node: <version>
Command links: <bin directory>, on PATH: yes|no
Skills: project <dir> | global | skipped
Checks: walkr --help <pass|fail|not run>; skills <pass|fail|not run>; first comparison <pass|fail|not run>
Open items: <PATH line to add, conflicts, or none>
```
