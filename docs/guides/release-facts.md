# Release facts and scripts

This page says what a release of the kit holds, how its tags work, what each script does and which parts are gone. To install the kit, start with [INSTALL.md](../../INSTALL.md).

## What a release holds

- `config/manifest.json` holds the tested Pi version, the accepted Pi range and the source of each module. `scripts/validate.py` checks it offline.
- The core install is `packages/tenantext` and the question extension at an exact version. The models template has no provider: a provider in `models.json` needs a literal base URL.
- Some [optional modules](optional-modules.md), including `servr` and `walkr`, use `install.sh` instead of `pi install`.
- The core install has no memory module. It has [the input history](../../packages/tenantext/docs/cross-session-recall.md), which keeps your typed prompts in one local store.
- No optional module is `ready`. A fixed source version does not prove that a clean computer can use a module. See [the status labels](modules.md#status-labels).
- No pi-subagents module exists. To give work to other agents, use the Herdr skill of `packages/tenantext`. The Herdr application is a program of the computer that the kit does not install.
- The computer-use module for Linux is `computer-use`: agent-sh `computer-use-linux` 0.7.64. See [computer use](computer-use.md).
- The computer-use module for macOS 14 or later is `computer-use-macos`: `@injaneity/pi-computer-use` 0.5.1. Pi can request desktop permissions at startup in terminal UI and RPC modes. Not verified on a Mac: grants, input or screenshots. See [computer use on macOS](computer-use-macos.md).
- Pi warns about extension packages that list host-provided modules under `dependencies`. `scripts/patch_extension_peers.mjs` corrects the installed manifests. Run it again after each extension update. [Host peer overrides](../host-peer-overrides.md) names the packages and the command.

Warning: `.local/` may contain private client state. Its Git ignore rule is not a security or publication control.

## Snapshots and tags

The published copy is a snapshot mirror: the maintainer updates it with a reviewed snapshot of the kit. It takes no issues.

Each snapshot has a tag. [The table of the tracks](release-reference.md#release-tracks) has its form for each edition.

A tag can have a release entry on the release page of the repository. The entry holds [the release notes](release-checklist.md#release-notes) of that snapshot: the result of each gate of the release checklist and the open gaps. A tag with no release entry has no release notes.

## The scripts

| Script | What it is for | Guide |
| --- | --- | --- |
| `install.sh` | Creates or updates a profile in `~/.pi/profiles/<name>`: the templates, the modules and the commands. | [The install steps](../../INSTALL.md#run-installsh) |
| `scripts/check_runtime.py` | Compares the installed Pi, Node and Python with the manifest. | [Install Pi](../../INSTALL.md#install-pi) |
| `scripts/installed_versions.py` | Prints the installed versions of the kit, the Pi runtime and the Herdr app on each of your machines. | [Check all machines](../../UPDATE.md#check-all-machines) |
| `scripts/pi_update.py` | Detects new Pi releases, qualifies one in isolation, reads its notes and moves the pin. | [Pi update checks](../pi-update.md) |
| `scripts/check.py` | Runs the offline checks of the kit. | [Checks](../../UPDATE.md#checks) |
| `scripts/codeql_scan.py` | Scans the publish set of a commit with a local CodeQL bundle before a push. | [Publish steps](release-checklist.md#publish-steps) |
| `scripts/publish_portable.py` | Publishes the reviewed publish set as a portable snapshot branch. | [Publishing](../publishing.md) |
| `scripts/doc_check.py` | Checks the links, the JSON examples and the environment names of the published documents. The unit tests run the same check. | [The documentation check](troubleshooting.md#the-documentation-check-fails) |

The Python scripts of the table print their options with `--help`, except `scripts/doc_check.py`.

## Removed parts

- Promptr and slopscore, on 2026-10-21. Their last state is in the tag `kit-legacy/20261021`. Restore with `git checkout kit-legacy/20261021 -- packages/promptr`.
- The profile generator, the private overlay and the candidate lifecycle, on 2026-10-22. Their last state is in the tag `kit-legacy/20261022`.
