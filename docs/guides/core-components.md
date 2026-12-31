# The core components

This page has the facts of the parts that every install loads: what each one does, stores and sends, and its settings. [The module guide](modules.md) has the optional modules. [The goal](goal.md) and [the reminder at the end of a turn](end-turn-dialog.md) have pages of their own.

`<profile>` is the folder of your Pi profile. `<pin>` is `runtime.piVersion` in `config/manifest.json`. "Source reading" means a fact read in the source code of a package, not seen at run time.

The core install of [install.sh](../../INSTALL.md#run-installsh) loads `core`, every component of `packages/tenantext` and the question extension. In a terminal, `install.sh` shows each module on [one screen](install-reference.md#the-screen), with its state, its plan and the effect of on and off.

## Meters and logins

- `copilot-usage`, `anthropic-usage` and `doctor` read login files, environment tokens and the `gh` login of the account. When a login exists, they send its token to the usage endpoint of the provider (source reading). `codex-accounts` sends the access token and account ID of each Codex login. Switch them off with `/resources` when you do not agree to that. For the Copilot and Anthropic meters, run `export TENANTEXT_COPILOT_USAGE=off TENANTEXT_ANTHROPIC_USAGE=off` directly before the first start, in the same new shell.
- `google-ultra-usage` shows the monthly allowance in the Pi footer and with `/usage`; see [its document](../../packages/tenantext/docs/google-ultra-usage.md). It sends the access token of the Pi `google-ai-ultra` login to Google. Without this login it sends nothing. Disable the meter with `/resources` to stop these requests.
- `hide-huggingface` hides Pi's built-in Hugging Face provider from `/login`, `/model`, `/scoped-models`, and `pi --list-models`. It makes no network request.
- `bench-meter` shows speed bars below the editor for Pi benchmark runs. It is off unless Pi's command line loads it with `-e` or `TENANTEXT_BENCH_METER` is `on`. It only reads events and writes one `bench-meter` session entry for each model request. See [its document](../../packages/tenantext/docs/bench-meter.md).

## Context limits

- `context-window`: At session start and on model selection, `TENANTEXT_CONTEXT_WINDOW` can lower the window only for `TENANTEXT_LIMITS_MODEL` (`provider/model`). Other models keep their configured windows. Switching back restores the pane limits. Neither setting changes the profile. For limits by role, see the [Herdr model table](../../packages/tenantext/skills/herdr/SPAWN.md#model-table).
- `settled-compact`: Pi compacts after a run settles at 400,000 tokens by default, except in print and JSON modes. `TENANTEXT_COMPACT_AT_TOKENS` changes this default. `0` or `off` disables it. For `TENANTEXT_LIMITS_MODEL` only, `TENANTEXT_PANE_COMPACT_AT_TOKENS` instead triggers a summary at a completed turn, even during a run.

## Reports and typed text

- `report-colors` fades the context text below Owner and Agent actions in Pi. Each bullet mark lines up with the first letter after the label. Inline code and bullet marks keep their theme colors. Pi changes neither the saved text nor the model input.
- `next-prompt` shows the next action of the final dummies report as faint text in the empty editor of a coordinator session. It makes no model call and no request; see [its document](../../packages/tenantext/docs/next-prompt.md). It needs DUMMIES on for Pi; see [DUMMIES](dummies.md).
- `cross-session-recall` keeps each interactive input in one SQLite store of the user, shared by all Pi profiles of that user. The inputs are clear text, readable by the user only.
  - The store is `~/.local/share/tenant-pi/cross-session-recall/history.sqlite3`, unless `CROSS_SESSION_RECALL_DIR` or `$XDG_DATA_HOME` moves it.
  - It seeds the Up/Down history of the editor and adds `/recall [query]` and `/recall-clear`; see [its document](../../packages/tenantext/docs/cross-session-recall.md).
  - After your yes, `/recall-clear` deletes the inputs of the store of this session, for every profile that shares it. It does not clear the store of a profile with another `CROSS_SESSION_RECALL_DIR` or `$XDG_DATA_HOME`, nor the folder `~/.pi/agent/cross-session-recall` of an earlier kit version. Delete that folder yourself when you no longer need it. Other copies of a prompt stay, for example in the session file: [delete them by hand](../../packages/tenantext/docs/cross-session-recall.md#delete-your-prompts).

## command-rules

`command-rules` blocks a shell command that matches a deny rule. It makes no model call and no request.

Warning: the command guard is not a security boundary. A root agent with intent can bypass it through another spelling, a script file, quoted `bash -c`, or a direct write.

- `find / *` is denied, and the agent is sent to `rg`.
- A bare `env` or `printenv`, alone or before a pipe, is denied, because it prints every secret. `printenv NAME`, `env NAME=value command` and `env -i ...` pass.
- In Pi, `credsync allow` is denied as the command to run, not as a mention in an argument. The rule accepts executable paths, leading assignments, and one `sudo` or `env` prefix with options and assignments. Only the owner approves projects, in an owner terminal.
- With the same prefixes, the AWS CLI read of a Secrets Manager secret value is denied (`secretsmanager` with `get-secret-value` or `batch-get-secret-value`), also with global options before the service or the operation. The rule is in each profile, with or without an AWS row: the rule table cannot depend on a module.

It also adds `/bash-mode on|off`, which leaves the agent its shell tool and image reads for the rest of the session. See [bash-mode](../../packages/tenantext/docs/bash-mode.md).

## Search tools that Pi downloads

At the start of an interactive session, Pi downloads `fd` and `ripgrep` into `<profile>/bin/` when they are missing. From the Pi 1.1.0 source:

- Pi checks each tool in `<profile>/bin/` first, then on the `PATH`: `fd` or `fdfind` there, and `rg` in both places. With both tools on the `PATH`, it downloads neither and creates no `bin/` in a new profile.
- Without network access, Pi warns that the download failed and continues. With offline mode enabled, Pi warns and skips the download.

## The manifest

Each entry of `components` in `config/manifest.json` is one module of the kit. It holds the source and its pin, the `requires` IDs, the `env` names, [the status](modules.md#status-labels), the gaps and the resources. The folder of an in-tree component is the `source.path` of its entry under `packages/`, with the docs of the package. See [in-tree packages](../packages.md), and [the privacy guide](privacy.md) for the credentials and requests of the components that send data.

## The Tenantext path

The Tenantext path is the components of `packages/tenantext`, with or without the gateway route.

| Item | Requirement | Source |
| --- | --- | --- |
| Pi | `<pin>`. Each component keeps the gap `pi_line_unqualified`. | `config/manifest.json`, `packages/tenantext/README.md` |
| Node | The `engines` range of the package | `packages/tenantext/package.json`; the kit range is `runtime.nodeRange` in `config/manifest.json` |
| Source | `packages/tenantext` in the kit clone | [in-tree packages](../packages.md) |
| Gateway | `TENANTEXT_LITELLM_BASE_URL` with the `/v1` URL and `TENANTEXT_LITELLM_API_KEY`, exported in the shell that starts Pi | [the first start](../../INSTALL.md#first-start) |

Pi keeps its terminal interface and loads each Tenantext component as a normal extension or skill through one `packages` entry of the profile settings, with no wrapper program and no copy.

With both gateway names set, the `codex-accounts` extension registers the provider `litellm-codex`; `packages/tenantext/docs/codex-routing.md` names its models. Select one with `/model`. Not verified: a reply through a real gateway with a profile of this kit.
