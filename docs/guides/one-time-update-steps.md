# One-time update steps

Some versions of the kit need a step that you do once.

## Where to start

- **You have not started the update.** Start with [the update](../../UPDATE.md#before-the-pull). It sends you here at the right time.
- **A step of the update sent you here.** Do only the part that it names, then go back.
- **You updated already, and the clone is current.** Do not pull again. Do the parts of your section in their order. Skip the part "Before the pull", except in the sections on macOS, OpenViking and `credsync`, where it still works. Your section says when you still need a step of it. For the part "With the upgrade", do only steps 4 and 5 of [Refresh installed copies](../../UPDATE.md#refresh-installed-copies), with one upgrade for each profile that your section names. Type `/reload` in each open Pi session of these profiles before the part "After the update".

## Find your steps

A step is for you when its text in "For you when" fits, and its date is the date of your present version or a newer one. The steps with "at each date" depend on the state of this computer or of a profile, so their date does not matter.

To see the date of your present version, run `git log -1 --format=%cs` in the clone before the pull. Directly after the pull, add `ORIG_HEAD` at the end, or `<old tag>` for a clone on a tag. With commits of your own on top, use the date in the name of the last tag instead: `git describe --tags`, with the same addition after the pull.

A step has at most three parts:

- **Before the pull.**
- **With the upgrade**, the one upgrade in step 5 of [Refresh installed copies](../../UPDATE.md#refresh-installed-copies).
- **After the update**, when the update is complete.

| Date | Step | For you when | When you do it |
| --- | --- | --- | --- |
| 2026-12-30 | [OpenViking text that waits](#2026-12-30-openviking-text-that-waits) | At each date: you use OpenViking with the kit, and files that end in `.json` or `.processing` are directly in `~/.openviking/pending/` or in the folder of `OPENVIKING_PENDING_DIR`. | **Before the pull**, then after the update |
| 2026-12-30 | [Agent starts go through `credsync`](#2026-12-30-each-start-of-an-agent-goes-through-credsync) | This computer has or had `credsync`. At each date: its `credsync` has no command `credsync record`. | **Before the pull**, then with the upgrade |
| 2026-12-30 | [Four small steps](#2026-12-30-four-small-steps) | You used `/recall-clear`, a variable holds a Copilot token for another host than `github.com`, Travelr uses a remote store, or you are the administrator of the shared memory of AgentCore. | After the update |
| 2026-12-30 | [Share the DUMMIES log](#2026-12-30-share-the-dummies-log-between-computers) | You want one log for all your computers. Optional. | After the update |
| 2026-12-30 | [`model-place` and new keys for `herdr-place`](#2026-12-30-the-command-model-place-and-two-new-keys-for-herdr-place) | You use Herdr on more than one machine. Optional. | After the update |
| 2026-12-28 | [The command `herdr-place`](#2026-12-28-the-command-herdr-place) | You use Herdr and run no upgrade. | After the update |
| 2026-12-27 | [The DUMMIES log is a local file](#2026-12-27-the-dummies-log-is-a-local-file) | You use DUMMIES and look for older entries. | No step, only a fact |
| 2026-12-24 | [Plain language](#2026-12-24-plain-language) | You use the language rules of the kit. | After the update |
| 2026-12-21 | [From an older core or the full edition](#2026-12-21-from-an-older-core-or-the-full-edition) | At each date: you use the core edition now, and this computer had the full edition or a core of 2026-12-20 or earlier. | **Before the pull**, then after the update |
| 2026-12-20 | [Replace the macOS desktop package](#2026-12-20-replace-the-macos-desktop-package) | At each date: the profile uses the old macOS desktop package `@amaster.ai/pi-computer-use`. | **Before the pull**, with the upgrade and after the update |
| 2026-12-20 | [Commandr](#2026-12-20-the-module-commandr) | You want the new module `commandr`. Optional. | With the upgrade, then after the update |
| 2026-12-16 | [Native MCP in both editions](#2026-12-16-native-mcp-in-both-editions) | At each date: the profile still has an MCP adapter package (`mcp-adapter.json`). | **With the upgrade, directly before it**, then after the update |
| 2026-11-28 | [The servr rename](#2026-11-28-the-servr-rename) | At each date: the profile still has the module `artifacts`. | **Before the pull**, with the upgrade and after the update |

DUMMIES are the compact reports of a coordinator session. `<clone>` is the folder of the kit repository, and `<profile>` is the folder of your Pi profile.

## 2026-12-30, OpenViking text that waits

The OpenViking module stores text on the disk when it cannot reach the server. The kit no longer sends the text that an older version stored.

Warning: after the pull, the first start of an agent with OpenViking deletes the old files that are older than 7 days.

First read [where to start](#where-to-start). Do the update by hand in a terminal, not with an agent.

**Before the pull:** do [Save the text](memory-openviking.md#save-the-text). It closes the sessions, looks for the files and copies them. Then go back to the update. Start no agent before the next part is done, also not for `/tenantext-doctor`.

**After the update:** do this before the parts of your other steps. Do [Send the text](memory-openviking.md#send-the-text) or [Delete the text instead](memory-openviking.md#delete-the-text-instead).

## 2026-12-30, each start of an agent goes through `credsync`

`credsync` is a program that records the starts of agents and gives them approved secrets. On a computer that never had it, nothing changes. On another one, first read [where to start](#where-to-start).

**Before the pull:** when this computer has `credsync`, install a version that has the command `credsync record`. Directly after the pull, each agent that the `herdr` scripts start uses `credsync`, also in a folder without a project file. With an older version, such a start can wait and show nothing, for example while `credsync allow` waits for an answer. Some older versions also do not record starts. If you pulled already, install it now, before you start an agent.

**With the upgrade:** upgrade each profile. Then `pi`, `pi-core` and the profile launchers use `credsync` for each start too.

Each start then leaves a line in the record, also in a subfolder and without an approval. When `credsync` was set up and the program is gone, each start prints a notice. For the setting that brings the old rule back, see [use `credsync` only in folders with a project file](project-secrets.md#use-credsync-only-in-folders-with-a-project-file).

## 2026-12-30, four small steps

**After the update:** do each point that is for you.

- **You used `/recall-clear` before.** It left pieces of your prompts in the store, and only a new run removes them. See [delete your prompts](../../packages/tenantext/docs/cross-session-recall.md#delete-your-prompts).

  Warning: each run deletes the whole recall history, also the prompts since your last run.

- **A variable holds a Copilot token for another host than `github.com`.** The Copilot meter no longer sends this token. Only if the token belongs to that host, name the variable in `tokenHosts`: see [a token variable for another host](../../packages/tenantext/docs/copilot-usage.md#a-token-variable-for-another-host).
- **Travelr uses a remote store.** A job that waited before the update has no recorded computer and is not sent. See [a job that does not go out](../../packages/servr/docs/travelr.md#a-job-that-does-not-go-out).
- **You are the administrator of the shared memory of AgentCore.** The new access rule counts only after you apply it. Read the whole section [Change the projects or renew a policy](../../packages/agentcore-memory-admin/README.md#change-the-projects-or-renew-a-policy) first, because the only way for the submit and the worker identity also deletes and moves records.

## 2026-12-30, share the DUMMIES log between computers

This is a trial, and it is off by default. Nothing is sent before `share.py on`. After it, each new entry of a project also goes to a private Forgejo repository, and `page.py recent` shows the entries of all computers. The share belongs to one repository: after you move its checkout, run `share.py on` again. See [the steps](../../packages/tenantext/skills/coordinator-skills/dummies/LOG.md#share-the-log-between-computers).

## 2026-12-30, the command `model-place` and two new keys for `herdr-place`

`model-place <model>` shows on which system a model runs or has room now.

1. Copy `packages/tenantext/skills/herdr/model-place.example.json` to `~/.config/herdr-skill/model-place.json` and change it. The command needs this setting.
2. An upgrade makes the link `~/.local/bin/model-place`. When you run no upgrade, make the link from the kit root:

   ```sh
   mkdir -p ~/.local/bin
   ln -s "$PWD/packages/tenantext/skills/herdr/scripts/model_place.py" ~/.local/bin/model-place
   ```

In `place.json`, the setting of [`herdr-place`](#2026-12-28-the-command-herdr-place), two keys are new:

- `host_memory` can have the key `on`: the machine that holds the file.
- A machine can have the key `open_until`: a UTC time such as `2026-01-31T12:00:00Z`. From this time on, `herdr-place` does not propose the machine. With `null`, it does not propose the machine until you set a time.

Both keys are optional. Add a key only after the update on that computer: an older `herdr-place` refuses it with exit code 2.

## 2026-12-28, the command `herdr-place`

`herdr-place` proposes a machine for a new Herdr space. An upgrade makes its link `~/.local/bin/herdr-place`. When you run no upgrade, make the link from the kit root:

```sh
mkdir -p ~/.local/bin
ln -s "$PWD/packages/tenantext/skills/herdr/scripts/place.py" ~/.local/bin/herdr-place
```

When `ln` says that the file exists, look at it with `ls -l ~/.local/bin/herdr-place`. It is the link, or a file of yours.

## 2026-12-27, the DUMMIES log is a local file

The log of a repository is now `.local/DUMMIES.md` of its main checkout, and Git ignores it in each branch. Outside a Git repository, the log stays in `${XDG_CONFIG_HOME:-~/.config}/dummies-skill/logs/<project>/`.

Nothing moves the older entries. They stay on the OpenKnowledge page `projects/<project>/DUMMIES` or in the old local log. Each computer now has its own log.

## 2026-12-24, plain language

Plain language by ISO 24495-1:2023 replaces Simplified English in the rules that the kit gives to the agent.

A running Pi session keeps the old rules until you load the update in it. After the update, run `/tenantext-doctor`. The row `rules-pi` says whether the rules are current and on.

## 2026-12-21, from an older core or the full edition

First read [where to start](#where-to-start).

A full edition, or a core of 2026-12-20 or earlier, set up parts for Claude Code and `agy`, the command of Antigravity CLI. The present core does not use or remove them, so remove them.

### Before the pull

Steps 2 to 4 need files that the pull removes. If you pulled already, do only step 1 now. If the update sent you here, then go back to it. Use the table of [After the update](#after-the-update) one time, when the update is complete: it also covers what steps 2 to 4 leave.

1. When Claude Code is still installed, list its plugins and marketplaces, and remove each one of the kit that the list shows. An older core and the full edition can both have installed them. Keep each plugin and marketplace of another source.

   | List | Remove |
   | --- | --- |
   | `claude plugin list` | `claude plugin uninstall tenantext@tenantext --scope user` and `claude plugin uninstall agent-mail@agent-mail` |
   | `claude plugin marketplace list` | `claude plugin marketplace remove tenantext` and `claude plugin marketplace remove agent-mail` |

2. After the full edition with `agy`, run `python3 scripts/kit_agy.py remove`.
3. When you installed the Claude Code status line or its key bindings, run `node packages/tenantext/claude-code/install-statusline.mjs remove`.
4. When you installed the launchers of Claude Code, remove their links:
   - With account slots, first run `claude-account use <slot>` for the login that `claude` must keep.
   - Look at each link with `ls -l`. Remove only a link into this clone: `claude` can also be the program itself.
   - The links in `~/.local/bin` are `claude`, `tenant-claude`, `claude1`, `claude2`, `claude3`, `claude-account` and `codex-account`.

### After the update

Find the rest from the kit root and remove it by hand:

| What stays | How to find it | How to remove it |
| --- | --- | --- |
| The skill links of the kit in `~/.claude/skills`, also a link through another link (for example `~/.claude/skills/herdr` to `~/.agents/skills/herdr`) | `find ~/.claude/skills -maxdepth 1 -type l -exec sh -c 'case "$(readlink -f "$1")" in "$PWD"/*) echo "$1";; esac' sh {} \;` lists each link whose last target is in this clone. | Remove each listed link with `rm`. Keep `~/.agents/skills/herdr`: Pi uses it. |
| The Walkr skill copies in `~/.claude/skills` | `~/.claude/.walkr-setup.json` names each copy. | Remove each copy that you did not change, then the manifest. |
| The settings of the kit in `~/.claude/settings.json` | The `env` entries `DISABLE_TELEMETRY` and `DISABLE_ERROR_REPORTING`, the `deniedMcpServers` entries of `--claude-aws`, and the backups `settings.json.backup-*` | Edit the file. Remove the backups. |
| The status line, its key bindings and the launchers, when you pulled before you removed them | Compare with the records in `~/.claude/tenantext`: the `statusLine` entry of `~/.claude/settings.json` with `tenant-kit-statusline.json`, and the bindings in `~/.claude/keybindings.json` with `tenant-kit-keybindings.json`. The launchers are the links of step 4 above. | Remove an entry only when it equals its record, and a link only when it points into this clone. Remove a key binding only when it is also the only one for its keys in the context `Global`. With more than one, keep all of them. `alt`, `opt`, `option` and `meta` are the same key. An entry that you changed is yours and stays. When you are not sure, keep it. `claude` keeps its present login. |
| The parts of `agy`, when you pulled before you removed them | The records are in `~/.gemini/config`. Compare the server `codemode` in `mcp_config.json` there with `tenant-kit-codemode-entry.json`, and in `~/.gemini/antigravity-cli/settings.json` the `statusLine` with `tenant-kit-statusline.json` and the allow rules with `tenant-kit-allow-rules.json`. These parts have no record: the links in `rules` and `skills`, and the keys `tenant-kit` and `openviking` in `hooks.json`. | Remove an entry only when it equals its record. When a settings file is itself a link, leave it. Look in `rules` and `skills` only when the folder is not itself a link. Remove a link there only when its own target, which `ls -l` shows, is in this clone. A link to another place stays, also one to `~/.agents`. Remove a key only when each of its commands is `node` and one path in this clone, with no other word. The rest is yours and stays. When you are not sure, keep it. |
| What the removal of the status line leaves in `~/.claude` | The backups `settings.json.bak-*` and `keybindings.json.bak-*`, and the records `tenant-kit-statusline.json` and `tenant-kit-keybindings.json` in the folder `tenantext` | Remove them when you do not need the backups. Without Claude Code, also remove an empty `skills` folder, a `settings.json` that holds only `{}` and a `keybindings.json` with no binding. |
| The entries of Claude Code and `agy` for the herdr skill | Find them by harness, not by a word in the model ID: a Pi model ID can hold `claude`. In `~/.config/herdr-skill/models.json`, an entry under the key `claude` or `agy` of a role, and a reviewer slot with `"harness": "claude"` or `"harness": "agy"`. In `model-table.json`, a row with that `harness` value. | Remove the entry, the slot or the row. Keep each entry and row of the harness `pi`. |

When `~/.claude` is empty after these steps and you do not use Claude Code, remove the folder with `rmdir ~/.claude`.

### What the core refuses now

- `herdr-role-set` refuses a role set, the models for each agent role, with a Claude Code or `agy` label. It exits with 2 and opens no pane. The choice stays in the Herdr app. Choose a Pi label in its Role models window.
- The Models section of Configuratr does not show the entries of Claude Code and `agy`. It saves nothing in a reviewer slot that holds one of them: choose another slot.
- `servr travelr run` moves a waiting job of Travelr, a part of servr, to `~/.local/state/tenant-servr/travelr/jobs/bad/` when the job is for Claude Code or `agy`, and prints the reason. `servr travelr jobs` lists the file with the reason. A job of the outbox moves to `outbox/rejected/`, beside a file `<name>.reason.txt`. A job that an earlier version made has no recorded computer: it stays in `outbox/` and is not sent (see [the Travelr store](../../packages/servr/docs/travelr-records.md#jobs-for-another-computer)). Remove these files when you do not need them.
- The Anthropic meter is off when its saved source list holds only `claude-code`. To read the Pi login, set `"sources": ["pi"]` in `<profile>/anthropic-usage/settings.json`.
- A Herdr pane that runs Claude Code or `agy` stays as it is. The core does not make it the coordinator and does not read its transcript.

## 2026-12-20, replace the macOS desktop package

The module `computer-use-macos` now uses `@injaneity/pi-computer-use@0.5.1` on macOS 14 or later. Use the installer: a direct `pi install` of the new name does not remove the old package.

Warning: The new tools do not ask before each action. Screenshots, interface text and typed text can reach the model provider.

Warning: Setup can replace the helper app. In terminal UI and RPC modes, Pi can request new grants before any tool call.

First read [where to start](#where-to-start).

**Before the pull:**

1. Read [computer use on macOS](computer-use-macos.md). Check the helper path and the project settings. To keep the extension off, also read [the filters](#filters-that-carry-over).
2. Close the Pi sessions of that profile. Keep the profile closed until the last step below.

**With the upgrade:** the upgrade of this profile replaces the package. Run it in zsh, and add `computer-use-macos` to your other modules and the installed AWS rows that you want to keep. With the old MCP adapter, follow [Review the servers first](leave-the-mcp-adapter.md#review-the-servers-first) directly before it. The command is `./install.sh --upgrade <name> --with computer-use-macos,<your other modules>`.

**After the update:**

1. Check the `packages` list in `<profile>/settings.json`. It must contain the new desktop package and not the old one. Other packages stay. If the removal failed, correct the error and repeat the upgrade.
2. Check your other profiles. Then revoke the grants for `CuaDriver.app` that no profile uses in System Settings. The installer does not stop a running driver or remove a separate app.
3. Start Pi with this profile when you are ready to review the grants for `pi-computer-use.app`. Check the new settings with `/computer-use`.

### What the installer changes

- It backs up `settings.json`. After installing the new package it runs `pi remove npm:@amaster.ai/pi-computer-use` in that profile. npm normally removes the old bundled driver with the unused runtime dependency. It can keep dependencies that another package uses.
- The old `pi-computer-use` block in `settings.json` stays. The new extension ignores it.
- It backs up an existing `extensions/pi-computer-use.json` before setting missing or invalid `browser_use` and `headless` values.

### When the installer stops

The installer stops before writing if it cannot identify a desktop package safely:

- **The entry in `settings.json`.** Check the indicated `packages` entry. Pi needs `npm:` at the start of the source, without a leading space. Neither desktop name can be an npm alias for a different package.
- **The installed files.** The installer checks the package and its extension file under the profile's `npm/node_modules`. It refuses links, unreadable manifests, and a `package.json` larger than 1 MiB. It needs a real package directory, because a package manager such as pnpm can create a link again on each install. For an unexpected layout, restore the original files of the pinned package without changing the filter in `settings.json`. Then retry the upgrade.
- **No copy in the profile.** Pi can then use a global installation. An exclusion for its absolute path can miss the profile copy after the upgrade. In this case, the installer requires the old pin (`0.1.46`) or the new kit pin. It refuses a filter that might enable the extension after the upgrade.

To keep the extension off, set `"extensions": []` on the package entry before retrying. This works with other versions and layouts too. It does not bypass the checks for links, unreadable manifests or aliases.

### Filters that carry over

- If the profile already lists the replacement, its own filter stays. The inventory reports an unclear filter there as unknown.
- Otherwise, the installer sets `"extensions": []` on the replacement if a package filter disables the old extension. It also treats unclear legacy filters as disabled. The inventory reports unknown when it cannot verify the package or extension path.
- The installer and inventory recognize simple file names and patterns with `*` or `?` up to one directory deep. They do not interpret extended patterns such as `!dist/*.@(js|ts)`.

Review the replacement entry before enabling it.

## 2026-12-20, the module `commandr`

The optional module `commandr` reads the questions of the Herdr app. First read [where to start](#where-to-start).

**With the upgrade:** add `commandr` to the modules of the upgrade, on each machine where you want the command. `--with all` leaves it out.

**After the update:** run `~/.local/bin/commandr doctor`. A missing question folder is normal before the first Herdr app request. The link uses the files of the clone, so later pulls update the command. No service or mode starts. See [Commandr](commandr.md).

## 2026-12-16, native MCP in both editions

The kit now uses the built-in MCP client of Pi, which connects Pi to tool servers. An older profile has an adapter package and its file `mcp-adapter.json`.

Warning: without the review below, Pi can start a server with your secrets in its environment, or run a header or variable value as a command.

Warning: without `mcp-adapter.json`, the upgrade removes the adapter but cannot convert servers from other files.

First read [where to start](#where-to-start).

**With the upgrade:** directly before **every** upgrade of a profile with the old adapter, follow [Review the servers first](leave-the-mcp-adapter.md#review-the-servers-first). It needs the files of the new kit, so it comes after the pull.

**After the update:** check `/mcp` in Pi and sign in again where necessary. Pi disables servers with unsupported settings.

The upgrade does this:

- It backs up the settings and server files under `<profile>/backups/mcp-native-<UTC time>/`.
- It converts `mcp-adapter.json` to `mcp.json`, removes the adapter package from the settings and enables native MCP with codemode.
- It stops before any change when `mcp.json` is not recognized or a required kit server would be lost. Read [the conversion and restore instructions](leave-the-mcp-adapter.md) before you retry.

What else changed:

- `--with all` includes `mcp-codemode`. `okknow` and `aws-core` add their servers to `mcp.json` without a separate MCP module.
- For one release, `--with mcp` selects `mcp-codemode` and prints a notice. Update saved commands now.
- Herdr now keeps native Pi MCP settings even with `--strict`.

## 2026-11-28, the servr rename

The server of the old module `artifacts` is now servr. Its page and store are now artifactr. The code reads no command, route, setting or folder of the old names.

Do these steps on each computer with the old module, also on the computer of a remote store. First read [where to start](#where-to-start).

**Before the pull:** stop the old server with `artifacts off`, because the pull removes this command. If you pulled already, skip this part: step 1 of "After the update" stops the old server. If the update sent you here, go back to it now, and do each of the two parts below one time, when the update names it.

**With the upgrade:** select `servr` in place of `artifacts` in `--with`. The run adds `<clone>/packages/servr` to the profile and links `servr`, `artifactr` and their two skills.

**After the update:**

1. Run `servr migrate --dry-run`, then `servr migrate`. If the old server still runs, use `servr migrate --dry-run --stop-old`, then `servr migrate --stop-old` instead. On macOS, the dry run prints how to stop that server by hand: do that, then use the first two commands. The migration copies the configuration files of the server and the store into the new folders, keeps their modes, and deletes nothing. Note each `kept:` line of this first run. A second run says `already migrated` when nothing changed.
2. Do what each `owner:` line of the migration says: rename the Bitwarden item, or move the Vault secret, to the new name. The key stays the same.
3. Remove the old entries that the `stale:` lines name, for example the entry `<clone>/packages/artifacts` in the `packages` list of the profile settings and `~/.local/bin/artifacts`. The installer leaves them.
4. Start the server: `servr start`. Log in again in the browser with the same key: the session cookie has a new name.
5. In each `ops-footer/settings.json` with the key `showArtifactServer`, rename the key to `showServr`.

A `kept:` line names a path in an old folder that a setting still uses. Before you remove an old folder, move each file that your noted lines name, and change its path in the new settings, in the folder that the migration printed after `->`. A new run does not check this. After a change it stops with `refused:`, and while the server runs it stops before that. `servr migrate` never removes the old folders. Remove them when you need nothing else in them.

### The old and the new names

| Before | After |
| --- | --- |
| The module `artifacts` (`install.sh --with artifacts`), the package `packages/artifacts` | The module `servr` (`install.sh --with servr`), the package `packages/servr` |
| The CLI `artifacts` | The CLI `servr` for the server (`setup --port`, `start`, `off`, `status`, `events`, `walkr-url`, `login`, `migrate`) and the CLI `artifactr` for the files (`setup --remote`, `upload`, `list`, `open`, `archive`, `restore`, `delete`, `retitle`, `retention`, `doctor`) |
| The skills `artifacts` and `artifacts-server`, the command `/artifacts-server` | The skills `artifactr` and `servr`, the command `/servr` |
| The pages `/artifacts` and `/artifacts/archive` | `/artifactr` and `/artifactr/archive` |
| `~/.config/tenant-artifacts/`, `~/.local/state/tenant-artifacts/` | `~/.config/tenant-servr/`, `~/.local/state/tenant-servr/` |
| `~/.local/share/tenant-artifacts/store` | `~/.local/share/tenant-artifactr/store` |
| The Bitwarden item `tenant-artifacts admin (<host>)`, the Vault path `kv/tenant-artifacts/<host>/admin` | `tenant-servr admin (<host>)`, `kv/tenant-servr/<host>/admin` |
| The footer setting `showArtifactServer` | `showServr` |
| The event channel `/events/v1` | `/events/v2` |
