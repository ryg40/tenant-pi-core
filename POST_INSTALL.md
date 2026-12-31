# After the install

This page has the changes that you can make after [the install](INSTALL.md). Each section is one task. The sections are independent of each other.

The commands use the profile `main`, your [default profile](INSTALL.md#default-commands), and the clone `~/tenant-pi`. For another profile, put its name in place of `main`: in the folder `$HOME/.pi/profiles/main` and in the launcher path `$HOME/.local/bin/main`. The launcher is the program that starts Pi with one profile.

- Do not use plain `pi` in place of the launcher path. `pi` starts the profile that you set up last with Bash or Zsh, and a kit launcher overrides `PI_CODING_AGENT_DIR`.
- A profile of `--shell none` has no launcher. In place of the launcher path, put `PI_CODING_AGENT_DIR="$HOME/.pi/profiles/<name>"` and then the absolute path of the Pi program itself.

`<clone>` is the folder of the kit repository, and `<profile>` is the folder of your Pi profile. Run each `./install.sh` command in the clone.

## Get a new version of the kit

Start at [Before the pull](UPDATE.md#before-the-pull). That page covers the pull, a new Pi version, the installed copies with the Walkr skills, and the load in each open Pi session.

## Add or remove an optional module

To add a module:

1. Read what the module needs in [the module guide](docs/guides/modules.md).
2. When the profile still has the old MCP adapter, follow [Review the servers first](docs/guides/leave-the-mcp-adapter.md#review-the-servers-first).
3. Upgrade the same profile with your shell and the modules that you use.

   Warning: the upgrade turns off each AWS row of the kit that `--with` leaves out. Name the rows that you want to keep.

   With Bash or Zsh, the run also refreshes the alias of the profile and makes the profile the default for `pi`. For a profile without a kit launcher, use `--shell none` and add `--runtime <full path of pi>`. This example adds the module `wiki`:

   ```sh
   ./install.sh --upgrade <name> --shell bash --with wiki --yes
   ```
4. Do step 4 of [add a module](docs/guides/modules.md#add-a-module): it names the start.

To remove a module, run `remove` with the same source, through the launcher of its profile. For another profile or one without a launcher, change the path as [the top of this page](#after-the-install) says:

```sh
"$HOME/.local/bin/main" remove npm:pi-hermes-memory
```

[Remove a module](docs/guides/modules.md#remove-a-module) names the way for each other kind of module.

## Update the npm modules

You need this task only for npm modules that you added yourself. The upgrade of [Refresh installed copies](UPDATE.md#refresh-installed-copies) installs the versions of the kit modules from `config/manifest.json`. See [the module versions](docs/guides/move-versions.md#the-module-versions).

Run these two commands once for each profile. Both change only the profile `main`. For another profile or one without a launcher, change them as [the top of this page](#after-the-install) says.

1. Move each module without a version to the newest version of the registry. The command does not change a module with an exact version, and each npm module of the kit has one. `--no-approve` keeps the command out of the packages of a trusted project.

   ```sh
   "$HOME/.local/bin/main" update --extensions --no-approve
   ```

2. Correct the host-provided peers again, the modules that Pi supplies itself. See [host peer overrides](docs/host-peer-overrides.md).

   ```sh
   PI_CODING_AGENT_DIR="$HOME/.pi/profiles/main" node "$HOME/tenant-pi/scripts/patch_extension_peers.mjs"
   ```

## Change the model or the login

Use `/login`, `/model` and `/scoped-models` inside Pi. Press `Ctrl+S` in `/model` to save a model as the default. Pi writes these choices into `<profile>`, and the kit does not read them.

## A template of the kit changed

`install.sh` copies the whole `settings.json` and `models.json` templates only when the files are absent, so a profile keeps the copy of its install. Compare the files by hand, once for each profile, and copy a change that you want.

Warning: The differences can show credentials. Keep the output private.

```sh
diff "$HOME/tenant-pi/config/settings.example.json" "$HOME/.pi/profiles/main/settings.json"
diff "$HOME/tenant-pi/config/models.example.json" "$HOME/.pi/profiles/main/models.json"
```

An upgrade can still add or change single settings. For example, it adds `"theme": "dark"` when the profile has no `theme` key. This theme gives the reply colors of the kit: amber headings and violet inline code. A `theme` of your own stays.

## Add a second profile

1. Choose the name. It selects both `~/.pi/profiles/<name>` and the command that starts the profile. The script refuses an existing name.
2. Choose the shell. A Bash or Zsh install also makes this profile the default for `pi`. Choose `zsh` for Zsh, or `--shell none` to leave the commands alone.
3. Run this command, or run `./install.sh` and answer its questions:

   ```sh
   ./install.sh --new <name> --shell bash --with none --yes
   ```

Profiles share the clone, but not login or session files. A memory module can use shared storage.

## Remove the kit

These steps remove the kit completely. Skip a step for a path that does not exist. Leave a file or a link of another owner with the same name.

Warning: the profile folder holds the login (`auth.json`), the sessions and the memory of its modules. Step 5 deletes them.

1. **Stop the programs of the kit.** Quit each Pi session, and run `servr off`. It also stops the live Walkr server of this clone, on Linux and on macOS. When `servr off` cannot prove that the process is that server, it leaves the process running and prints the process ID and the next command. Stop that process only when its command is `node <clone>/packages/walkr/src/server-entry.js`, with no other argument.
2. **Clean the startup file**, `~/.bashrc` or `~/.zshrc`.
   - Remove each block from a `# >>> tenant-pi` line to its `# <<< tenant-pi` line.
   - Remove the backups that the installer made: `~/.bashrc.backup-*` or `~/.zshrc.backup-*`, and `~/.local/bin/*.backup-*`.
   - When the installer made the startup file and it is empty now, remove it too.
3. **Remove the kit commands in `~/.local/bin`:**
   - The named launcher of each profile and the `pi-core` launcher. Their second line starts with `# tenant-pi`.
   - The `pi` link to a launcher.
   - The links `herdr-role-set`, `herdr-place`, `model-place`, `servr`, `artifactr`, `walkr`, `walkr-compare`, `walkr-feedback`, `agent_mail.py`, `okknow`, `heliumpublic` and `confluence-kit` that point into `<clone>` or into `~/.local/share/tenant-pi`.
   - In the full edition, or after an update from the full edition or an older core: the Claude Code plugins, marketplaces, status line and launchers of the kit. Do steps 1, 3 and 4 of [the removal before the pull](docs/guides/one-time-update-steps.md#before-the-pull), and do not pull. When the clone no longer has their files, use [the table of what stays](docs/guides/one-time-update-steps.md#after-the-update).
4. **Remove the folder `~/.local/share/tenant-pi`.** It holds the links of `profile-bin`, the input store `cross-session-recall`, the command copy of agent-mail and the skill choices of the Configuratr page (`skills-off.json`).
5. **Remove the profile folder `~/.pi/profiles/<name>` of each profile**, then `~/.pi/profiles` and `~/.pi` when they are empty. To keep a profile without the kit, remove `<clone>/packages/tenantext` from the `packages` list of its `settings.json` instead.
6. **Remove the files of the Walkr setup.**
   - In `~/.codex/skills` and `~/.agents/skills`, remove the unchanged files that `.walkr-setup.json` names. Then remove that manifest. Then remove `~/.codex` and `~/.agents` only when they are empty.
   - Remove the Walkr state `~/.human-review`, and the saved Compare and Feedback sessions in `~/.local/.walkr`. When you set `HUMAN_REVIEW_COMPARE_ROOT` and `HUMAN_REVIEW_FEEDBACK_ROOT`, the sessions are in those folders.
   - In the full edition, or after an update from the full edition or an older core, also clean `~/.claude/skills`:
     - Remove the links of the kit. Each one points into a `skills` folder of `<clone>/packages`, directly or through another link. The first row of [the table of what stays](docs/guides/one-time-update-steps.md#after-the-update) has a command that finds both kinds.
     - Remove the Walkr skills there in the same way as above.
     - Then remove `~/.claude` only when it is empty.
7. **Remove the state and the caches:** the state of the herdr skill, `~/.local/state/herdr-skill`, the cache of agent-mail, `~/.cache/agent-mail`, and the cache of the operations footer, `~/.cache/claude-pi-footer`.
8. **Remove the files of servr:** the app build `~/.local/share/tenant-servr`, the settings and the login `~/.config/tenant-servr`, the state `~/.local/state/tenant-servr`, and the stored pages of artifactr, `~/.local/share/tenant-artifactr`.
9. **Remove the settings of the modules that you set up:** `~/.config/okknow` and `~/.config/heliumpublic`. Then remove `~/.config` when it is empty.
10. **Remove the clone `<clone>`.**

The steps keep these on purpose:

- Pi, Node, Python, Git, uv, nvm and Betterleaks, and their `PATH` lines in your startup files. Other programs can use them.
- `~/.pi/core`, the separate settings and sessions of `pi-core`. It can hold a login of your own. Remove it when you used it only with the kit.
- Your memory: the vault `~/.llm-wiki` and the data on your memory servers.
- The tracker entries of agent-mail.
