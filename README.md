# tenant-pi

tenant-pi is a kit for Pi, a coding agent that runs in the terminal. It adds extensions, skills and optional modules to a Pi profile. A profile is a folder of your own that holds the settings, logins and sessions of Pi.

The kit is for a person who wants a ready Pi setup, and for an agent that sets one up for a user. `install.sh` writes a settings template and a models template into the profile. Pi then loads `packages/tenantext` from your clone as a local package. The installer never writes into `~/.pi/agent`, the default folder of Pi, and stores no credential.

## What you need

- Linux. macOS is not qualified: read [the macOS guide](docs/guides/macos.md) first.
- Git, Python 3.11 or later, and Node 24. [The prerequisites](INSTALL.md#prerequisites) say how to install them.
- A model for Pi: an account with a provider, or a model server or gateway of your own.

## Install

[INSTALL.md](INSTALL.md) has every step with its choices. This is the shortest way:

1. Install Git, Python and Node when they are missing ([the prerequisites](INSTALL.md#prerequisites)).
2. Clone the kit. The core edition is for Pi alone. [Editions](#editions) says what the full edition adds. `<account>` is the GitHub account that publishes the kit, as in the address of this page. For the core edition:

   ```sh
   git clone https://github.com/<account>/tenant-pi-core.git ~/tenant-pi && cd ~/tenant-pi
   ```

3. In the clone, [install Pi](INSTALL.md#install-pi) at the tested version.
4. Run the installer. For this example, name the profile `main` and select Bash or Zsh:

   ```sh
   ./install.sh
   ```

   The last line is `Complete: main`.

5. When Pi starts, the meters send the login tokens that they find, also outside of Pi, to their providers, unless you [switch them off](docs/guides/core-components.md#meters-and-logins) first.

   Start the profile. With the shell choice none, or with a gateway or a model server of your own, follow [the first start](INSTALL.md#first-start) in place of steps 5 and 6. In a new shell, `pi` does the same as this command:

   ```sh
   "$HOME/.local/bin/main"
   ```

6. Log in with `/login`, select a model with `/model`, and send a prompt. The install is complete when Pi starts without an extension error and the model replies.

An agent that installs the kit for a user reads [INSTALL.md](INSTALL.md) and the short question list in `skills/tenant-pi-install/SKILL.md`.

To update, start at [Before the pull](UPDATE.md#before-the-pull). Do not run `git pull` before it: some cases need steps first.

## Editions

Two editions come from one source:

- **Core edition**, the repository `tenant-pi-core`: the kit for Pi alone. It leaves out the support of other agent programs and the phone and Chatr parts of `servr`. `scripts/editions/core.txt` lists the files that it leaves out.
- **Full edition**, the repository `tenant-pi` of the same account: every kit package, with the parts that the core leaves out.

Steps marked "Full edition only" apply only to the full edition.

## Status

This is a portable release candidate.

- Linux is the first target. The offline stages are tested. Not verified: a complete live run on a clean computer, with a login and a model reply.
- No optional module is `ready` in this release. See [the status labels](docs/guides/modules.md#status-labels).
- macOS, Windows, Pi in a browser and Pi inside Herdr are not qualified. See [the release checklist](docs/guides/release-checklist.md#platforms-that-are-not-qualified).

## Guides

| Guide | What it is for |
| --- | --- |
| [Install](INSTALL.md) | The install steps with exact commands. Start here. |
| [macOS on Apple silicon](docs/guides/macos.md) | The install steps that differ on a Mac: Homebrew arm64, the Betterleaks binary and `PATH`. |
| [After the install](POST_INSTALL.md) | The commands for each later change: a module, the npm modules, the model, a second profile, the removal. |
| [Update](UPDATE.md) | Get a new version, refresh the installed copies and load the update in Pi. |
| [One-time update steps](docs/guides/one-time-update-steps.md) | The steps that one version needs once, the newest first. |
| [Secret handling](docs/secret-handling.md) | Install the secret scanner and the hooks, and what to do when a scan stops you. |
| [Troubleshooting](docs/guides/troubleshooting.md) | What you see when something fails, why, and what to do. |
| [Module guide](docs/guides/modules.md) | Choose, add and remove a module. Each module has a page of its own. |
| [Choose a memory](docs/memory-modules.md) | What each memory stores and sends, and how to set one up. |
| [Model providers](docs/guides/providers.md) | Connect GitHub Copilot, Google AI Ultra, Codex or a server of your own. |

<a id="reference-documents"></a>To look something up:

| Reference | What it holds |
| --- | --- |
| [Installer reference](docs/guides/install-reference.md) | The options of `install.sh`, what it writes, the commands that it sets up and its screen. |
| [Names for `--with`](docs/guides/optional-modules.md) | The names of the optional modules, the conditions of an upgrade and what the installation of a module writes. |
| [Core components](docs/guides/core-components.md) | The parts of every install: what each one does, stores and sends. |
| [Privacy](docs/guides/privacy.md) | What the kit separates, what it never does, what each component reads and sends, what the scanner checks. |
| <a id="the-scripts"></a><a id="facts-about-this-release"></a><a id="releases"></a>[Release facts and scripts](docs/guides/release-facts.md) | What a release holds, its tags, the scripts and the removed parts. |
| [Pi release notes for the kit](docs/guides/pi-release-notes.md) | What each Pi version changed for the kit. |
| [Architecture](docs/architecture.md) | The installed environment: terminal, selected Pi profile, runtime modules, state and optional services. To see it as a page, run `python3 scripts/architecture_build.py` and open `docs/architecture.html` from disk. |
| [Fields of `models.json`](docs/guides/models-json.md), [memory facts](docs/guides/memory-reference.md), [host peer overrides](docs/host-peer-overrides.md), [the secret scan](docs/secret-scan-reference.md) | Details of one subject each. |

For the maintainer of the kit or of a fork:

| Guide | What it is for |
| --- | --- |
| [Pi update checks](docs/pi-update.md) | Detect npm releases, read breaking changes, move the pin and qualify a Pi version in isolation. |
| [Move a version](docs/guides/move-versions.md) | Move the tested version of Pi, of an npm module or of the AWS rows. |
| [Release checklist](docs/guides/release-checklist.md) | The gates and steps of a portable release, also after a pin move. |
| [Full check on another machine](docs/guides/remote-check.md) | Run the full check of a commit on a second Linux over ssh: setup, use, limits and the way back. |
| [Publishing](docs/publishing.md) | Publish a snapshot of the kit. [Continuous integration](docs/publishing.md#continuous-integration) describes the offline checks of GitHub. |
| [In-tree packages](docs/packages.md) | The packages in `packages/`. |

The kit uses the MIT license in [LICENSE](LICENSE).
