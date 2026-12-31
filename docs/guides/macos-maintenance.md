# macOS checks and trials for the maintainer

This page is for the maintainer of the kit: how to check a commit on a Mac, what the trials showed, and what a change of the status needs. To install the kit on a Mac, read [Install the kit on a Mac](macos.md).

## Status

No live stage or module is `ready` on macOS. Record each check as passed, failed, blocked or not run:

| Label | Meaning here |
| --- | --- |
| `unverified` | The instructions have no accepted live macOS trial. |
| `blocked` | A required tool, version or service is missing. |
| `skipped` | You did not install the module or run the step. |

An offline check that passes is recorded as passed, not as platform qualification. A skipped command is not evidence.

## Evidence that would change the status

The [release checklist](release-checklist.md#platforms-that-are-not-qualified) requires Gate 6 on a clean macOS user with Homebrew or nvm Node.
It also requires the tests and publish check on that machine.
Record exact commands, versions, and each check as passed, failed, blocked or not run.
Record the model reply separately.
The release maintainer must accept the record before macOS changes from **Not qualified**.

A kit path under `/tmp` or `$TMPDIR` must be the resolved `/private/...` form. `install.sh` and the tests handle this on their own.

## Mac check of a commit before its merge

The workflow "Offline checks (macOS)" runs only after a push to `main`. Before a merge, run its steps for a topic commit on a Mac with `scripts/mac_check.py`. Only the development checkout has the script and the workflow file.

Warning: The check runs the commands and the tests of the chosen commit as your Mac user. They can read and change your real home folder and use your Keychain. Run only commits that you trust.

```sh
python3 scripts/mac_check.py --ref <commit> --host <ssh host of the Mac>
```

`git config kit.macHost <ssh host of the Mac>` stores the host for this clone, so that you can leave out `--host`.
The command copies the commit to a new folder under `~/.cache/tenant-pi/ci/` on the Mac and runs the steps there under `caffeinate -i`. It prints the result, the time and the test counts of each step.
Exit code 1 means that a step failed; the line `mac-check: job … is red` names it. Exit code 2 means a wrong commit or another bad input, and nothing ran. Exit code 3 means that no check result came back: the host did not answer, the connection broke, or the host did not confirm the end of the run.
The steps stop at the `timeout-minutes` of the macOS job, or after 60 minutes when the job has none. The command then exits with code 124.
The log is `check.log` in the `--out` folder, or in a new temporary folder that the command names. A passed run removes its folder on the Mac unless you give `--keep`. When only this removal fails, the exit code stays 0, because the code is the proof of the check.

A failed or broken run also keeps its run folder on the Mac. A run folder of the kit holds about 1 GB, one of the app about 8 GB.
When a run folder stays, the last line of the output names it after `run folder kept:`. To remove it, run this command on the Mac with the name from that line.

Warning: Check the folder name before you run the command.

```sh
rm -rf ~/.cache/tenant-pi/ci/<run folder>
```

If `rm` reports a permission error, run `chmod -R u+w` on the folder, then run `rm` again.

## The GitHub macOS jobs before a public push

The same command runs the macOS job of a GitHub workflow for a commit that is not public yet. `--job` selects the job, and `--repo` names the checkout that holds the commit. The warning of [the Mac check](#mac-check-of-a-commit-before-its-merge) holds here too: run only commits that you trust.

The Mac needs Apple silicon, the Xcode command line tools, and `git` and `uv` from Homebrew. The app also needs Xcode. The computer that starts the command needs PyYAML for the app.

| `--job` | Commit | Workflow file at the commit |
| --- | --- | --- |
| `full` | The snapshot of the full edition of the kit | `.github/workflows/checks.yml` |
| `core` | The snapshot of the core edition of the kit | `.github/workflows/checks.yml` |
| `app` | The snapshot of the Herdr app | `.github/workflows/portable-checks.yml` |

```sh
python3 scripts/mac_check.py --job <job> --repo <checkout> --ref <commit>
```

The command runs each `run` step of the macOS job word for word. Stand-ins in the run folder replace the setup actions and the Node, Python and Git of the GitHub image. It stops with exit code 2 at an action, a run default or a condition that it does not know. It does not evaluate a job condition on the repository or the push event.
The output lists the differences to GitHub. For example, the native form of the screenshot test of the app takes the focus of the desktop, so it runs without a window.

## Packages for Apple silicon

On 2026-12-16, git 2.56.1, python@3.12 3.12.16 and node@24 24.24.0 had bottles, the prebuilt packages of Homebrew, for macOS 15, 26 and 27 and none for 14. All three listed `arm64_golden_gate` for macOS 27 (Golden Gate). A bottle listing does not prove that the kit runs. Not verified: the build of a native addon with the Xcode Command Line Tools and Node 24.

## Trial with a temporary home directory

A scratch-home trial on Apple silicon with macOS 27.3 reached the Pi prompt without a login.
The trial used Homebrew Node 24.24.0, Python 3.12.16 and Pi 1.10.0.
It ran `./install.sh` from zsh, not `zsh install.sh`.
Pi installed `fd` and `rg` in the profile. The temporary home had no `~/.pi/agent` directory before or after the trial.

Not verified in this trial: a clean macOS user, a model reply, optional services or desktop control.
The trial did not cover a new Homebrew install, nvm, the Betterleaks cask or the publish check.

## Trial of route 2

A standard user without administrator rights on macOS 27.3 followed [route 2](macos.md#route-2-one-user-without-homebrew), the clone of the core edition tag `core/20261220-30f1ec3` and the Pi install in a scratch home. It did so one time in new login shells, and one time with `zsh -c` only.
The user got uv 0.14.0, Python 3.12.16, nvm 0.40.8, Node 24.24.0 and Pi 1.10.0. `scripts/check_runtime.py` reported `match` for each.
After `./install.sh --shell zsh`, each order check of [Run install.sh](macos.md#run-installsh) printed `~/.local/bin/pi`. A `zsh -c` with the environment of an SSH command started the kit launcher.
Without the line of `~/.zprofile`, a login shell found `/usr/bin/python3` (Python 3.9.6) and a Node 26 in `/opt/homebrew/bin`.

Not verified in this trial: a real `ssh <host> <command>` into the scratch home, a model reply, and a Mac without the Command Line Tools.

## Observed install

Observed on Apple silicon with the versions below. This was not Gate 6. The trial used the previous macOS desktop package, not the current pin.

| Item | Observation |
| --- | --- |
| Versions | macOS 27.3, Pi 1.10.0, Node 24.24.0, Python 3.12.16, `uv` 0.13.15 |
| Install | `./install.sh --new <profile> --shell zsh` exited with code 0. |
| Selected modules | `hermes`, `wiki`, `memory`, `okknow`, `servr`, `walkr`, `mcp-codemode`, `aws-core`, `computer-use-macos` |
| Checks | `scripts/check_runtime.py` reported `match`. Pi loaded the profile. `/tenantext-doctor` reported no errors. |
| Model reply | After sign-in, `pi -p` returned `READY`. |

The local trial with a temporary home also loaded `better-sqlite3` 13.2.0 on arm64 despite npm install-script warnings, scanned the tree with the release archive of Betterleaks 1.9.0, and tried servr and Walkr with a file for the login key and no browser: Artifactr uploads, viewing, archive and restore passed. Compare and Feedback opened through servr, and the `wait` command of each page received the answer that the trial sent through the page API.
