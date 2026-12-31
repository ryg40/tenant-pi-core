# Privacy guide

This guide says what stays on your computer, what leaves it, and which part of the kit uses a login. Read it before you install a part. The facts come from the source code. Not verified: the network traffic at run time.

`<profile>` is the folder of your Pi profile, for example `~/.pi/profiles/main`.

## What leaves your computer

**Your model provider gets what the agent reads.** Your prompts, and the files and command output that an agent reads, go to the provider of its model, with or without the kit. A component that "sends nothing" in this guide can still keep a file that an agent reads. Then that text leaves the computer.

**The core install sends these requests by itself, and asks you nothing first.** Without the login, a meter sends nothing.

| Part | Sends | To |
| --- | --- | --- |
| [`codex-accounts`](privacy-meters.md#codex-accounts) | The access token and the account ID of each Codex login | `chatgpt.com` |
| [`copilot-usage`](privacy-meters.md#copilot-usage) | Your GitHub tokens, one after the other, when Pi has a Copilot login or model, or when `COPILOT_GITHUB_TOKEN` is set | `api.github.com`, or `api.<host>` of [the login or a setting](privacy-meters.md#copilot-usage) |
| [`google-ultra-usage`](privacy-meters.md#google-ultra-usage) | The access token of the `google-ai-ultra` login | `generativelanguage.googleapis.com` |
| [`anthropic-usage`](privacy-meters.md#anthropic-usage) | The access token of a Claude subscription | `api.anthropic.com` |
| [`ops-footer`](privacy-meters.md#ops-footer), when the command `okknow` exists and has an address and a login | Your OpenKnowledge user name and password | Your OpenKnowledge server |
| Pi itself, at each start of the terminal interface | A question for the newest version, and, also in RPC mode, for model lists. Both name the version of Pi and your system | `pi.dev` |
| Pi itself, at the same start | The names of installed packages without a fixed version, to look for updates | Your npm registry, or the Git server of the package |
| Pi itself, at each start, also in RPC mode | Your key or login for OpenRouter, a Radius gateway or a llama.cpp server, for the list of its models | `openrouter.ai`, the Radius gateway, or the address that you set |
| Pi itself | A download of `fd` and `ripgrep`, when [they are missing](core-components.md#search-tools-that-pi-downloads) | `github.com` |

These requests hold no prompt and no conversation. When you do not agree to them, do both before the first start with a login:

- [Switch the meters off](privacy-meters.md#switch-the-meters-off).
- For the requests of Pi itself, also those with a key, add `--offline` to the command that starts Pi, at each start. This holds for Pi 1.12.0, the version of the kit. An agent that the kit starts in a new terminal does not get this option.

**Other text leaves only after a choice of yours:** you install a module, set an address, or run a command. When an agent waits for another agent, [the output of that agent](privacy-herdr.md#herdr-watch) goes to the model provider of the first one.

**These parts read the text of your sessions:** the skills [`skill-doctor`, `bash-to-skills` and `workflow-from-chats`](privacy-memory.md#skills-that-read-your-sessions), [Travelr](privacy-services.md#travelr), [Commandr](privacy-commandr.md#dryrun-report-and-record), [`herdr-watch`](privacy-herdr.md#herdr-watch), and the modules [`hermes`, `openviking`](privacy-memory.md#memory-modules).

## What stays on this computer

- Pi keeps your logins and sessions in `<profile>`.
- [The prompt and the output of each wait](privacy-herdr.md#where-the-logs-are-and-how-long-they-stay) on another agent stay in files.
- Each prompt that you type in the terminal interface of Pi goes into [one store for all your profiles](privacy-memory.md#cross-session-recall), until you delete it.
- In the Herdr app, each prompt that you type to a coordinator goes into [a local file](privacy-herdr.md#notes-of-typed-texts). A coordinator is the agent session that talks to you and starts other agents. You can [switch these notes off](privacy-herdr.md#switch-the-notes-off).

Warning: all these files keep the text in clear form. If you typed a password, change it: some copies have no command that deletes them.

## Configuration separation is not isolation

A second profile is no protection against a program of the first one: each program of your user can read every profile. A profile only has a folder of its own, which `PI_CODING_AGENT_DIR` selects for one Pi process.

- **What separate profiles stop:** settings of one profile in the `settings.json` of another, and an accidental write of the kit into the live profile. `install.sh` makes the folder with mode `0700` and the files from the templates with mode `0600`.
- **What they do not stop:** a program of one profile that reads the files of another.

All profiles of one user share these things:

- Your home folder, for example `~/.llm-wiki/` of the wiki module and `~/.copilot`, which `copilot-usage` reads.
- The variables of the shell that starts Pi, for example `TENANTEXT_LITELLM_API_KEY`, and `$TMPDIR`.
- The working folder. A trusted `.pi/settings.json` of a project can change Pi settings at the start.
- The remote account. Two profiles with a login at the same provider or memory service see the same data. A peer ID or a profile name is no border between accounts.

For a real border, run each profile as another user, in a container or in a virtual machine, with its own remote accounts. Not verified: the kit in a container or a sandbox.

## What the kit scripts do and do not do

<a id="what-the-kit-does-and-does-not-do"></a><a id="exceptions-of-single-modules"></a><a id="files-that-the-installer-writes"></a><a id="credentials"></a><a id="what-each-location-holds"></a><a id="what-the-scanner-checks"></a>The setup and check scripts are `install.sh`, `scripts/check_runtime.py` and `scripts/patch_extension_peers.mjs`. None of them:

- starts, stops or configures a service, a timer or a daemon
- calls a model, or opens a network connection itself. [Programs that `install.sh` starts](privacy-installer.md#requests-during-the-install) do, for example `npm`
- reads `auth.json`, a session or a memory store
- copies logins, sessions, memory, queues, a keyring or installed packages from one profile to another
- writes, prints or looks up a secret value

`install.sh` writes only after your yes or `--yes`. [The installer and your files](privacy-installer.md) names the files, how credentials get to Pi, and what the scanner checks.

## Component reads, requests and writes

These rules do not hold for the components after the start of Pi. Each link has the facts of one component and how to switch it off.

### Parts of every install

| Component | Sends by itself, and to whom | Uses a login or token |
| --- | --- | --- |
| <a id="quota-meters-and-the-footer"></a>`codex-accounts`, `copilot-usage`, `google-ultra-usage`, `anthropic-usage` | Usage requests, as in [the table above](#what-leaves-your-computer) | Yes |
| [`ops-footer`](privacy-meters.md#ops-footer) | Checks of the health addresses that you set and of your `okknow` server. To `nextMoveUrl`, when you set it: the end of your last message. To OpenRouter, when `openrouterUsage` is `auto`: your key | OpenRouter, `okknow`, the key for `nextMoveUrl` |
| [`context-meter`](privacy-meters.md#context-meter) | To `nextMoveUrl`, when you set it: the same request. The two parts send it one time | The key for `nextMoveUrl` |
| <a id="checks-of-the-profile"></a>[`doctor`](privacy-meters.md#doctor) | On your command: the Copilot and Anthropic requests | Yes |
| [`cross-session-recall`](privacy-memory.md#cross-session-recall) | Nothing | No |
| [`tenantext`](privacy-services.md#travelr) | When `servr` is on `PATH`: parts of your recent sessions and a list of your other work, to a model | The login of Pi |
| <a id="herdr-and-coordinators"></a>[`herdr-watch` with the notes of typed texts, `goal`](privacy-herdr.md) | The output of another agent, when a wait ends, and the text of your goal: to the model provider of the session. The start of an agent can check the addresses in your `resources.json` | No |
| <a id="dummies-log"></a>[The DUMMIES log](privacy-herdr.md#dummies-log) | Only after `share.py on`: entries to your Forgejo server | A token that you name |
| <a id="skills-that-read-your-sessions"></a>[`skill-doctor`, `bash-to-skills`, `workflow-from-chats`](privacy-memory.md#skills-that-read-your-sessions) | On your command: `skill-doctor` asks your OpenViking server | OpenViking |
| [`tracker-site`](privacy-memory.md#tracker-site), [`loop-on-ci`, `fix-ci`](privacy-services.md#loop-on-ci-and-fix-ci) | On your command: requests to your issue tracker, GitHub, Forgejo or the server on which you publish | Yes |
| [All other parts](core-components.md), for example `command-rules` and `questions` | `settled-compact` gives the conversation to your model for a summary. The others make no request of their own | The login of your model |

### Optional modules

| Module | Sends by itself, and to whom | Uses a login or token |
| --- | --- | --- |
| <a id="memory-and-knowledge"></a>[`hermes`, `wiki`, `openviking`, `agentcore`](privacy-memory.md#memory-modules) | Different for each: from memory text to your model provider up to each turn to a server | OpenViking, AWS, your model |
| [`memory`](privacy-memory.md#memory) | With real sources: requests and your search text to the server of each source that has one | The one of the source |
| [`memory-search`](privacy-memory.md#memory-search) | A search sends the query to OpenViking, and with a key also to a decision model, with parts of the hits. [The measuring mode](privacy-memory.md#memory-search) sends your prompts there | OpenViking, a key that you set |
| [`okknow`](privacy-memory.md#okknow) | Requests to your OpenKnowledge server | User name and password |
| [`confluence`](privacy-memory.md#confluence) | Requests to your Confluence site | API token |
| [`commandr`](privacy-commandr.md) | On your command or timer: requests to your other machines, questions to a model address that you set, and text to the model provider of a coordinator | A key that you set, your SSH keys |
| <a id="other-services"></a><a id="servr"></a>[`servr`](privacy-services.md#servr), [`walkr`](privacy-services.md#walkr) | `servr` turns on [Travelr](privacy-services.md#travelr), which sends to a model, and can start [the program of your password store](privacy-services.md#the-admin-key). With a remote store, both send your pages and sessions there | The admin key of servr, the login of Pi, your SSH keys |
| [`heliumpublic`](privacy-services.md#heliumpublic) | Commands over SSH to your remote browser. With `screen-task`, your prompt also goes to the model provider of the Pi there | An SSH key, the login of that Pi |
| [`agent-mail`](privacy-services.md#agent-mail) | Mail checks to your tracker | `GITEA_TOKEN` |
| [`computer-use`, `computer-use-macos`](privacy-services.md#computer-use) | The screen content goes to your model provider | No |
| [`mcp-codemode`](privacy-services.md#mcp-codemode) | What each server of your `mcp.json` sends | The one of the server |
| [AWS rows](privacy-services.md#aws-rows) | Tool calls of `aws-core` to AWS | AWS, only after you name a profile, except for [your own server](aws-agent-toolkit.md#use-the-server-aws-mcp-in-pi) |
