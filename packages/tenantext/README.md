# tenantext

`tenantext` is the Pi package of the tenant-pi kit. It gives Pi plain language replies, a footer with context and quotas, account meters, a setup check, skills for work with several agents, and commands for long sessions.

## Get the package

You need Node `>=24.0.0 <25` and Pi at the version `runtime.piVersion` of [`config/manifest.json`](../../config/manifest.json).

When Pi starts, the meters send your login tokens to their providers, unless you [switch them off](../../docs/guides/core-components.md#meters-and-logins) first. `/tenantext-doctor` sends those of Copilot and Anthropic.

1. Install the kit with [its installation guide](../../INSTALL.md). `install.sh` writes the path of this folder into the settings of your profile, and Pi loads each part from there. There is no build step.
2. Keep the clone in its place. If you move it, change the path in the settings of the profile.
3. Start Pi. The status shows `plain language on · guard armed` until your first prompt.
4. Run `/tenantext-doctor` to check logins, meters and settings. See [the doctor](docs/doctor.md).

To update, start at [Before the pull](../../UPDATE.md#before-the-pull). No direct `pi install` command of this folder in Git is verified. Not verified either: a session on a clean client. The qualification of this version of Pi is not complete.

### One extension

`/resources` in Pi switches single extensions and skills off and on. See [the menu](../../docs/resources.md#menu).

To load only some parts from the start, replace the path of the package in the `packages` list of the profile settings with an object that has filters. Do not register a second copy of the package in the same profile, and keep the full folder, because the parts share files.

```json
{"source": "/path/to/tenant-pi/packages/tenantext", "extensions": ["extensions/codex-accounts/index.ts"], "skills": []}
```

## The parts

Each name is an extension that can also load alone. [The core components](../../docs/guides/core-components.md) says what the parts store and send.

| Part | What it gives | More |
| --- | --- | --- |
| `tenantext` | The plain language rules, a guard that blocks or reports early requests, and a report of the startup context | [Rules, guard and report](docs/tenantext.md) |
| `ops-footer` | A footer with the model, Git, context, quotas and the health of services | [Operations footer](docs/ops-footer.md) |
| `context-meter` | A bar that shows how full the context is, with advice at each threshold | [Context meter](docs/context-meter.md) |
| `codex-accounts` | Several Codex logins with their limits, and an optional gateway route | [Codex accounts](docs/codex-accounts.md) |
| `copilot-usage` | The GitHub Copilot quota. It finds a local credential by itself | [Copilot usage](docs/copilot-usage.md) |
| `anthropic-usage` | The quota of an Anthropic subscription | [Anthropic usage](docs/anthropic-usage.md) |
| `google-ultra-usage` | The monthly allowance of a Google AI Ultra plan, also with `/usage` | [Google AI Ultra usage](docs/google-ultra-usage.md) |
| `doctor` | `/tenantext-doctor` checks this machine. With `fix`, it writes the matching settings | [The doctor](docs/doctor.md) |
| `resources` | `/resources` lists extensions, skills, prompts and MCP servers, with switches and saved profiles | [Resources](../../docs/resources.md) |
| `herdr-watch` | Starts or prompts an agent in a Herdr pane, and delivers its reply as a notification | [herdr-watch](docs/herdr-watch.md) |
| `goal` | `/goal <text>` keeps the session at work until the goal is met | [The goal](../../docs/guides/goal.md) |
| `end-turn-dialog` | Reminds a coordinator to ask you about the ready actions of its report | [The reminder](../../docs/guides/end-turn-dialog.md) |
| `next-prompt` | The next action of a report as faint text in the editor. Tab takes it as a draft | [Next prompt](docs/next-prompt.md) |
| `report-colors` | Fades the context text of a report | [Reports](../../docs/guides/core-components.md#reports-and-typed-text) |
| `cross-session-recall` | Up, Down and `/recall [query]` find what you typed in earlier sessions | [Recall](docs/cross-session-recall.md) |
| `command-rules` | Blocks some shell commands, for example `find / ...` and a bare `env`, and adds `/bash-mode` | [Command rules](../../docs/guides/core-components.md#command-rules), [bash-mode](docs/bash-mode.md) |
| `context-window`, `settled-compact` | A lower context window for one model, and a compaction after a long run | [Context limits](../../docs/guides/core-components.md#context-limits) |
| `bench-meter` | Speed bars for benchmark runs. Off by default | [Bench meter](docs/bench-meter.md) |
| `hide-huggingface` | Hides the built-in Hugging Face provider of Pi | [Meters and logins](../../docs/guides/core-components.md#meters-and-logins) |

The package also has a command and skills:

| Part | What it gives | More |
| --- | --- | --- |
| `tenant-pi account` | Signs in to a Codex account and selects the one for new sessions | [Accounts on this host](docs/accounts.md) |
| Skill `herdr` | An agent uses or starts other agents in [Herdr](https://herdr.dev) panes | [The herdr skill](docs/herdr-skill.md), [role sets](docs/role-set.md) |
| Skill `tracker-site` | A restart brief: where a repository stands after days away | [Restart briefs](docs/restart-briefs.md) |
| Coordinator skills | Planning, reviews, research, documents and reports | [Coordinator skills](skills/coordinator-skills/README.md) |
| Knowledge skills | OpenKnowledge and its file format | [Knowledge skills](skills/knowledge-skills/README.md) |

## Prompts

These commands start a skill in Pi:

| Command | Effect |
| --- | --- |
| `/council [what to review] [members]` | Three independent reviews of one change |
| `/arena <question> [members]` | Several models answer one open question, and the best parts become one result |
| `/bash-to-skills [scope]` | Finds repeated shell work and recommends what to package |
| `/sharpen <prompt> [run it]` | Rewrites your prompt. It runs the result only when you ask for that, as in "run it" |
| `/context-swarm <words>` | Gathers facts in Herdr panes and checks them in one digest |
| `/context-swarm-review [<harness>] [<model>] [<thinking>] [<n>d] [<map number>] [no-walkr]` | Reviews maps and tickets against what is built. `<harness>` can be `pi` |
| `/catch-up [[<runner>] with <scout model> <level> context-swarm] [-<n>h \| -<n>hrs \| -<n>d \| ticket or branch] [full] [question]` | A named worker or the coordinator checks project changes and answers your question in Walkr |

[The coordinator skills](skills/coordinator-skills/README.md) says what each one needs.

## When a part does not show

1. Run `/reload`, or start a new session.
2. Open `/resources` and check that the part is on. In a profile with [filters](#one-extension), the list of the package must name it.
3. Run the doctor as in [Run it](docs/doctor.md#run-it). A meter shows only when [this machine has its login](docs/doctor.md#which-meters-show).
4. Read the page of the part. Some parts show only under a condition: `next-prompt` and `end-turn-dialog` need a report of a coordinator, and `bench-meter` is off.
5. Find an error message in [troubleshooting](../../docs/guides/troubleshooting.md).

## Change the package

[Develop tenantext](docs/development.md) has the tests, the layout and the shared files. The license is [MIT](LICENSE). [Third-party notices](THIRD_PARTY_NOTICES.md) names the parts of others.

Older versions of the kit link to these headings on this page: <a id="bash-mode"></a>[bash-mode](docs/bash-mode.md), <a id="herdr-skill"></a>[Herdr skill](docs/herdr-skill.md), <a id="codex-accounts"></a>[Codex accounts](docs/codex-accounts.md) and <a id="restart-briefs"></a>[Restart briefs](docs/restart-briefs.md).
