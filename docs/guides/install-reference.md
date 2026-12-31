# Installer reference

This page describes `install.sh`: its options, what it writes, the commands that it sets up and its screen. To install the kit, follow [the install steps](../../INSTALL.md).

`<clone>` is the folder of the kit repository, for example `~/tenant-pi`. `<profile>` is the folder of one Pi setup, for example `~/.pi/profiles/main`. A launcher is a small program `~/.local/bin/<name>` that starts Pi with the profile `<name>`.

## Options

`./install.sh --help` prints this list.

| Option | What it does |
| --- | --- |
| `--new NAME` | Creates a profile. |
| `--upgrade NAME` | Updates an existing profile. |
| `--shell SHELL` | Sets up the commands for `bash` or `zsh`. `none` leaves all launchers and aliases alone. |
| `--with LIST` | Selects [optional modules](optional-modules.md): names with commas between them, `all` or `none`. |
| `--runtime RUNTIME` | Selects [the Pi program](#the-pi-executable): `pi` or an absolute path. |
| `--tui` or `--plain` | Uses [the screen](#the-screen) or plain questions. |
| `--inventory` | Shows [the state of the profile and the plan](#the-inventory), then exits. |
| `--dry-run` | Shows [the changes](#the-dry-run) before the approval, then exits. |
| `--yes` | Approves the plan, but not [the choices that need their own yes](#what-needs-its-own-yes). |
| `--replace-alias` | Approves the replacement of a conflicting profile command. |
| `--adopt-aws` | Takes over, for the whole run, [your own entries](optional-modules.md#take-over-your-own-aws-entries) of the chosen AWS rows. That section names the exception. |
| `--dummies` | Turns on DUMMIES reports for Pi. |
| `-h`, `--help` | Shows the help. |

Without a terminal, give every choice as an option. A missing choice or a cancellation ends the run before the first write.

## What needs its own yes

`--yes` approves the displayed changes. It does not approve these choices:

| Choice | Its own yes |
| --- | --- |
| Replace a conflicting profile command | `--replace-alias`, or yes to the question |
| Turn on DUMMIES reports | `--dummies`, or yes to the question |

Desktop control is different. The name of the module in `--with` approves it:

- On Linux, `--with computer-use` and `--with all` approve desktop control.
- On macOS, only the name `computer-use-macos` approves it.
- When you select one of these modules in a terminal, the script asks before the first write. A no stops the script.

DUMMIES reports are compact reports for a junior developer. A coordinator session, the agent session that talks to you and directs other agents, ends its replies with one. Routine steps can share one. `next-prompt` drafts the next action. The question comes after the module question or after [the screen](#the-screen). With `--with`, the script does not ask: add `--dummies` only if you want these reports. A no changes nothing. See [DUMMIES](dummies.md).

## What the script writes

- **Templates.** It writes the templates of `config/` that the profile does not have. The settings template names `<clone>/packages/tenantext` as a local package and the question extension. It sets `"theme": "dark"`, the built-in Pi theme with the reply colors of the kit: amber headings and violet inline code. The models template has no provider.
- **The question package.** The script installs it, so Pi does not install it on the first start.
- **Modules.** The npm modules get the versions in `config/manifest.json`. [The page of each module](modules.md) says what it adds. The installer never upgrades Pi itself.
- **Prompts.** It links the commands of the herdr skill into `<profile>/prompts`: `/handoff_coordinator`, `/spawn_agent` and `/free-review`, each also as `/tenantext:<command>`. Pi loads one prompt for each real file, so the `tenantext:` link points to the same command in `packages/tenantext/shared/commands`. The installer replaces a link into the clone and keeps each other file or link. See [the commands of the herdr skill](../herdr-setup.md#the-commands-of-the-herdr-skill).
- **Herdr.** With the `herdr` command on `PATH`, it runs `herdr integration install pi` for the profile. Herdr writes its Pi reporter to `<profile>/extensions/herdr-agent-state.ts`. The reporter gives the watch of a Pi pane the reply text. Without `herdr`, the script prints one `herdr:` line and skips the step. A failed step prints a `herdr:` warning, and the install still exits 0. See [the Herdr Pi integration](../herdr-setup.md#the-herdr-pi-integration).
- **Commands.** With Bash or Zsh, it writes the launcher and the aliases of [the commands](#the-commands).

The script refuses the live profile `~/.pi/agent`, the default folder of Pi, and each folder inside the clone.

## What an upgrade keeps

An upgrade keeps the folder with its logins, sessions, memory, models and unrelated settings.

- It corrects a missing or moved `tenantext` package entry only after it shows the exact JSON and you approve it. It makes a backup first.
- Filters on existing package entries stay. For filters when a package name changes, see [the macOS desktop replacement](one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package).
- It adds `"theme": "dark"` when the settings have no `theme` key. Your own `theme` stays. When it is not `dark`, the plan says so in one `theme:` line.
- It converts an installed MCP adapter to [native MCP](mcp-codemode.md). Follow [Review the servers first](leave-the-mcp-adapter.md#review-the-servers-first) before the upgrade.

## The commands

With Bash or Zsh, the last successful launcher setup selects the default profile. For example, after `--new main --shell bash`:

| Command | What it starts |
| --- | --- |
| `pi` or `main` | The named profile in `~/.pi/profiles/main`. |
| `pi-core` | The same Pi program with separate settings and sessions in `~/.pi/core`. |

- Both commands clear the inherited session folder. Pi still accepts explicit `--agent-dir` and `--session-dir` options.
- The installer copies no credentials.
- `pi-core` does not use `~/.pi/agent` or the profile launcher. It still inherits the shell environment and can load project settings.

### Startup files and PATH

- Bash uses `~/.bashrc`. Zsh uses `${ZDOTDIR:-$HOME}/.zshrc`. With `--shell none`, the installer leaves all launchers and aliases alone.
- The installer puts the blocks of the named alias and of the default commands at the end of the startup file. It backs up the startup file and the launchers only when their contents change.
- After you append startup commands, repeat the setup and open a new shell. Do not reload the file in a running shell: old aliases can stay in effect, or new function definitions can break.
- For programs that do not read aliases, put `~/.local/bin` before the Pi installation on `PATH`. On macOS, follow [the PATH rule](macos.md#the-path-rule).
- The installer does not change the global Pi installation.

### The launcher

The link `~/.local/bin/pi` selects `~/.local/bin/<name>`. A newly generated launcher records the runtime choice and the path of the Pi program. It forwards arguments and stores no credentials.

For child processes, the launcher puts a folder with only `pi` and `pi-core` before the runtime folder on `PATH`. Nested `pi` commands then stay on the default profile, and the choice of Node does not change.

Only the first argument can be a launcher option:

- `pi --help` or `<name> -h` prints the profile, the kit and the runtime before the Pi help.
- `<name> --setup` runs `install.sh --upgrade <name>` with the remaining arguments. It uses the installed shell again unless you give `--shell`. Before you run it, check [the conditions of an upgrade](optional-modules.md#before-an-upgrade).

`<name>` and `pi-core` start Pi through `credsync` when this computer has it. See [start agents with the secrets of a project](project-secrets.md).

### The Pi executable

`--runtime pi|<absolute path>` selects the Pi program.

- The choice `pi` searches `PATH` and skips the launchers of the kit. If that search finds only a kit launcher, the installer checks the program that the launcher records.
- An upgrade uses the choice in the named launcher again.
- A profile has no recorded choice when it has no launcher of the kit, for example after `--shell none` or with a launcher of your own. An upgrade without `--runtime` then takes `pi` from `PATH`, which can be another Pi than the one that the profile runs. Give `--runtime <absolute path>` on each upgrade of such a profile.
- Upgrade the profile after you move Pi or Node.

Before an upgrade with the old MCP adapter, follow [Review the servers first](leave-the-mcp-adapter.md#review-the-servers-first). Keep each AWS row selected that you want to keep, because the upgrade turns off the others. To pin a Pi outside `PATH`, give the absolute path of Pi itself. For example, for the profile `main`:

```sh
./install.sh --upgrade main --runtime /absolute/path/to/pi
```

### Conflicts

- The named profile and `~/.pi/core` must use separate folders, and neither can contain the other. The installer and the command setup refuse shared folders or a shared `settings.json`, even through links. This check also applies to `--shell none`.
- The installer reserves `pi` and `pi-core` for the shell setup. It refuses unrelated files, and direct alias or function definitions for these commands in the selected startup file. It does not load or inspect files that the startup file sources. When the shell loads the blocks of the kit, existing aliases and functions take precedence over the kit aliases.
- Only the named profile can override an existing definition. Use `--replace-alias` or answer yes to the conflict question. Upgrades keep this approval in the block of the named alias. If the startup file defines the name directly, changes outside the two blocks need a new approval. The installer still checks for conflicting files and commands on `PATH`.

### Keep a launcher of your own

This command previews only the default commands. Use the name of your profile in place of `main`, and the absolute path of the Pi program itself:

```sh
python3 scripts/kit_commands.py --name main --shell bash --runtime /absolute/path/to/pi
```

Add `--apply` to write the links, the `pi-core` launcher and the block of the default aliases. The command does not install the profile again or change its launcher, so any `PATH` changes inside a custom or older launcher stay too. Child processes of that launcher can still find another Pi first.

## The screen

In a terminal, `install.sh` shows one screen (`--tui`) in place of the module question and the runtime question. Without `--new` or `--upgrade`, a first screen lists the profiles in `~/.pi/profiles` for an upgrade and has one row for a new name.

- The left pane lists each part of the kit by group, with its state in the profile and the plan of this run.
- The right pane describes the selected row: the effect when the row is on and when it is off, what the row does, what it needs, and the files that show its state.
- The top line shows the runtime, its installed version and the version that the kit was tested with (`pin`).

The selected row has reverse video. This example shows the first view of a new test profile, with `ops-footer` turned off in its settings file:

```text
 tenant-pi kit: resources of profile demo        runtime pi 1.12.0, pin 1.12.0
┌─ Resources ────────────────────────────────┐┌─ Details ──────────────────────┐
│     Resource             Inst Act Plan     ││ Pi coding agent                │
│─ Core & model defaults ────────────────────││ Name  core                     │
│ (x) core                 yes  on  =keep    ││ Plan  =keep                    │
│ ( ) model-routing        yes  off  off     ││ On    Pi sends your            │
│─ Tenantext extensions ─────────────────────││       conversation to the      │
│ (x) tenantext            yes  on  =keep    ││       model provider with your │
│ (x) codex-accounts       yes  on  =keep    ││       login or key, and a      │
│ (x) context-window       yes  on  =keep    ││       request can cost money.  │
│ (x) context-meter        yes  on  =keep    ││       Pi writes sessions and   │
│ ( ) ops-footer           yes  off  off     ││       logins into the profile  │
│ (x) copilot-usage        yes  on  =keep    ││       and can download a       │
│ (x) google-ultra-usage   yes  on  =keep    ││       missing search tool. The │
│ (x) anthropic-usage      yes  on  =keep    ││       installer does not       │
│ (x) doctor               yes  on  =keep    ││       install Pi; install it   │
│ (x) resources            yes  on  =keep    ││       at the pin first.        │
│ (x) command-rules        yes  on  =keep    ││ Off   No Pi session starts     │
│ (x) settled-compact      yes  on  =keep    ││       with this profile. Core  │
│ (x) report-colors        yes  on  =keep    ││       cannot be turned off.    │
│ (x) hide-huggingface     yes  on  =keep    ││ State installed, active        │
└──────────────────────────────────────────v─┘└─────────────────── d more 1/2 ─┘
 +install 3  ^upgrade 1  =keep 23  -remove 0  off 31
 Up/Dn move  Space toggle  a all  n none  ? help  Enter plan  q abort
```

### Columns and marks

| Column | Values |
| --- | --- |
| `Inst` (installed) | `yes`, `part` (partly installed) or `no` |
| `Act` (active) | `on`, `off` or `-` (no switch) |
| `Plan` | `+install`, `^upgrade`, `=keep`, `-remove` or `off` (the run leaves the item absent or off) |

| Mark | Meaning |
| --- | --- |
| `[x]` | On |
| `[ ]` | Off |
| `[?]` | On, and waits for your consent |
| `[!]` | Needs another platform and stays off |
| `(x)` and `( )` | Set by the installer, not a choice of this run |

Colors repeat the marks. With `NO_COLOR` set, or on a terminal without color, the marks and bold, dim and underlined text remain.

### Keys

| Key | What it does |
| --- | --- |
| Up, Down | Move one row. |
| PgUp, PgDn | Move one page. |
| Space | Turn a module on or off. |
| `a` | Turn on each module, except a module that needs your consent or another platform. |
| `n` | Turn off each module. |
| `r` | Switch the runtime. The screen reads the state of the profile again for that runtime, and the state and the plan of each row change. Your module selection stays. |
| `d` | Show the next page of the details. The mark `d more 1/2` in the border of the right pane says that there is one. |
| `?` | Show the help with the installed version and the pin of Pi, Node and Python. |
| `p`, Enter | Show the plan as a table: the modules to install, upgrade, keep and remove, and the runtime. Up and Down scroll a long table, and a mark such as `rows 1-17 of 20` shows the position. Enter there confirms the plan. |
| `q`, Ctrl-C | Abort. The script writes nothing. |

An upgrade keeps the runtime that its launcher records, so the screen offers no other runtime for a profile with a launcher. To switch, check [the conditions of an upgrade](optional-modules.md#before-an-upgrade), then run the upgrade with `--runtime`.

### How the plan is made

- The plan comes from `scripts/kit_inventory.py` with the selection of the screen, as in the dry run. The descriptions come from `config/catalog.json`. The plan includes each part that a module brings, for example `artifactr` and `servr-prompt` with `servr`.
- The screen asks for the plan when you stop for a moment after a change, and before it shows the plan table. When the planner fails, the screen shows its error. Enter in the plan table then asks it again instead of a confirmation.
- A row starts on only when the item is active in the profile (`Act` is `on`). The plan never turns a row on. An installed item with its own switch off starts off, also when its plan is `^upgrade`. The run then repairs the item and leaves its switch off. In the example, `ops-footer` is installed with its switch off, so its mark is `( )` and its plan is `off`.
- An upgrade keeps installed modules that you turn off, except for AWS rows. An AWS row that the kit installed and that you turn off shows `-remove`: the run takes out only the entries that the kit wrote, and the AWS clone stays. To remove another module, see [after the install](../../POST_INSTALL.md#add-or-remove-an-optional-module).
- An AWS plugin row needs `aws-core`. Space on the row turns `aws-core` on too, and Space on `aws-core` turns the plugin rows off.
- When the profile uses packages from another clone, each Tenantext row shows `^upgrade`. The installer moves the package entries to this clone. It keeps command links that point outside this clone if their targets exist. This rule applies to `okknow`, `servr`, `artifactr`, `commandr`, `heliumpublic` and `confluence-kit`. The dry run shows these links as `skipped`.

### Questions after the screen

- **Consent.** A module with `consent` in its `needs` in `config/catalog.json` turns to `[?]` on Space, not to `[x]`. After the screen, the script asks for that consent before the first write. `computer-use` and `computer-use-macos` get the desktop control question. The other modules with `[?]` get one question together. A no cancels the run. A module that is on at the start shows `[x]` and gets no new consent question, except the desktop control question.
- **DUMMIES.** This is not a choice on the screen. Its mark is on only when the profile has the autostart block and the switch is on for Pi. All your profiles share the switch, so a profile without the block shows off.
  - With `--dummies`, the plan of the row shows that the run turns DUMMIES on or keeps it on. The mark does not change.
  - Without `--dummies`, the DUMMIES question follows the screen. When DUMMIES is on in the profile already, the script prints one `DUMMIES:` line in place of the question and keeps it on.

Then the run goes on with your selection as if you had given it in `--with`.

### When the script asks questions instead

- `--plain` keeps the questions. `--yes`, `--with` or no terminal skip the screen, also with `--tui`.
- Without `scripts/kit_inventory.py` or `config/catalog.json`, the script prints one `tui:` line and asks the questions.
- When the inventory fails, or the screen stops with an error, the script prints the error and one `tui:` line. Then it asks the questions. An unknown terminal type and an unexpected error in the screen take this path.
- On a terminal smaller than 80x24, the screen asks you to make the terminal larger, or to press `q` to abort.

## The inventory

`--inventory` shows each part of the kit for one profile, then exits 0. It asks nothing about your choices and writes no file in the profile or in your home. The version check of Pi makes an empty temporary folder and removes it. For example, for the profile `main`:

```sh
./install.sh --inventory --upgrade main
```

The table has one box for each group of `config/catalog.json`. A row shows whether the item is installed, whether it is active in the profile, the installed version against the kit pin, and the plan of a run. The About column shows the start of the description. `config/catalog.json` has the full text and the effects of on and off. The last box counts the plan.

- `●` means yes, `◐` partial, `○` no and `–` not applicable or unknown.
- Keep means that the item is on and the run leaves it. Skip means that the run leaves the item absent or off. Upgrade means that the run repairs or updates the item. An item that is off stays off, so an upgrade row can show active `○`.
- Without `--with`, the plan keeps the optional modules that the profile has now.
- Without `--shell`, the plan leaves the launcher and the shell block. A run asks for the shell and writes a launcher again that misses a line of this installer.
- Without `--runtime`, the runtime is the one of the launcher, else `pi`.
- To see the plan of other choices, add `--with`, `--shell`, `--dummies`, `--adopt-aws` or `--runtime`.
- For [the macOS replacement](one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package), the inventory shows unknown when it cannot verify the package or extension path. With a verified path, it treats an unclear legacy filter as off.
- The table has color only in a terminal, and `NO_COLOR` turns the color off.

For JSON, run `python3 scripts/kit_inventory.py --kit <clone> --profile <profile>`. The top of the script describes the JSON form.

## The dry run

`--dry-run` asks the choice questions of a normal run and prints the proposed changes and the plan table of your choices. It exits 0 before the conflict question, the approval and the first write. For example, for the profile `main`:

```sh
./install.sh --upgrade main --shell bash --dry-run
./install.sh --upgrade main --shell bash --with wiki,mcp-codemode --dry-run
```

- The questions are the screen or the module question, the consent questions and the DUMMIES question. After the screen, the plan table shows the selection of the screen.
- The setup wizard of okknow comes after the first write, so a dry run does not ask its questions. It says when the wizard asks for the origin.

The inventory and the dry run work without a terminal when the options give each choice.
