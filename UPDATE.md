# Update the kit

Use this page to move an installed kit to a new version. Do these parts once, in this order:

1. [Before the pull](#before-the-pull): note the date of your version and check six cases.
2. [Get the changes](#get-the-changes) from start to end. One of its steps sends you to [Refresh installed copies](#refresh-installed-copies) and back. Its last step loads the update in each open Pi session.
3. The parts "After the update" of the [one-time steps](docs/guides/one-time-update-steps.md) that are for you.

`<clone>` is the folder of the kit repository, and `<profile>` is the folder of your Pi profile. A launcher is the program `~/.local/bin/<name>` that starts Pi with the profile `<name>`.

## Before the pull

Start with a clone that you did not pull yet, because a second `git pull` hides what the first one brought.

Warning: closing a Pi session ends each Herdr wait that is not in the task ledger, for example outside the Herdr app. Some steps below close sessions, so let these waits finish first.

1. Note the date of your present version. You need it later to find the one-time steps that are for you.

   ```sh
   git log -1 --format=%cs
   ```

   With commits of your own on top, note the date in the name of the last tag instead: `git describe --tags`. When you pulled already, add `ORIG_HEAD` at the end of the command, or `<old tag>` for a clone on a tag.

2. Check these cases. They count at each date. When one fits, do its part "Before the pull" now:

   | Your case | Read | Before the pull |
   | --- | --- | --- |
   | You use the core edition now, and this computer had the full edition or a core of 2026-12-20 or earlier. | [From an older core or the full edition](docs/guides/one-time-update-steps.md#2026-12-21-from-an-older-core-or-the-full-edition) | Remove the old parts. The pull removes files that you need for this. |
   | The profile still has the module `artifacts`. | [The servr rename](docs/guides/one-time-update-steps.md#2026-11-28-the-servr-rename) | Stop the old server. The pull removes its command. |
   | The profile uses the old macOS desktop package. | [Replace the macOS desktop package](docs/guides/one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package) | Check the settings and close the Pi sessions of the profile. |
   | The profile still uses an MCP adapter package (`mcp-adapter.json`). | [Native MCP in both editions](docs/guides/one-time-update-steps.md#2026-12-16-native-mcp-in-both-editions) | Nothing. Its review comes **after the pull and before the upgrade**, in step 5 of [Refresh installed copies](#refresh-installed-copies). |
   | You use OpenViking with the kit. | [Waiting OpenViking text](docs/guides/one-time-update-steps.md#2026-12-30-openviking-text-that-waits) | First close all agent sessions, because a session can leave a new file when it closes. Then look for files that end in `.json` or `.processing` directly in `~/.openviking/pending/` or in the folder of `OPENVIKING_PENDING_DIR`. If there are any, copy the folder: after the pull, the first start of an agent deletes the old files. If there are none, only keep the sessions closed until the pull is done. |
   | This computer has a `credsync` without the command `credsync record`. | [Agent starts go through `credsync`](docs/guides/one-time-update-steps.md#2026-12-30-each-start-of-an-agent-goes-through-credsync) | Install a version that has this command. After the pull, a start of an agent can wait with an older one and show nothing. |

## Get the changes

Do [Before the pull](#before-the-pull) first. If you pulled already, do not pull again: skip step 1 and go on with step 2. For a clone on a tag, type `<old tag>` in place of `ORIG_HEAD` in the steps after step 1.

1. Get the new version into the clone. `git status` says `HEAD detached` for a clone on a tag.
   - **A clone on a branch.** Git merges the changes with your own commits and stops at a conflict:

     ```sh
     git pull
     ```

   - **A clone on a tag** has no branch to pull. Note the old tag (`git describe --tags`). After the first line below, `git tag --sort=-creatordate` lists the tags, the newest first:

     ```sh
     git fetch origin --tags
     git switch --detach <new tag>
     ```

2. Read the update block of each snapshot that the pull brought. A snapshot is one published version of the kit. The command prints the message of each new commit, the newest first:

   ```sh
   git log ORIG_HEAD..HEAD
   ```

   The update block names the Pi pin (the tested Pi version), the package folders that need `npm ci --ignore-scripts`, and the install templates that changed. Each snapshot commit and its tag carry one block. A pull over more than one snapshot brings more than one block, and `git log -1` shows only the last one. When the tag of a snapshot has a release entry on the release page of the repository, that entry holds the full release notes.

3. Look at the line `Pi pin:` of each update block. When the Pi version changed, install the new version before step 4:
   1. Read [the Pi release notes for the kit](docs/guides/pi-release-notes.md) of each version after the old one, up to the new one. Some name a step, for example for model IDs that are gone. `git show ORIG_HEAD:config/manifest.json | grep piVersion` shows the old version.
   2. Finish the work in your open Pi sessions and quit them. A session of the old version can fail after the installation.
   3. Run only the install command of [Install Pi](INSTALL.md#install-pi), not the check after it. Update each Pi that your profiles use: with the same `--prefix` as at its install, or without one when you used none. Do not change `PATH`.
   4. Check the Pi of each kit profile, also when you have only one: `python3 scripts/check_runtime.py --launcher ~/.local/bin/<name>`. For a profile without a kit launcher, use `--pi <full path of pi>` in place of `--launcher`.
4. Do [Refresh installed copies](#refresh-installed-copies), then come back for step 5. A pull changes files in the clone, not the copies in your home folder.
5. Load the update in each open Pi session. Keep a profile closed when its one-time step says so.

   Warning: `/reload` and a new start end each Herdr wait that is not in the task ledger, for example outside the Herdr app. The pane goes on, but its reply no longer arrives by itself. Let these waits finish first.

   - When no block shows a new Pi version, type `/reload`. Pi loads the changed extensions, skills and prompts again. In a coordinator session in the Herdr app, then call `herdr_collect`: it shows the replies that arrived in the meantime.
   - When a block shows a new Pi version, start Pi again. Quit each session that is still open first: `/reload` keeps the old Pi version.

The update is complete when each open Pi session has loaded it. In Pi, `/tenantext-doctor` checks the setup. Now do the parts "After the update" of your [one-time steps](docs/guides/one-time-update-steps.md).

With the terminal program herdr-core, `python3 packages/tenantext/skills/herdr/scripts/open_sessions.py` lists the open sessions that loaded the kit before the last change, with the command for each. It changes nothing.

## Refresh installed copies

Refresh only the parts that changed and that you use. Links into the clone need no copy step.

1. See what changed in the pull. With a clone on a tag, type `<old tag>` in place of `ORIG_HEAD`:

   ```sh
   git diff --name-only ORIG_HEAD HEAD
   ```

2. When an update block names a package folder on the line `npm ci --ignore-scripts needed in:`, run `npm ci --ignore-scripts` in that folder. Return to the kit root after each run.
3. In the table of the [one-time steps](docs/guides/one-time-update-steps.md), find the steps that are for you. Take the steps with the date that you noted [before the pull](#before-the-pull) or a newer one. Also take each of the six cases there that fits, at each date. Do their parts "With the upgrade" in steps 4 and 5.
4. Choose the modules of the upgrade: **all** the modules you use, in one run. [The table](#what-the-upgrade-refreshes) says what to select for each change.

   Warning: An upgrade turns off each AWS row of the kit in this Pi profile that you leave out. `--with all` omits AWS, `computer-use-macos`, `agent-mail`, `commandr`, `confluence` and `memory-search`.

5. Upgrade each affected profile. Check these conditions before each run:
   - When the profile still has the old MCP adapter, follow [Review the servers first](docs/guides/leave-the-mcp-adapter.md#review-the-servers-first).
   - Name each AWS row that you want to keep in `--with`.
   - With Bash or Zsh, each run makes its profile the default for `pi`, so upgrade your default profile last.
   - Give a profile without a kit launcher also `--runtime <full path of pi>`, on each upgrade ([The Pi executable](docs/guides/install-reference.md#the-pi-executable)). Without it, the upgrade can use another Pi, or stop when no Pi is on your `PATH`.

   Run the upgrade from the kit root, with your shell and your modules. For example, for `main` with only Walkr and agent mail:

   ```sh
   ./install.sh --upgrade main --with walkr,agent-mail
   ```

6. If you ran `walkr setup` in a project, run it again from the root of that project. This updates the project skills, `.pi/prompts` and the standard Walkr block in `AGENTS.md`. Then return to the kit root.
7. When `~/.agents/skills/herdr` is a real folder and not a link, run `packages/tenantext/skills/herdr/install.sh` with `HERDR_SKILL_HOME` unset. It keeps a backup and links this path to the clone.
8. With `servr`, restart the server after the last upgrade, because a running server keeps the old program. Leave this step out when you replace the old module `artifacts`: the part "After the update" of its page starts servr. Let each `walkr-compare wait` end first: when a user service runs servr, the restart can stop Walkr too. The restart also empties `server.log`, and the search texts in it are gone.

   ```sh
   servr off --keep-walkr
   servr start
   ```

   When servr runs as a user service, type `systemctl --user start tenant-servr` in place of the last command. Then `servr status` must say `running`.
9. Go back to step 5 of [Get the changes](#get-the-changes).

### What the upgrade refreshes

| What changed | What to select, and what the upgrade refreshes |
| --- | --- |
| Launcher or shell setup | Select `bash` or `zsh` for the named launcher, `pi-core` and the aliases. This adds [`account`](packages/tenantext/docs/accounts.md) to older launchers. Open a new shell in the kit root. The last profile you set up becomes the default. |
| Profile templates | The installer adds missing files and updates individual settings. Compare existing `settings.json` and `models.json` with [the templates](POST_INSTALL.md#a-template-of-the-kit-changed) by hand. |
| Module versions or server entries | Select the [npm and AWS modules](docs/guides/optional-modules.md), `mcp-codemode` and `okknow` that you use. The installer keeps your saved `okknow` origin. After npm changes, apply the peer overrides again: run only the second command of [the npm modules](POST_INSTALL.md#update-the-npm-modules), once for each upgraded profile, with the folder of that profile. |
| Walkr skills or prompts | Select `walkr` for the copies of the Walkr setup: the skills in your home folders and the prompts in `<profile>/prompts`. For the home folders alone, run `walkr setup --global` instead. It does not update Pi prompts. |
| App pages | Select `servr` or `walkr` for the corresponding build. For the pages alone, run `servr build --if-needed` or `walkr build --if-needed` with Node 24 and npm. Both commands keep a build that is current. |
| Agent mail or the kit `.gitleaks.toml` | Select `agent-mail` for `agent_mail.py` and `.gitleaks.toml` in `~/.local/share/tenant-pi/agent-mail/`. |
| DUMMIES autostart text | Add `--dummies` to turn on the switch and refresh the block in the profile instruction file. All Pi profiles share the switch. Reports start automatically only in profiles with the block. |
| Herdr integration | With `herdr` on `PATH`, the installer runs `herdr integration install pi` for the profile. Check for a `herdr:` warning. |

## The way back

To go back after an update with a new Pi version, you need both parts: the old tag of the kit and the old Pi. These steps are not tested. Step 3 replaces this page with its old version, so keep a copy open.

1. While the new Pi still runs, choose a default model that the old Pi lists too. To go back to a Pi older than 1.11.0, also remove the entries with `type` from `models.json`: an older Pi reads such an entry as a chat model. No kit template uses `type` or `classifierModelOverrides`.
2. Quit all Pi sessions.
3. In the clone, run `git switch --detach <old tag>`. `git tag --sort=-creatordate` lists the tags, the newest first. Your own commits stay on your branch. Switch back to that branch before the next update.
4. Run only the install command of [Install Pi](INSTALL.md#install-pi), with the same `--prefix` as before. It reads the old version from the old tag. Then check the Pi of each kit profile as in step 3 of the update.
5. Run `npm ci --ignore-scripts` again in each package folder where the update needed it. See what changed with `git diff --name-only <new tag> HEAD`. `ORIG_HEAD` does not show the changes of this way back, because `git switch` leaves it as it was.
6. Do [Refresh installed copies](#refresh-installed-copies) from step 4 on, with `--runtime` for each profile without a kit launcher. Then start Pi again.

## Check all machines

With the kit on more than one computer, `python3 scripts/installed_versions.py local <host>` prints the installed version of each part on this computer and on each SSH host. It only reads. A host with no answer is `not reachable`, and the exit code is then 1.

To leave out the names, write them to `~/.config/herdr-skill/machines.json`. `commandr order add --machine` reads the same names:

```json
{"machines": ["local", "<host>"]}
```

## Checks

A clean clone of a release tag needs no test run. For a clone with your own changes, run these checks. Each command must exit with 0.

1. In `packages/tenantext`, run `npm ci`. It deletes the links of step 2, so run it first.
2. Link the Pi packages into `packages/tenantext/node_modules`: in the same folder, run the whole block of step 2 of [package tests](docs/packages.md#tests), with the line that sets `G`. Do not run `npm ci` again. The tests and the type check need these links.
3. In the same folder, run the tests and the type check:

   ```sh
   npm test && npm run typecheck
   ```

4. Return to the kit root and run:

   ```sh
   python3 scripts/check.py --tier fast
   ```

## Sections that moved

Programs and older versions of the kit link to these headings on this page.

### From an older core or the full edition

Read [the steps of 2026-12-21](docs/guides/one-time-update-steps.md#2026-12-21-from-an-older-core-or-the-full-edition) **before the pull**.

### The servr rename

Read [the steps of 2026-11-28](docs/guides/one-time-update-steps.md#2026-11-28-the-servr-rename) **before the pull**.

### Replace the macOS desktop package

Read [the steps of 2026-12-20](docs/guides/one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package). They also say what to do when the installer stops at a desktop package.

### The module versions

Read [the module versions](docs/guides/move-versions.md#the-module-versions). An upgrade installs the versions of the kit. Only the maintainer moves them.

### The computer-use version

Read [the computer-use version](docs/guides/move-versions.md#the-computer-use-version) for the kit pin and each Pi profile.

### Other sections

| Section | New place |
| --- | --- |
| <a id="one-time-steps"></a>One-time steps | [One-time update steps](docs/guides/one-time-update-steps.md) |
| <a id="native-mcp-in-both-editions"></a>Native MCP in both editions | [The steps of 2026-12-16](docs/guides/one-time-update-steps.md#2026-12-16-native-mcp-in-both-editions) |
| <a id="commandr"></a>Commandr | [The module `commandr`](docs/guides/one-time-update-steps.md#2026-12-20-the-module-commandr) |
| <a id="after-the-pull"></a>After the pull | [What an older core or the full edition leaves](docs/guides/one-time-update-steps.md#after-the-update) |
| <a id="what-the-core-refuses-now"></a>What the core refuses now | [What the core refuses now](docs/guides/one-time-update-steps.md#what-the-core-refuses-now) |
| <a id="what-the-installer-changes"></a><a id="when-the-installer-stops"></a><a id="filters-that-carry-over"></a>What the installer changes, when it stops, and the filters that carry over | [The macOS desktop package](docs/guides/one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package) |
| <a id="the-pi-version"></a>The Pi version | [The Pi version](docs/guides/move-versions.md#the-pi-version) |
| <a id="move-the-macos-pin-later"></a>Move the macOS pin later | [The macOS package](docs/guides/move-versions.md#the-macos-package) |
| <a id="release-notes-of-pi-for-the-kit"></a><a id="pi-1120"></a><a id="pi-1110"></a><a id="pi-1100"></a><a id="pi-191"></a><a id="pi-180"></a><a id="pi-170"></a><a id="pi-161"></a><a id="pi-160"></a><a id="pi-152"></a>Release notes of Pi for the kit | [Pi release notes for the kit](docs/guides/pi-release-notes.md) |
