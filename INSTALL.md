# Install the kit

These steps install the kit into one Pi profile. A profile is a folder of your own that holds the settings, logins and sessions of Pi. At the end, you start Pi and a model answers.

1. [Install Git, Python and Node](#prerequisites).
2. [Clone the kit](#clone).
3. [Install Pi](#install-pi) at the tested version.
4. [Run `install.sh`](#run-installsh) and choose a profile, a shell and modules.
5. [Start Pi](#first-start), log in and select a model.

Linux is the first target. macOS is not qualified: on a Mac with Apple silicon, follow the [macOS adaptation](docs/guides/macos.md) beside this page. An agent that installs the kit for a user also reads the [question list](skills/tenant-pi-install/SKILL.md).

This page uses two short names:

- `<clone>` is the folder of the kit repository, for example `~/tenant-pi`.
- `<profile>` is the full path of your profile folder, for example `~/.pi/profiles/main`. Pi reads it from the variable `PI_CODING_AGENT_DIR`.

The kit never writes into `~/.pi/agent`, the default folder of Pi.

## Prerequisites

You need Git in any current version, Python 3.11 or later, and Node 24. Python runs the checks of the kit. Pi follows in a later step. After the clone, `runtime` in `config/manifest.json` shows the exact versions: `pythonRange`, `nodeRange`, the tested Pi version `piVersion` and the accepted range `piAcceptedRange`.

To see what you have, run:

```sh
git --version
python3 --version
node --version
```

The three versions must fit the first sentence of this section. When they do, go to [the clone](#clone). On Debian 12, do the steps below. On another Linux, install what is missing with the tools of your system.

### Debian 12

1. On a clean system, run these commands as root:

   ```sh
   apt-get update
   apt-get install git python3 curl ca-certificates xz-utils
   ```

2. Go on as your regular user. Debian 12 does not include Node 24 in its default repositories. One option is Node Version Manager (`nvm`): follow the Bash installation instructions from [the `nvm-sh/nvm` project](https://github.com/nvm-sh/nvm).
3. Open a new Bash shell and run:

   ```sh
   nvm install 24
   node --version
   ```

   Check that the version starts with `v24.`.

## Clone

1. Choose the edition. The core edition is the kit for Pi alone. [Editions](README.md#editions) says what each one holds.
2. Choose a folder where the clone can stay. Pi loads the folder `packages/tenantext` of the clone as a local package and makes no copy. The profile names that folder, so do not move the clone later.
3. Clone the core edition from its repository `tenant-pi-core`. `<account>` is the GitHub account that publishes the kit. It stands before the name of the repository in the address of the GitHub page of the kit:

   ```sh
   git clone https://github.com/<account>/tenant-pi-core.git ~/tenant-pi
   cd ~/tenant-pi
   ```

Run all later commands of this page in the clone.

## Install Pi

1. Choose where Pi goes.

   Warning: a global install can replace a Pi that your profiles use. Keep its folder separate from `~/.local/bin`.

   - **You have no Pi yet:** use the command of step 2 as it is.
   - **You keep an existing Pi, or you cannot write to the global npm folder:** make a separate install. Put `--prefix "$HOME/.npm-tenant-pi"` **before** the `--` in the command. The folder must not hold a Pi yet, because the install replaces it. When it holds one, choose another name.
   - **You update Pi:** quit your Pi sessions first, and use the prefix of your install again, or none when you used none.

2. Install the tested version:

   ```sh
   pin="$(python3 -c 'import json; print(json.load(open("config/manifest.json"))["runtime"]["piVersion"])')" && \
     npm install --global -- @earendil-works/pi-coding-agent@"${pin:?}"
   ```

   `npm warn deprecated` and `npm warn install-scripts` lines are expected output, not a failure.

3. At a first install with a prefix, run `export PATH="$HOME/.npm-tenant-pi/bin:$PATH"`, with your prefix. In this shell, `pi` is then the new install. Keep this line in your shell startup file, after the line that selects Node. An update does not change `PATH`.
4. Check the versions:

   ```sh
   python3 scripts/check_runtime.py
   ```

   The script compares the installed Pi, Node and Python with the manifest. It does not open a live profile. Each of the three must show the status `match`. For another status, see [the fix for each status](docs/guides/troubleshooting.md#check_runtimepy-reports-mismatch-or-missing).

## Run install.sh

If you upgrade a profile that still has the old MCP adapter, first follow [Review the servers first](docs/guides/leave-the-mcp-adapter.md#review-the-servers-first). A new profile needs no review.

1. In a terminal, run the script in the clone:

   ```sh
   ./install.sh
   ```

2. Type a name for a new profile, for example `main`. The script makes the folder `~/.pi/profiles/<name>`, and the command that starts the profile gets the same name. To upgrade, choose an existing profile. An inherited `PI_CODING_AGENT_DIR` is only a suggestion.
3. Choose the shell: Bash, Zsh or none. With Bash or Zsh, you get the commands of [the default commands](#default-commands). With none, the script leaves your shell alone.
4. Choose the [optional modules](#optional-modules) on [one screen](#choose-on-one-screen). You can select none now and add a module later.
5. Answer the questions that follow the screen. The script asks for your yes to a module that needs consent, such as desktop control. It also asks about DUMMIES: with these reports, a coordinator session ends its replies with a compact report for a junior developer. Routine steps can share one. A no changes nothing. See [DUMMIES](docs/guides/dummies.md).
6. Read the proposed changes and approve them. The script writes nothing before this approval. A missing choice or a cancellation ends the run.

The run is complete when the last line is `Complete: <name>`. Without that line, a step failed. See [when a step fails](#when-a-step-fails).

To see the changes of your choices without a write, run `./install.sh --dry-run`. The [installer reference](docs/guides/install-reference.md) has the details of [the dry run](docs/guides/install-reference.md#the-dry-run) and [the inventory](docs/guides/install-reference.md#the-inventory).

### Choose on one screen

The screen lists each part of the kit. The right side says what the selected row does, what it needs, and what changes when it is on or off.

| Key | What it does |
| --- | --- |
| Up, Down | Move one row. |
| Space | Turn a module on or off. |
| `n` | Turn off each module. |
| `?` | Show the help with all keys and marks. |
| Enter | Show the plan. Enter there confirms it. |
| `q` | Abort. The script writes nothing. |

The installer sets the rows with round brackets, such as `(x)`, itself. A row with `[x]` is on, and a row with `[ ]` is off. A row with `[?]` is on and waits for your consent: the script asks for it after the screen. An upgrade shows the same screen, and an installed module that you turn off stays installed, except an AWS row. [The screen](docs/guides/install-reference.md#the-screen) describes each column, mark and key.

### Optional modules

A module adds one function, for example a memory, a local web server or desktop control. Read what a module gives and needs in [the module guide](docs/guides/modules.md) before you select it: some need a program, an account or a server of yours, and some send data to one.

Select modules on the screen or name them in `--with`. `--with none` selects none. To add a module to a profile that exists, run an upgrade.

Warning: an upgrade turns off each AWS row, a module of the Agent Toolkit for AWS, that you leave out. Name the rows that you want to keep.

- When the profile still has the old MCP adapter, first follow [Review the servers first](docs/guides/leave-the-mcp-adapter.md#review-the-servers-first).
- With Bash or Zsh, the run makes its profile the default for `pi`.
- A profile without a kit launcher also needs `--runtime <full path of pi>` ([The Pi executable](docs/guides/install-reference.md#the-pi-executable)).

For example, to add two modules to the profile `main`:

```sh
./install.sh --upgrade main --with servr,walkr
```

The other installed modules stay when you leave them out. To remove one, see [after the install](POST_INSTALL.md#add-or-remove-an-optional-module). For an AWS row, [turn the row off](docs/guides/aws-agent-toolkit.md#turn-a-row-off-or-move-the-pin).

### Modules with pi install

`install.sh` does not offer the modules `openviking` and `agentcore`. For them, follow [Add a module with `pi install`](docs/guides/pi-install-modules.md). That page also has the `pi install` lines of `hermes`, `wiki` and `computer-use`.

### Install without questions

Without a terminal, give every choice as an option. `./install.sh --help` shows all options, and [the options](docs/guides/install-reference.md#options) explains them. With `--yes`, the run asks for no approval of the changes. The name `computer-use` in `--with` is also your yes to desktop control. Some choices, such as DUMMIES, need [their own yes](docs/guides/install-reference.md#what-needs-its-own-yes). This example makes the profile `main` for Bash with desktop control on Linux as its only module:

```sh
./install.sh --new main --shell bash --with computer-use --yes
```

### Default commands

With Bash or Zsh, the script sets up these commands. This is the result for a new profile `main`:

| Command | What it starts |
| --- | --- |
| `pi` or `main` | Your profile in `~/.pi/profiles/main`. It is the default profile, the last one that you set up. |
| `pi-core` | The same Pi program with separate settings and sessions in `~/.pi/core`. |

[The commands](docs/guides/install-reference.md#the-commands) has the facts about startup files, `PATH`, another Pi program and conflicts.

## First start

1. With Bash or Zsh, open a new shell, which loads the commands. Do the next steps in this one shell.
2. For a gateway or a model server of your own, [connect the provider](#connect-a-provider) now. Pi reads the gateway variables from the shell that starts it. For a login with an account, go on with step 3.
3. When Pi starts, the meters send the login tokens that they find, also outside of Pi, to their providers, unless you [switch them off](docs/guides/core-components.md#meters-and-logins) first.

   Start Pi. After `--shell none`, [start without a launcher](#start-without-a-launcher), because `pi` can open another profile. With Bash or Zsh, type `pi` for the profile that you set up last, or the name of another profile. `"$HOME/.local/bin/<name>"` starts a profile from each shell.
4. For an account, log in with `/login` in Pi. Pi stores the login in `<profile>/auth.json`. The kit writes no credential.
5. Select a model with `/model`.
6. Send a prompt. The install is complete when Pi starts without an extension error and the chosen model replies.

Pi can download the search tools `fd` and `ripgrep` (`rg`) into `<profile>/bin/` when they are not on `PATH`. You do nothing for that.

### Start without a launcher

Use the absolute path of the Pi program, and name your profile folder. For an install with the prefix of [Install Pi](#install-pi), the path is `$HOME/.npm-tenant-pi/bin/pi`. A plain `pi` can open another profile or `~/.pi/agent`.

```sh
env -u PI_CODING_AGENT_SESSION_DIR PI_CODING_AGENT_DIR="$HOME/.pi/profiles/main" /absolute/path/to/pi
```

`env -u PI_CODING_AGENT_SESSION_DIR` keeps the sessions in `<profile>/sessions`. Without it, an inherited `PI_CODING_AGENT_SESSION_DIR` moves the sessions of each profile.

### Connect a provider

- **A login with an account.** `/login` in Pi is enough. [The provider guide](docs/guides/providers.md) describes GitHub Copilot, Google AI Ultra and Codex.
- **A direct provider**, such as llama-swap or vLLM. Add it to `<profile>/models.json`. See [the provider guide](docs/guides/providers.md).
- **The Tenantext gateway.** Export `TENANTEXT_LITELLM_BASE_URL` and `TENANTEXT_LITELLM_API_KEY` in the shell that starts Pi. The base URL usually ends in `/v1`. With these variables, `codex-accounts` registers only the Codex routes of `litellm-codex`. See `packages/tenantext/docs/codex-routing.md`.
- **A non-Codex model of the gateway.** [Register a provider](docs/guides/models-json.md#the-registration-file) in `<profile>/models.json`. Set `api` to `openai-completions` and `baseUrl` to the base URL of the gateway. Use `"apiKey": "$TENANTEXT_LITELLM_API_KEY"` and the exact model alias as the model `id`.

A non-interactive SSH command, a browser terminal, a desktop launcher or a service does not always read your startup file. On macOS, [the PATH rule](docs/guides/macos.md#the-path-rule) covers SSH commands. This command checks a key in the shell that starts Pi and does not print it:

```sh
test -n "${TENANTEXT_LITELLM_API_KEY:-}" && echo set || echo unset
```

### Check a reply from a script

With `-p --mode json`, exit status 0 does not prove that the model replied. For example, run this with your start command of [the first start](#first-start) in place of `pi`:

```sh
pi -p --mode json 'What is 17 plus 26? Reply with the number only.'
```

Find the last `message_end` event with `message.role` set to `assistant`. Check that `message.stopReason` is `stop` and that the text in `message.content` is `43`. A `stopReason` of `error` means that the request failed.

## When a step fails

1. Read the last message of the command. `install.sh` prints the reason in a line that starts with `install:`.
2. Find that message in [troubleshooting](docs/guides/troubleshooting.md), and do what the entry says. When it is not there, follow [the last section](docs/guides/troubleshooting.md#when-nothing-here-fits).
3. Run the step again. For a profile that exists now, choose the upgrade in `install.sh`.

Do not delete the profile because of a failure.

## Updates

To update later, start at [Before the pull](UPDATE.md#before-the-pull). That page includes the pull and everything after it. [POST_INSTALL.md](POST_INSTALL.md) has the other changes after the install.

## Sections that moved

Older versions of the kit link to these headings on this page.

### What the script writes

Read [what the script writes](docs/guides/install-reference.md#what-the-script-writes) in the installer reference.

### Other sections

| Section | New place |
| --- | --- |
| <a id="what-needs-its-own-yes"></a>What needs its own yes | [What needs its own yes](docs/guides/install-reference.md#what-needs-its-own-yes) |
| <a id="startup-files-and-path"></a>Startup files and PATH | [Startup files and PATH](docs/guides/install-reference.md#startup-files-and-path) |
| <a id="the-launcher"></a>The launcher | [The launcher](docs/guides/install-reference.md#the-launcher) |
| <a id="the-pi-executable"></a>The Pi executable | [The Pi executable](docs/guides/install-reference.md#the-pi-executable) |
| <a id="conflicts"></a>Conflicts | [Conflicts](docs/guides/install-reference.md#conflicts) |
| <a id="keep-a-launcher-of-your-own"></a>Keep a launcher of your own | [Keep a launcher of your own](docs/guides/install-reference.md#keep-a-launcher-of-your-own) |
| <a id="how-the-plan-is-made"></a>How the plan is made | [How the plan is made](docs/guides/install-reference.md#how-the-plan-is-made) |
| <a id="questions-after-the-screen"></a>Questions after the screen | [Questions after the screen](docs/guides/install-reference.md#questions-after-the-screen) |
| <a id="when-the-script-asks-questions-instead"></a>When the script asks questions instead | [When the script asks questions instead](docs/guides/install-reference.md#when-the-script-asks-questions-instead) |
| <a id="see-the-state-and-the-plan-first"></a>See the state and the plan first | [The inventory](docs/guides/install-reference.md#the-inventory) and [the dry run](docs/guides/install-reference.md#the-dry-run) |
| <a id="memory"></a><a id="hermes"></a><a id="wiki"></a><a id="memory-1"></a><a id="memory-search"></a>Memory: `hermes`, `wiki`, `memory`, `memory-search` | [Memory modules](docs/guides/modules.md#memory-modules) |
| <a id="desktop-and-browser"></a><a id="computer-use"></a><a id="computer-use-macos"></a><a id="heliumpublic"></a>Desktop and browser: `computer-use`, `computer-use-macos`, `heliumpublic` | [Desktop and browser](docs/guides/modules.md#desktop-and-browser) |
| <a id="pages-on-the-local-server"></a><a id="servr"></a><a id="walkr"></a>Pages on the local server: `servr`, `walkr` | [Pages on the local server](docs/guides/modules.md#pages-on-the-local-server) |
| <a id="tools-and-services"></a><a id="mcp-codemode"></a><a id="okknow"></a><a id="confluence"></a><a id="agent-mail"></a><a id="commandr"></a><a id="the-aws-rows"></a>Tools and services: `mcp-codemode`, `okknow`, `confluence`, `agent-mail`, `commandr` and the AWS rows | [Tools and services](docs/guides/modules.md#tools-and-services) |
