# Privacy guide

The kit keeps the configuration of one Pi profile apart from another. It does not isolate the profiles from each other: any process of your OS user can read every profile.

- To see what separates profiles, read [separation is not isolation](#configuration-separation-is-not-isolation).
- To see what the installer reads, writes and sends, read [what the kit does and does not do](#what-the-kit-does-and-does-not-do).
- To see what one component reads, sends and stores, find it in [the component list](#component-reads-requests-and-writes).

The core install loads `copilot-usage`, `google-ultra-usage`, `anthropic-usage` and `doctor`. They read logins, and they send token requests. They need the user's agreement: without it, switch them off with `/resources`.

## Configuration separation is not isolation

| | Configuration separation | OS or remote-account isolation |
| --- | --- | --- |
| What it is | Each profile has its own directory. `PI_CODING_AGENT_DIR` selects it for one Pi process. | A separate OS user, container, virtual machine or remote account. The OS or the service enforces the boundary. |
| What the kit gives | Yes. `install.sh` creates a new profile directory with mode `0700`, and the template files with mode `0600`. | No. The kit creates no user, container, sandbox or account. |
| What it stops | Choices of one profile leaking into the `settings.json` of another. An accidental write into the live profile by the kit. | A process of one profile reading the files of another. |
| What it does not stop | Any process of the same OS user can read every profile and HOME. | Depends on the isolation that you choose. |

Every profile of one OS user shares these things:

- `HOME` and every file under it, for example `~/.llm-wiki/` of the wiki module and `~/.copilot` that `copilot-usage` reads.
- The environment of the launching shell, for example `TENANTEXT_LITELLM_API_KEY`.
- The working directory and its project files. A trusted project `.pi/settings.json` can change Pi settings at launch.
- `$TMPDIR`.
- A remote account. Two profiles that log in to the same provider or the same memory service see the same account data. A peer ID or a profile name is not an account boundary.

For a real boundary, run each profile as a separate OS user, in a container, or in a virtual machine, with separate remote accounts. Not verified: any container or sandbox setup with this kit.

## What each location holds

| Location | Holds | Tracked by Git |
| --- | --- | --- |
| The kit clone | Reviewed source, the manifest, the templates, the in-tree packages. No user value. | Yes |
| `.local/` in the clone | Optional. The optional local deny list of the scanner. It can hold private state. | No. The Git ignore rule is not a security control. |
| The profile directory of `install.sh` | `settings.json` and `models.json` from the templates. After the first start, Pi adds `auth.json`, `models-store.json`, `sessions/`, `bin/` (only for a tool download), `npm/` for the npm modules, and module state. | No |
| The live profile `~/.pi/agent` | Your existing Pi setup. | `install.sh` refuses it and never writes it. |

### Memory modules

The core install has no memory module. Install one only after you agree to its storage and recall.

- Hermes stores text of the sessions below the profile.
- The wiki stores text in the vault. The extension itself writes there when the agent uses a wiki tool; see [an existing vault](../memory-modules.md#an-existing-vault). [The vault check](../memory-modules.md#the-vault-check) opens no file.

Warning: with `ambientPersonalVault: true`, the package default, the wiki also adds text from the vault to each prompt in each directory. That text goes to the model provider of the session.

## What the kit does and does not do

The setup and runtime check scripts are `install.sh`, `scripts/check_runtime.py` and `scripts/patch_extension_peers.mjs`. None of them:

- starts, stops or configures a service, a timer or a daemon;
- opens a network connection itself or makes a model call. The runtime downloads the modules that `install.sh` installs, through `npm`;
- reads `auth.json`, a session or a memory store;
- copies auth, sessions, memory, queues, keyring state or installed packages between profiles;
- writes, prints or resolves a secret value.

[Some modules are exceptions](#exceptions-of-single-modules).

### What the scripts do after your choice

- **Startup file.** `install.sh` edits one startup file only after the approval, an interactive yes or `--yes`. It backs up the file and writes a named alias block and a shared block for `pi` and `pi-core`. Bash uses `~/.bashrc`; Zsh uses `${ZDOTDIR:-$HOME}/.zshrc`. With `--shell none`, it edits no startup file. No script edits `~/.profile`.
- **`PATH`.** No script changes the path of your shell. The launcher and `pi-core` put `~/.local/share/tenant-pi/profile-bin` and the runtime directory first for child processes. The first directory contains only links to the `pi` and `pi-core` commands in `~/.local/bin`.
- **Commands.** The link `~/.local/bin/pi` selects the named launcher. The wrapper `~/.local/bin/pi-core` runs the executable directly with `~/.pi/core`. It clears inherited session metadata but keeps other environment variables. The installer copies no profile files into this directory. The command-only helper `scripts/kit_commands.py --apply` writes the default commands and their alias block without changing the named launcher.
- **Packages.** After the approval, `install.sh` installs the question module and the optional modules of `--with`. It runs `<runtime> install <spec>` for each npm module, with the profile directory. For the [macOS desktop upgrade](../../UPDATE.md#the-computer-use-version), it also runs `<runtime> remove` for the old package. No script runs `pip`, `git` or a system package manager, except `git` for the AWS rows (below).
- **Runtime.** `install.sh` runs the selected runtime (`pi` or the path of `--runtime`) only for these package changes. `scripts/check_runtime.py` runs `pi --version` with an empty temporary `PI_CODING_AGENT_DIR`. With `--pi` or `--launcher`, the check runs that runtime the same way.
- **Settings.** `install.sh` changes an existing settings file only after an approved proposal, and it backs up the file first. `scripts/patch_extension_peers.mjs` rewrites only the `package.json` files of installed npm modules of the profile; see [host peer overrides](../host-peer-overrides.md).

### Exceptions of single modules

#### macOS desktop

The [macOS desktop module](modules.md#computer-use-on-macos) installs a shared helper outside the profile. Its setup can fetch release files from GitHub if prebuilt files are missing. Pi can request Accessibility and Screen Recording at startup in terminal UI and RPC modes. The installer requests neither grant.

Warning: Setup can replace the entire `pi-computer-use.app` at the selected path.

Warning: The macOS tools can send screenshots, interface text, typed text and browser results to the model provider without per-action confirmation.

The browser tools use local HTTP and WebSockets and can open remote pages. They can run JavaScript in the managed browser even with `browser_use: false`. The reviewed source shows no telemetry sender. Not verified: runtime network traffic, grants, input or screenshots on macOS.

#### AWS rows

With an AWS row (`aws-core`, `aws-agents`, `aws-data-analytics`, `aws-agents-for-devsecops`, `aws-startup-advisor`, `aws-emulator`), `install.sh` runs `git clone` and `git fetch` of the Agent Toolkit for AWS from GitHub when the kit clone is absent or not at the pin.

The server `aws-mcp` runs only in a session. It downloads the proxy with `uvx` and sends tool calls to the AWS MCP endpoint. The calls are unsigned unless `AWS_MCP_PROXY_PROFILES` names a profile. See [Agent Toolkit for AWS](aws-agent-toolkit.md#signing).

#### okknow setup

With `--with okknow`, `install.sh` runs `okknow setup`. The wizard probes the chosen origin once: a GET of `/` and a POST to `/mcp` without credentials.

It sends an MCP `initialize` and `tools/list` with HTTP Basic authentication only after the user answers yes to `Send OPENKNOWLEDGE_USERNAME/PASSWORD to <origin>?`. With `--yes`, it does so only with `--probe-auth`, which `install.sh` does not pass. It sends nothing to another host and writes no credential.

### Files that the installer writes

A run that you approve writes the absent files of the profile directory. With Bash or Zsh, it also writes the launcher, and the default commands and alias blocks above; with `--shell none`, it writes none of these.

| With | It also writes |
| --- | --- |
| `okknow` | The link `~/.local/bin/okknow`, the user config `~/.config/okknow/config.json` (the origin only) and the `okknow` entry (a header command, not a credential) of `<profile>/mcp.json`. Pi stores MCP logins in `<profile>/mcp-auth.json`. |
| `servr` | The links `~/.local/bin/servr` and `~/.local/bin/artifactr`. No configuration. |
| `heliumpublic` | The link `~/.local/bin/heliumpublic`. No configuration. |
| `confluence` | The package entry `packages/confluence` of the profile settings and the link `~/.local/bin/confluence-kit`. It installs no `confluence` command, writes no configuration and sends no request. |
| `agent-mail` | The package entry `packages/agent-mail` of the profile settings, a copy of `agent_mail.py` and of the kit `.gitleaks.toml` in `~/.local/share/tenant-pi/agent-mail/` and the link `~/.local/bin/agent_mail.py`. The install makes no tracker call. |
| An AWS row | The kit clone in `~/.local/share/tenant-pi/git` and the skills entries of the profile settings |
| `aws-core` | The `aws-mcp` entry in `<profile>/mcp.json` (no credential and no profile name) and its record `<profile>/kit-aws.json` |

For the AWS rows, the run removes or replaces a skills entry only when it names the kit clone, and another part only when a kit record names it and the part equals the record.

### Scripts that start other programs

- `scripts/check_runtime.py` starts child processes with the full environment of the caller. It replaces `PI_CODING_AGENT_DIR` for `pi --version`, and it reads `PATH` to find tools. Not verified: the behaviour of an arbitrary executable that the version checks start.
- `scripts/installed_versions.py` sends its own text to `python3` on each SSH host that you name, and writes no file there. It runs `git` and `--version` of the installed programs. It reads the launcher of Pi and the links of the skills, and prints versions, commits, dates and counts.

## Credentials

- No template of the kit has a field for a secret value. In `models.json`, write a key as a `$NAME` reference.
- No credential store is required. Export the name in the launching shell, or read it from a store that you already use. A password manager is one example.
- `TENANTEXT_LITELLM_BASE_URL` is public configuration of the start line. `TENANTEXT_LITELLM_API_KEY` is a secret and never enters a file of the kit.
- Pi native `/login` writes `<profile>/auth.json`. That file belongs to Pi.
- [`tenant-pi account`](../../packages/tenantext/docs/accounts.md) runs separately from setup. It reads local Pi logins. Only `login` needs the network. Pi writes Codex logins in the profile. The command can update profile settings, meter preferences and the Herdr model table.

## Component reads, requests and writes

The kit limits above do not apply to components after launch. The [module table](modules.md) gives their sources and conditions. These facts come from source reading, not runtime checks.

In each entry, "Reads and sends" covers credentials and requests, and "Writes" covers files and other changes. Most state files are below the profile directory `<profile>` or below HOME.

| Group | Components |
| --- | --- |
| [Quota meters and the footer](#quota-meters-and-the-footer) | `copilot-usage`, `google-ultra-usage`, `anthropic-usage`, `context-meter`, `ops-footer` |
| [Checks of the profile](#checks-of-the-profile) | `doctor` |
| [Herdr and coordinators](#herdr-and-coordinators) | `herdr-watch`, notes of typed texts, `commandr`, goal, context limit |
| [Memory and knowledge](#memory-and-knowledge) | `memory`, `memory-search`, `okknow`, `confluence`, `tracker-site` |
| [Skills that read your sessions](#skills-that-read-your-sessions) | `skill-doctor`, `bash-to-skills`, `workflow-from-chats` |
| [Other services](#other-services) | `servr`, `heliumpublic`, `agent-mail`, `loop-on-ci` and `fix-ci` |

### Quota meters and the footer

#### copilot-usage

Reads and sends:

- Reads the Pi login, `COPILOT_GITHUB_TOKEN`, `GH_TOKEN`, `GITHUB_TOKEN`, editor `apps.json` and `hosts.json`, Copilot CLI `config.json`, and `gh auth token`. Reads `COPILOT_HOME`, `GH_HOST`, `XDG_CONFIG_HOME` and Windows `LOCALAPPDATA` for discovery. Reads profile and shared HOME state.
- Sends candidate tokens in GET headers to `https://api.<domain>/copilot_internal/user` until one succeeds. Only an HTTP 401, 403 or 404 answer tries the next token.
- Mode `auto` needs a Copilot provider in Pi. Mode `on` probes regardless. Mode `off` sends nothing.

Writes: refreshes and writes no credential.

#### google-ultra-usage

Reads and sends:

- Each GET to `https://generativelanguage.googleapis.com/v1alpha:getUsagePerUserQuota` sends the access token in the Authorization header. It sends no prompt or conversation.
- Pi sessions with the same `google-ai-ultra` login share a footer request at most once every five minutes. Without a writable cache, this limit applies per session. `/usage` requests a reading on demand.

Writes: Pi can refresh the login under its lock and save it in the profile. The meter saves only times, the remaining percentage and model shares in [a private cache file](../../packages/tenantext/docs/google-ultra-usage.md#requests).

To disable it, set `enabled` to `false` in `<profile>/google-ultra-usage/settings.json` before startup.

#### anthropic-usage

Reads and sends: reads the Pi `anthropic` OAuth login, and profile and shared HOME state. Sends an active token as Bearer authentication in GET requests to `https://api.anthropic.com/api/oauth/usage`. Mode `off` sends nothing.
Between polls, the meter can hold the last token that it tried in memory. It writes no token to a file.

Writes: refreshes and writes no credential.

#### context-meter

Reads and sends:

- With `nextMoveUrl` set, sends at most one POST after each agent run. It holds session counters and the last 300 characters of the last user message, after whitespace normalization.
- Reads the variable named by `nextMoveKeyEnv` for a Bearer header; [the credential reference](../packages.md#decision-server-credential) names the default key.
- An empty URL, disabled decisions, unknown context usage, active requests and failure cooldown prevent calls.

Writes: reads and writes `<profile>/context-meter/settings.json`.

#### ops-footer

Reads and sends:

- **Health.** Sends unauthenticated GET requests to configured health URLs from `OPS_FOOTER_OK_HEALTH_URL`, `OPS_FOOTER_OV_HEALTH_URL` or its settings. Empty URLs disable requests.
- **okknow.** When the `okknow` CLI is present, runs `okknow --json doctor` at most once in 5 minutes. The CLI sends the credentials to its configured origin only, and the footer keeps only the state word.
- **OpenRouter.** The `openrouterUsage` setting defaults to `off` in `tenant-pi-core` and `auto` in `tenant-pi`. When it is `auto` and a key exists (`OPENROUTER_API_KEY`, then the key of the Pi `openrouter` provider through the model registry), sends `GET https://openrouter.ai/api/v1/key` and `GET https://openrouter.ai/api/v1/credits` with that key. It does so at most once in 5 minutes for all Pi sessions of the computer.
- Receives usage readings from other components, not their login files.
- With OpenViking, reads the state file of [the extraction alarm](../../packages/memory-chain/README.md#the-extraction-alarm), when it exists.

Writes:

- `<profile>/ops-footer/settings.json` and `settings.example.jsonc`.
- The shared OpenRouter reading `~/.cache/claude-pi-footer/openrouter-usage.json`: times, a 16-digit SHA-256 prefix of the key, limit, spend, reset interval and time, balance. Never the key.

### Checks of the profile

#### doctor

Reads and sends: reads profile `auth.json`, configured Codex token files and the credential sources of the Copilot and Anthropic meters. Uses their usage endpoints, token headers, authentication fallback and mode conditions. Checks the Google AI Ultra login locally without contacting Google. Reads profile and project settings, plus OpenViking configuration when wiki embeddings are configured.

Writes: `fix` writes extension settings and copies existing files to `.bak`. The shell fix can add the package to `settings.json` and replace package peer entries under `node_modules/@earendil-works` with links. Without `PI_CODING_AGENT_DIR`, the shell form uses the live `~/.pi/agent`.

### Herdr and coordinators

#### herdr-watch row in Pi

Reads: in the terminal interface, Pi reads the [watch records](../../packages/tenantext/docs/herdr-watch.md#the-watch-row) of its own Herdr pane at session start and every 10 seconds. The records contain pane IDs, pane names, times and process IDs. Pi checks each process with signal zero. Drawing the row makes no model request. The coordinator also checks the task ledger. An uncollected outcome can start a model turn with the task key and status.

Writes: Pi removes a record if its process is gone or its age exceeds the timeout by more than 10 minutes.

#### Notes of typed texts

In a coordinator pane of the Herdr app, `duty.py` of the `herdr` skill gets each text that comes in at the prompt and each answer in a question dialog.

Warning: a secret that the owner types goes in clear text into the task ledger.

Reads and sends:

- It leaves out an input that is one message of another agent. In doubt it keeps the whole input, also with text of other agents.
- No request is sent, but an agent that runs `duty.py list` sends the text to its model provider. Each agent pane of the space can run it, also a task pane with another provider.

Writes:

- Up to 4,000 characters of each text go in clear text into the task ledger `spaces/core-<space>/tasks.json` (mode `0600`) in `HERDR_SKILL_STATE_DIR`, else in `herdr-skill` under `XDG_STATE_HOME`, else in `~/.local/state/herdr-skill`. `duty.py sort` without `--text` copies the text into a second row.
- A closed row leaves the file at the first ledger write after 14 days; an open one stays.
- The row of a dialog answer holds the question, the choices that the owner picked, the owner's own text and the note. The row of a cut text also holds its original length and the path of the transcript.
- A text that gets no row leaves a missed note without the text in `missed-words/` beside the ledger: the time, the pane, the cause and the path of the transcript. `duty.py close` removes it.

#### commandr

Reads and sends: `commandr pass` reads the Herdr app question files in `~/.local/state/herdr-app/chat-requests/`, with question, option and permission text. It runs `hc get` for the space of a pane. For each other machine that you configure, it runs a read-only reader through `hc exec`, which brings the question text of that machine here. It reads no credential, makes no model request and sends no answer. `queue`, `status` and `doctor` send nothing.

Writes: of these commands, only `pass` writes: question text, options, permission details and simulated decisions in `~/.local/state/commandr/` (or `COMMANDR_STATE_ROOT`), files with mode `0600`. The text has no time limit: it stays until you [remove it](../../packages/commandr/README.md#remove).

#### commandr dryrun, headstart and record

None of these commands starts by itself, answers a question or sends anything to a pane.

Reads and sends:

- `commandr dryrun` reads the question files of this machine, as `pass` does, and of the machines in `COMMANDR_MACHINES` or in the `settings.json` of its own state folder (`--state`). These can be other machines than those of `pass`. For each question that its rules do not decide, it sends the header, the question, the options with their descriptions and its policy text to the judge server of `GLIDE_BASE_URL`, with the key of `GLIDE_API_KEY`. Without an address or a key it sends nothing.
- `commandr headstart` sends the question, the recommended option and its description to the address of `COMMANDR_HEADSTART_URL`, also with `GLIDE_API_KEY` when it is set. Without an address it sends nothing.
- `commandr dryrun-report` and `commandr record pass` or `loop` read the Claude Code and Pi session files, `dryrun-report` on each machine that the log of the dry run names, and `record` on this machine or on those that you name with `--on`. On this machine these are `~/.claude/projects`, `~/.local/state/claude-accounts/*/projects`, `~/.pi/agent/sessions` and `~/.pi/profiles/*/sessions`. For another machine, a read-only reader runs there through `hc exec` and brings the dialogs with your answers here. They make no model request.
- `commandr record compare` reads only the record. It prints the start of the question and of your answer for each row where the rules would have chosen another option.

The rules keep back a question that holds the form of a key, but they cannot know each secret. Give an address only to a model that may read your questions.

Writes: files with mode `0600` in the state folder of Commandr. The text has no time limit: it stays until you [remove it](../../packages/commandr/README.md#remove).

- `dryrun/` (or the folder of `--state`) holds question text, options, permission details, simulated decisions, and for each judge request a line before it and a line after its reply. These lines hold no question text and no key.
- `headstart.jsonl` holds scores and question ids, with no question text.
- `record/` (or `COMMANDR_RECORD_ROOT`, or its old name `PICOMMANDR_RECORD_ROOT`) holds question text, options, your answers and notes, and the paths of the session files.

#### commandr heavy

Reads: `commandr heavy status` reads the process table of this computer in `/proc`: which of your processes have the lock file open, and the folder, command line, pane ID and CPU use of the holder. It prints them and sends nothing.

Writes: `commandr heavy run` writes one line beside the lock (default `~/.cache/heavy-jobs/heavy.holder`, mode `0600`): the folder, the command with its arguments, the process ID, the pane ID, the start and the limit. It removes the line at the end of the run.

#### commandr watch and fleet

Reads: both run `hc ls` and `hc get` for the live agent panes: address, name, folder, labels, status and the time of the status. The answer of `hc get` also holds the text of an open question; the commands do not use it. They read the session records of Claude Code in `~/.claude/sessions` and `~/.local/state/claude-accounts/*/sessions`, two values of the environment of these processes in `/proc` (the pane ID and the account folder), the token counts at the end of each session file, the quota files in `~/.cache/claude-pi-footer/` and the free disk space. They read no login file.

For each other machine in `watch.machines` of `settings.json`, they send the reader through `hc exec`. It gives back the pane ID, the account slot and the token count of each session, and `df` gives the free space. They send nothing else, and nothing to a model or a provider.

Shows: the names and keys of the spaces, pane addresses, roles, status, accounts, sizes, percentages and times. No question text and no text of a session.

Writes: only `watch` writes, to `watch.json` in the state folder of Commandr (or the file of `--state`), with mode `0600`: the last look at each pane, the sizes, the quota readings, and the address and time of each open question. A pane that ended leaves these parts at the next look. Its address can stay longer: as the last coordinator of a space until the loss of it is told, and in the list of changed coordinators until the next output. The quota readings stay until newer ones replace them. Beside the file, `watch` makes an empty lock file with the suffix `.lock`, also `0600`, which stays. An error of another program is stored and shown only as a short cause and its exit code, never with its text.

#### commandr tell and order-space

Reads: `hc ls`, `hc get` and `hc read` for the pane that gets the text, to find it and to see that its input is empty. For `order-space`, `duty.py newest` of the `herdr` skill reads the duty book and the missed notes of the space, here or through `hc exec` on the machine of that space. It gives only times and counts, never a text. `tell list` reads the record file of each other machine to which a request went, through `hc exec`.

Sends: `hc send` gives the text to one coordinator, also on another machine. That coordinator sends it to its model provider.

Writes: `requests.json` in the state folder of Commandr on the sending machine, with mode `0600`: the text of each request and each space order, its source, its times, the space key, the pane address, the state, and the answer of Commandr. An answer to a request from another machine is in the file of the machine of Commandr. A row leaves the file at the next write after 30 days. A write that was killed can leave a copy `requests.json.tmp.<number>` with the same texts until the next write. Without a later write a row stays until you [remove it](../../packages/commandr/README.md#remove).

#### commandr copy

Reads and sends: `commandr copy run` reads the folders in `copy.folders` of `settings.json` on the machine in `copy.machine`, over SSH with `rsync`. It writes nothing there and sends nothing else. `status` and `restore` use only this computer.

Writes: in the folder of `copy.to`, a private copy (each folder `0700`) of all that these folders hold: texts, records, and also keys, passwords and login files that lie there. Leave a file out with `copy.exclude`. A file that you delete on the other machine stays in the older copies until `keep` newer ones exist. The target has a small file with the name of the machine, the paths of the folders, and the time and cause of the last failure, without a file name. Each copy has one with the same name and paths, the times and the counts, and a list with the name, size and SHA-256 of each file. `restore` writes the same content into the folder that you name. The messages of `rsync` go to the terminal, or to the journal of the service, and can hold file names.

Nothing starts a copy by itself until you turn on the timer.

#### commandr order

Reads and sends: runs `hc ls`, `hc get` and `hc read` for the live agent panes, to find the coordinators and to see that an input is empty. `hc send` gives each coordinator the ID of the order and the path of the file. A coordinator that reads the file sends the text of the open orders to its model provider.

Writes: `add`, `replace` and `end` add lines to `~/.config/herdr-skill/orders.jsonl` (mode `0600`): the text, the scope, the state and the times. The history stays until you delete the file. With `--machine`, and later with `replace`, `end` and `send`, it sends the order and the name of this machine over SSH to `commandr` on each named machine, which writes them to the same file there.

#### commandr export, done and digest

None of these starts by itself. A user service for `export` is in the package as a file, and only you turn it on.

Reads: `commandr export run` reads what `watch` and `fleet` read, except the free disk space, and sends the same reader to the other machines of `watch.machines`. It also reads the store of Commandr: the questions, `watch.json`, the two record files and `settings.json`. It runs `commandr tell list`, which reads `requests.json` here and, for an open request, on the machine to which it went, and `commandr copy status`, which reads only this computer. `commandr done` runs `hc get` for its own pane, to find the space. Nothing goes to a model or a provider.

Writes: `export run` writes six files to `export/` in the state folder of Commandr, the folder with mode `0700` and the files with `0600`, so only your account and the administrator of the computer can read them. They hold names and keys of spaces, names of machines, pane addresses, roles, status, IDs of accounts, sizes, percentages, times, the class and state of each question and request, and the state and size of the last daily copy. They hold no text of a question, a request, an answer or a session, no alias of an account, no path and no error text. Each run replaces them, and the last ones stay.

`commandr done` and `commandr digest add` add your text to `deliverables.jsonl` and `digest.jsonl` in the state folder (mode `0600`), and the next export copies all of these lines. They have no time limit. Put no secret into them. A program that you let read the export folder sees all of this.

#### Coordinators before a handoff

In a terminal of herdr-core, `handoff.py` of the `herdr` skill writes the label `skill.before` on the new coordinator terminal: it holds the session IDs and the paths of the session files of up to 20 earlier coordinators, and each program that can use `hc` on this computer can read it. No request is sent.

#### Goal of the owner

Reads and sends: the text of a `/goal` is in one file per space or session, `~/.local/state/commandr/goals/` (or under `XDG_STATE_HOME`). `space-<space>.json` is the goal of a coordinator space: the text, its state and times, the session and the terminal of its holder. The Pi module `goal` and `handoff.py` of the `herdr` skill read it. It goes into the prompts of the holder, and thus to its model provider.

Writes: `goal` and `handoff.py` write the file (mode `0600`). `handoff.py` prints a goal that stays behind or that another one replaces, in the old pane only. The handoff journal and the report of `--reconcile` hold no goal text.

#### Context limit of a coordinator

Reads and sends: the Pi module `goal` reads `~/.config/herdr-skill/handoff.json`, the context size of the session and the labels of its terminal (`hc get`), for the handoff row and the order. At the limit, it also reads the attempt records of `handoff.py`. No request is sent of its own; its message starts one more model turn.

Writes: one file per session with a token count, `~/.local/state/herdr-skill/handoff-limit/` (mode `0600`), removed at a turn end below the limit.

### Memory and knowledge

#### memory

The memory viewer of the local server.

Reads and sends:

- With no settings file it reads only its synthetic sample data and sends no request.
- With `~/.config/tenant-servr/memory-sources.json` (mode 0600) it reads the private memory that the file names and shows it on the page `/memory/` of the local server, behind its login:
  - an OpenViking key and an OpenKnowledge user name and password from credential files of mode 0600, sent only to the server address of that source;
  - the files of an llm-wiki vault and of hermes-memory;
  - AgentCore memory records through the named sign-in profile of your AWS configuration.
- It reads no credential from an environment variable. Nothing that it reads goes to another computer or into a log line.

Writes: no file, and nothing toward a memory system, with one exception: the review of an AgentCore source with a `review` setting moves one proposed record.

#### memory-search

The Pi tool `memory_find` of `packages/memory-chain`.

Reads and sends:

- Sends the query to the OpenViking server through the tool `openviking_find` of the `openviking` module, and calls `memory_search` of the `hermes` module.
- Reads the personal wiki `~/.llm-wiki/wiki/` as local files. `wiki_recall` of the `wiki` module is the fallback; it can send the query to a remote embedder of the wiki.
- Reads the optional private key file `~/.config/owner-popup/decider.key` (under `XDG_CONFIG_HOME` when it is absolute), then `DECISION_API_KEY`.
- When that file is valid or `DECISION_API_KEY` is set, sends the query and the hit texts (at most 200 characters each, without the hit ids), with the selected key, to a decision model on a loopback address only. See [the decider ranker](../../packages/memory-chain/README.md#the-decider-ranker).

Writes: no file, and it changes no memory text. `memory_search` of Hermes updates its usage counters for the hits.

#### okknow

Reads and sends: reads `OPENKNOWLEDGE_USERNAME` and `OPENKNOWLEDGE_PASSWORD` and sends them as HTTP Basic authentication to the configured origin only: MCP requests to `/mcp` and GET requests to `/api/document`. Refuses another origin, redirects and proxies. `auth-header` prints the header only to a pipe, for the MCP header command.

Writes: `~/.config/okknow/config.json` with `okknow setup`, and a copy of a page under `~/.cache/okknow/backups/` before a replace.

#### confluence

The wrapper `confluence-kit` starts the `confluence` command of confluence-cli, which the user installs. Page text goes into the conversation and so to the model provider.

Reads and sends, the wrapper:

- Reads `TENANT_CONFLUENCE_WRITES`, `CONFLUENCE_CLI_ANALYTICS` and `PATH`. It reads no credential, no config file and no `~/.netrc`, prints no argument and makes no request.
- Passes its whole environment to `confluence`, `CONFLUENCE_API_TOKEN` included, and adds only `CONFLUENCE_READ_ONLY=true` while writes are off and `CONFLUENCE_CLI_ANALYTICS=false` when that variable is unset.

Reads and sends, the command `confluence`:

- Reads `CONFLUENCE_DOMAIN`, `CONFLUENCE_AUTH_TYPE`, `CONFLUENCE_EMAIL`, `CONFLUENCE_API_TOKEN` and the other `CONFLUENCE_*` variables, else its config file `config.json` in `$CONFLUENCE_CONFIG_DIR`, `~/.confluence-cli` or `~/.config/confluence-cli`. For a profile with no token it reads the macOS Keychain, then `~/.netrc` or `$NETRC`.
- Sends the credentials and the requests of the command to the configured Confluence site only. confluence-cli refuses a full URL of `api` to another origin.
- Its usage statistics (`CONFLUENCE_CLI_ANALYTICS`) send nothing: they count each command in a local `stats.json`.

Writes:

- By default the wrapper refuses each command that changes or deletes Confluence data before the start. The wrapper writes no file.
- With `TENANT_CONFLUENCE_WRITES=1`, `confluence` creates, changes and deletes pages, comments, attachments, properties and versions. The skill asks the user before each one.
- `export`, `attachments --download`, `edit -o` and `convert -o` write local files where the caller names them, also over an existing file.

#### tracker-site

Reads and sends:

- Reads `GITEA_TOKEN`, the configured token variable or token file for GET headers to `issues.api` or `TRACKER_ISSUES_API`.
- Publication reads a credential file for Bearer-authenticated HTML POST or PUT requests. Updates also send the receipt edit token; a GET checks the share URL.
- OpenKnowledge detection reads `~/.pi/agent/mcp.json`; the store adapter makes no remote writes.

Writes: the repository brief and, by default, `~/.pi/agent/tracker-state/<repo-slug>/`. Writes publication receipts with edit tokens under `~/.pi/agent/tracker-publications/`. Both defaults are in the live profile, not the profile of `PI_CODING_AGENT_DIR`.

### Skills that read your sessions

#### skill-doctor

Reads and sends:

- By default, reads the sessions of your agents from the OpenViking server that the OpenViking configuration names (`OPENVIKING_*` variables, `~/.openviking/ovcli.conf`, `~/.openviking/ov.conf`; with `OPENVIKING_CREDENTIAL_SOURCE=env` the variables only), and the sessions of your other agent harnesses from their local files.
- Sends GET requests only, with the API key of that configuration in the `Authorization` header and the account and user of that configuration in the identity headers. Uses no proxy and no redirect.
- Reads the local session files of all your agent harnesses instead in these cases: no configured server, a server that does not answer (a connection error, a timeout, HTTP 5xx, a health reply with `healthy: false`), or `--source local`. A refused credential ends the run without a local read.
- Reads the installed skill files, read-only, and runs `git` to find the repositories and their `origin` remote. `--open` starts the default browser on the report file.

Writes: the collected sessions, `report.json` and `report.html` to a new temporary directory from `mktemp -d`, never into a repository. The report holds excerpts of transcripts: share it only on purpose.

#### bash-to-skills

Reads and sends: reads the local session files of Pi (`PI_CODING_AGENT_DIR`, `~/.pi/agent` and each folder of `~/.pi/profiles`), read-only, and the file names of the script folder `~/.local/share/tenant-pi/scripts` (or under `XDG_DATA_HOME`). Sends no request and reads no OpenViking server.

Writes: `report.md` and `report.json` to a new temporary directory, or to the folder of `--out`. The report holds command shapes, counts, folder names and session file paths. A shape leaves out the argument values, a credential-shaped part becomes `<redacted>`, and a shape that names a secret with a value becomes `<line left out: may hold a secret>`.

Warning: the redaction can miss a secret. It does not see a value with no password word before it, for example `mysql -pX` or `curl -u me:X`, or a name and its value apart, for example in a table. Keep the report local.

#### workflow-from-chats

Reads and sends: reads the local session files of Pi (`PI_CODING_AGENT_DIR`, `~/.pi/agent` and each folder of `~/.pi/profiles`), read-only. Its script sends no request. The agent that runs the skill reads the result, the rules and the memories, so they go to its model provider. It opens no session file.

Writes: `words.jsonl` (mode `0600`) to a new private temporary directory. The file holds the full text of what you typed and chose, and session file paths. A credential-shaped part, also of a path, becomes `<redacted>`, and a line that names a password, a token or another secret with a value becomes `<line left out: may hold a secret>`. The file stays until you delete it.

Warning: the redaction can miss a secret, of the same kinds as for `bash-to-skills`.

### Other services

#### servr

The local server and the CLI `artifactr`. The server listens on `127.0.0.1` and answers requests from a loopback address only. Its pages need a login with the admin key; the server reads only the hash of the key.

**The admin key.** `servr start` (with no verifier file) and `servr login rotate` write the new admin key into one password system and read it back. No other command reads a password system.

| Password system | How servr reaches it |
| --- | --- |
| The macOS Keychain | `security` |
| Bitwarden | `bw` with `BW_SESSION` or, if it is blank or unset, the [optional read-only session cache](../../packages/servr/README.md#the-login) while it is younger than 12 hours. `bw` can contact its Bitwarden server. |
| Vault | `vault` with `VAULT_ADDR` and its token. `vault` can contact the server of `VAULT_ADDR`. |
| A file, when you choose it | `~/.config/tenant-servr/admin-key` of mode 0600 |

The key goes to these programs only on standard input. Each program gets only the environment variables of its allow list: `vault` and `security` get no `BW_SESSION`, and `bw` gets no `VAULT_TOKEN`.

**A remote store.** Without the key `remote`, the artifact commands and pages send no request to another computer. With `artifactr setup --remote HOST`:

- An upload sends the file, the title, the file name, the repo name and the picture of `--thumb` to HOST over SSH, after the local scan and only then. `thumb` sends the slug and the picture. `list`, `delete`, `open` and `doctor` send the command and the slugs.
- `ssh` uses the SSH configuration and keys of the user.

**The scan.** The secret scanner of the kit runs on the file before an upload. The upload writes into the local store, or into the store of HOST.

**Thumbnails.** At startup and after changes, servr checks for missing Artifactr thumbnails.

- It can run `server/artifactr_thumbnail.py` with Bubblewrap, system Python and PyQt6, one child at a time.
- For a screenshot of a page, it first runs a Chromium of this computer in its own Bubblewrap sandbox: the script of the page runs there, with no network, user files, store, session, cookies or browser profile, and nothing goes to another computer. The key `artifactrBrowser` with the value `false` turns this browser off.
- To the isolated child, only document bytes, a screenshot, or the bytes of a picture that `artifactr upload --thumb` or `artifactr thumb` gives, go through standard input. The child has no host network, user files, store, session or cookies. It reads system libraries and fonts and runs no document script.

**Local requests.** The CLI sends `GET /healthz` to the port of the server, and with the local token of the server run its status requests. `open` asks Sheprd to show the page in a Herdr pane.

Writes:

- The store `~/.local/share/tenant-artifactr/store/`, including a private versioned JPEG beside the source when rendering succeeds.
- The state file, the log, the event token and the local CLI token in `~/.local/state/tenant-servr/`.
- `~/.config/tenant-servr/config.json` with `artifactr setup` or `artifactr retention`, and the verifier file `~/.config/tenant-servr/admin-login.json` with the hash of the admin key.
- One item in the chosen password system: a Keychain internet password, a Bitwarden Login item in no folder, the Vault KV field `kv/tenant-servr/<host>/admin`, or the file `admin-key`.
- A scratch copy of the file for the scan in the temporary directory. With the key `remote`, an upload writes only this copy on this computer.

Deletes: `artifactr delete` deletes the named artifacts of the store. With a retention setting, the server deletes the older artifacts of the store.

#### heliumpublic

Reads and sends: reads `~/.config/heliumpublic/config.json` (or `HELIUMPUBLIC_*` overrides) and connects over key-only SSH (`StrictHostKeyChecking=yes`, `GlobalKnownHostsFile=/dev/null`, `UserKnownHostsFile=<knownHostsFile>`) to the configured seat. Runs `agent-browser` over CDP or the configured Pi launcher in the seat. Browser text, screenshots and seat replies enter the conversation and go to the model provider.

Writes: only a copied screenshot file to the caller-named path or to the current directory (mode `0600`). It deletes the temporary screenshot file and directory in the seat. Writes no config file or credential.

Warning: A screenshot replaces an existing file at the output path.

#### agent-mail

Reads and sends:

- Reads `GITEA_TOKEN`, `TRACKER_API`, else `git config tracker.api` of the working folder, `AGENT_MAIL_TRUSTED_HOSTS`, the role variables (`AGENT_MAIL_ROLE`, `HERDR_ROLE`) and the `role` of the herdr skill record of the pane.
- The hook of Pi (before each agent run) runs `agent_mail.py check --trusted-only` at most once in 5 minutes. The hook also skips it for 5 minutes after a failed or timed-out check.
- The check sends `GITEA_TOKEN` in `Authorization: token` GET requests to the tracker of `TRACKER_API`, or to the tracker of `git config tracker.api` only when its host is in `AGENT_MAIL_TRUSTED_HOSTS`. Else it sends no request and no token. The test compares host names only, so each port of a listed host is trusted.
- The command refuses plain HTTP to a host that is not loopback, a public mirror and a redirect.
- `send --post`, `claim`, `reply --post`, `close` and `init` write issues, comments and labels on the tracker. The skill runs them only after the owner's word.

Writes: the check cache `check-<key>.json` and the failure stamp `hook-failed-<key>` in `AGENT_MAIL_CACHE_DIR`, else `agent-mail` in `XDG_CACHE_HOME` or `~/.cache`. The install writes the command copy and the link ([above](#files-that-the-installer-writes)).

#### loop-on-ci and fix-ci

Reads and sends:

- `ci.py` reads the checks and job logs of one commit: from GitHub with the sign-in of `gh`, or from Forgejo with `GITEA_TOKEN`, which goes only to the server of `TRACKER_API` or `tracker.api`. When neither is set, the script sends no token. It stops when that address names another server than the remote, or another port than a remote with `http` or `https`.
- It starts and changes nothing on the host. The agent reads the logs, so their text goes to its model provider.
- A call that asks for a repair allows commits and normal pushes to the named branch.

Writes: `logs` writes the job logs in clear text to a new temporary directory that only you can read. Nothing removes it.

For the tool download into `<profile>/bin/`, see [the module guide](modules.md#components).

## What the scanner checks

`scripts/scan.sh` checks the tracked files before they leave the host: secrets, host values and files that hide content from the scan. It runs offline. See [secret handling](../secret-handling.md).

The scanner does not check untracked files, a profile directory, a secret that is split over lines or encrypted, or commit author names.

`scripts/publish_check.py` also scans each file of the publish set for private-key and token patterns, and for the content classes of [the public reader rules](../publishing.md#public-reader-rules). Neither check is a full secret audit.
