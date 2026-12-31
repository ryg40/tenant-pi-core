# Operations footer

The operations footer shows the state of your Pi session in a few rows below the editor: the model, the folder, the context, the quotas and the services. The kit loads it, and it makes no model call. [Change the footer](ops-footer-settings.md) has the commands and the settings, and tells how to hide a row.

This is a session at 120 columns, without color:

```text
example-provider/example-model · high                                                          ↑72.5k ↓5.8k R228k $0.478
demo main · pwd /home/you/git/demo                                                                            idle · 27m
▓▓▓▓▓▓as▓▓▓▓▓▓▓▓▓▓▓▓tools▓▓▓▓▓▓▓··················free··················│·················│···············72.5k/272k 27%
Codex1 [7d 80%] ↺ 6d 22h · Codex2 [7d 60%] ↺ 5d 7h  ◂ routed                    OpenViking ✓ connected · idle · synced 3
                                                 LLM Wiki · active · example-provider/example-model · suggest wiki_retro
```

The first three rows are always there from 40 columns up. Each other row shows only when it has something to say:

1. [The model](#the-model-row)
2. [The folder and the agent](#the-directory-row)
3. [The context bar](#context-bar)
4. [The quotas](#quota-rows), one row for each provider, with [the memory services](#memory-status-stack) at the right
5. [The services and alerts](#services-row)

To see also what the rows hide, run `/ops-footer report`. It leaves out the 5-hour limits.

## The model row

| Sign | Meaning |
| --- | --- |
| `example-provider/example-model` | The provider and the model. The provider shows from 80 columns up |
| `high` | The thinking level, in bold. `high` and `xhigh` have the warning color. `off` does not show |
| `↑72.5k ↓5.8k R228k $0.478` | Tokens sent, tokens received, tokens read from the cache, and the reported cost of this session, which is not the bill of a subscription. They show from 120 columns up, without the zero values |

## The directory row

| Sign | Meaning | Shows |
| --- | --- | --- |
| `demo main` | The repository and the branch | In a Git repository |
| `2 staged · 4 modified · 1 untracked` | Changed files | When the number is not zero |
| `ahead 3 · behind 2` | Commits that the branch and its remote branch do not share | When the number is not zero |
| `3 worktrees` | The worktrees of this repository | With more than one |
| `git ✗` | Git failed or took too long. The last good values stay | After a failure |
| `pwd <path>` | The folder in which Pi started | Always |
| `cwd ./sub/path` | The folder now, from the root of the repository or from `~` | When it is another one |
| `next: compact 0.99` | Advice of the [next-move chip](context-meter.md#next-move-chip) | When you set it up |
| `idle`, `working`, `compacting` | What the agent does | Always |
| `⌨ input needed` | Pi waits for your answer | In place of the state |
| `✗ model error` | The last model request failed | In place of the state |
| `queued` | Messages wait for the end of the turn | When there are any |
| `27m` | The age of the session | After the first minute |
| The session name | The name that you gave | When there is one |
| `@<host>` | The computer | In an SSH session |
| `/ops-footer report`, or `report` on a narrow row | Run this command to see what did not fit | When a row or an alert did not fit |

## Context bar

The bar is as long as the context window of the model. The colored blocks are the parts in use, and the dark block is free.

| Sign | Meaning |
| --- | --- |
| `sys`, `prompt`, `assistant`, `think`, `tools` | The system prompt, your messages, the replies, the thinking and the tool results. A small block has a short label or none |
| `free` | The space that is left |
| `▏` (`│` without color) | The marks at 60%, 75% and 90% |
| `72.5k/272k 27%` | The tokens in use, the window, and the share in use |
| `PLAN`, `WARN`, `CRIT` | The context passed 60%, 75% or 90%. The free block changes its color. [The context meter](context-meter.md#display) says what to do at each stage |
| `sys!`, `sys 20.8k!` | The system prompt reached [its warning size](context-meter.md#settings) |
| `◆` | The point at which the kit orders this coordinator to hand off |

[The context meter](context-meter.md) counts these values and sets the thresholds. The report of the footer adds advice.

### The handoff point

A coordinator is the agent session that plans the work and starts other agents. In a coordinator terminal of the Herdr app with [a context limit](../../../docs/guides/goal.md#the-context-limit-of-a-coordinator), the bar marks that limit with `◆`. At the limit, the kit orders the coordinator to hand its work to a new session. [The handoff row](../../../docs/guides/goal.md#the-handoff-row) shows the same limit as a number.

```text
▓prompt▓▓▓▓▓assistant▓▓▓▓▓·····◆·handoff 315k·····free······│··············│···········265k/1.0M 27%
```

- The mark is blue in the free block and dark in a used block. Its label, `handoff 315k` or `315k`, shows only in the free block and only when it fits.
- `◆` replaces a threshold mark at the same place. On a narrow bar, the totals can cover it.
- There is no mark in another session, without a limit, with an unknown window or use, or with a limit as large as the window or larger. The mark has no setting.

The mark does not prove that the order comes. Each program has its own condition:

- **Pi.** The extension `goal` reads the limit, gives it to the bar and gives the order. Without `goal`, there is no row, no mark and no order.

## Quota rows

A chip shows how much of a limit is **left**, not how much you used. `↺` is the time until the limit renews.

```text
Codex1   [7d 80%] ↺ 6d 5h  end 10-05 · Codex2 [7d 60%] ↺ 5d 5h  ◂ routed · Codex3 [7d 45%] ↺ 2d 5h
Claude   [7d 41%] ↺ 4d 5h   [fable 78%] ↺ 4d 5h
Copilot  [premium 83%] ↺ 8d 17h
Google   [month 99.9%] ↺ 15d 6h
```

| Chip | Color | Meaning |
| --- | --- | --- |
| `7d 80%` | Teal, as wide as the part that is left | 80% of the 7-day limit is left |
| `⚠ 7d 20%` | Amber | 25% or less is left |
| `✗ 7d 2%` | Red | 10% or less is left. [Use another account](accounts.md#when-an-account-is-at-its-limit) |
| `7d n/a` | Dim | The provider gave no number for this limit |

Without color, a chip is in square brackets. The word before the percent is the limit: `7d` for seven days, `month` or `week`, a model name such as `fable`, or the Copilot limits `premium`, `chat` and `compl`. The footer shows no 5-hour limits.

| Mark | Meaning |
| --- | --- |
| `stale` | The reading is old, because no new one came. See [when a reading is old](#when-a-reading-is-old) |
| `no login` | You listed this Codex account, but it has no login. [Sign in](accounts.md#sign-in-to-an-account) |
| `✗ error` | The meter could not read the account and has no good reading |
| `◂ routed` | This Codex account answered the last request that went through [the quota router](codex-routing.md#local-status). Not verified with a live request |
| `route ✗` | The gateway reports a routing failure |
| `end 10-05`, `period end 2026-11-05 (cached)` | [The end of the subscription period](#subscription-period-end) |
| `+2` | Two more accounts did not fit. `/ops-footer report` names them |

### When a reading is old

- **Codex, Claude and Copilot** show `stale` when no new reading came for two polls and 33 seconds, or for the longer time that the meter sets. With the default settings, that is 153 seconds for Codex, 10 minutes for Copilot and 2 hours for Claude.
- **Google** shows its age from five minutes on, for example `99.9% (7m old)`. After an error or after the reset time it shows `unknown`.
- **OpenRouter** shows `stale` after 15 minutes, or later with a large `healthPollSeconds`.

`stale` stands once for all accounts, [not always after the old one](ops-footer-maintenance.md#codex). `/ops-footer report` has one time for each provider, from the reading that goes stale first. An `unknown` Codex account can show an earlier reading.

### Which accounts show, and in which order

The order is fixed: Codex, Claude, Copilot, Google, OpenRouter. A low quota or a reset changes no place.
All accounts of a provider share one row, which breaks only between two accounts.

| Account | Shows when | More |
| --- | --- | --- |
| `Codex1`, `Codex2`, ... | It has a login, a `tokenFile`, or a line in your settings file | [Codex accounts](codex-accounts.md#what-the-footer-shows) |
| `Claude` | An Anthropic login gives a reading | [Anthropic usage](anthropic-usage.md) |
| `Copilot` | Pi is set up for Copilot, and GitHub accepts a login of this computer | [Copilot usage](copilot-usage.md) |
| `Google` | Pi has a `google-ai-ultra` login | [Google AI Ultra usage](google-ultra-usage.md) |
| `OpenRouter` | An API key with a budget limit exists | [OpenRouter](#openrouter-money-left) |

An account without a limit and without an error takes no place.

### OpenRouter money left

The chip shows dollars, for example `left $18.18`. It is full at $25 or more, amber at $6.25 or less, and red at $2.50 or less. A text after it names the source: `left of the balance`, or `left of the key limit` when the limit of the key leaves less than the balance or when OpenRouter gave no balance. A limit chip has the name of its period, `month`, `week`, `24h` or `total`.

The footer uses `OPENROUTER_API_KEY`, else the key of the provider `openrouter` in Pi. A key without a limit, or with a limit of $0, gives no row, and the report says why.

### Subscription period end

A Codex account that [reads its login from a file](codex-accounts.md#read-the-logins-of-a-gateway) can show the end of its paid period, as the login file has it. It is no billing date. It does not prove that the login works, that the subscription renews, or that you will pay.

| Text | Meaning |
| --- | --- |
| `(cached)`, or no word in the short form `end 10-05` | The provider checked the date less than 24 hours ago |
| `stale` | That check is older, or its time is unknown |
| `past` | The date is over. The footer does not guess what followed |

The date disappears first on a narrow row. The report keeps it.

## Memory status stack

From 100 columns up, these rows stand at the right of the quota rows when both fit. Else they get rows of their own.

| Sign | Meaning |
| --- | --- |
| `OpenViking ✓ connected`, short `OV` | The extension or the health check found the server |
| `OpenViking`, `✗ unavailable`, `⚠ warning`, `⚠ stale`, `? unknown` | It failed, it warns, the last check is too old, or nothing checked it |
| `synced 3`, `pending 900/8.0k` | The counts of the OpenViking extension |
| `✗ extraction failing · 10% in 24h · 6 in a row` | OpenViking loses memories: more than 2% of its extractions failed in 24 hours (at least 2), or 5 in a row. This sign comes before the next one |
| `⚠ extraction waiting · 12 archives` | Archives have no result after 2 hours |
| `⚠ extraction paused` | OpenViking paused its extraction because its model fails. After 2 hours, the count of waiting archives follows |
| `⚠ extraction not checked` | The hourly check is older than 2.5 hours or could not read the store |
| `LLM Wiki · active · <model>` | The wiki works, with the model that it uses. `model unknown` when the wiki names none |
| `LLM Wiki ✗ blocked`, `✗ tool failed`, `⚠ stale`, `status unknown` | Its setup is blocked, a wiki tool failed in this turn, the last state is too old, or the wiki gave no state |
| `suggest wiki_retro` | You changed files, or the wiki reminds you. When the work is worth a note, ask the agent to run `wiki_retro`. The footer never does it itself |
| `OpenKnowledge ✓ connected`, short `OK` | Your OpenKnowledge server accepted the login |
| `OK ⚠ no credentials`, `✗ unreachable`, `✗ auth failed`, `✗ error` | The answer of `okknow --json doctor` |
| `search running`, `read returned`, `remember failed` | The last memory tool of the agent. `returned` means that the call ended, not that later work in the background is done |

The four extraction signs come from [the hourly check](../../memory-chain/docs/extraction-alarm.md). Without that check, no such sign shows. OpenKnowledge has no row when `okknow` or its server address is missing.

### Servr row

The row shows [servr](../../../docs/guides/servr.md), the local web server of the kit. Without the program `servr` there is no row.

| Sign | Meaning |
| --- | --- |
| `Servr ✓ local running` | The server answers |
| `Servr ○ local stopped · /servr start` | No server answers. Type `/servr start` to start it |
| `Servr ✗ error` | The footer could not read the state |

In a terminal that opens links, shift-click the row to open the page of the server. The click starts no server. With the mouse capture of Herdr on, the click does not work. Not verified: the click in the terminal Sheprd, in other terminals and in a Herdr pane.

## Services row

| Sign | Meaning |
| --- | --- |
| `OV ✗ unavailable`, `OK ⚠ stale` | The service failed, or its last check is too old |
| `MCP 6/7 ✗ example-server`, `MCP 5/7 connecting` | An MCP server failed, or is not ready |
| `⏳ 2 prompts`, `⛔ 1 blocked`, `⚠ 1 background`, `⚑ REVIEW`, `⚑ DEPLOY` | Work that an extension reports: open questions, blocked tasks, tasks in the background, a review or a deployment |
| `guard 2 flagged` | [The startup guard](tenantext.md) flagged 2 prompts, runs or requests |
| `⚠ footer conflict` | The package Powerline can also replace the footer. Turn one of them off |
| `Wiki index building` | The wiki builds its index |

Healthy services, tool counts and empty queues do not show. To see the healthy services too, [turn them on](ops-footer-settings.md#hide-or-show-a-row).

## Colors and old alerts

Red means a failure or almost nothing left, amber a warning, and dim a quiet fact. Each alert also has a sign or a word, so you can read it without color. An alert that does not change for ten minutes turns gray, but it is still true.

## Narrow terminals

| Width in columns | What changes |
| --- | --- |
| 80 to 119 | No tokens and no cost |
| 40 to 79 | Also no provider name, and short account names such as `C1`, `CL` and `CP` where needed |
| 20 to 39 | One row, for example `main · idle` and the alert signs, then the bar |
| Below 20 | The bar only |

A narrow row leaves out the reset times of normal limits first, then those of low limits, then normal limits. It cuts a long path.

## Detailed report

`/ops-footer report` shows tokens, cost, paths, the limits with their full reset times (no 5-hour limits), the tools and the services, and when most sources were read. It names the accounts that did not fit, and the reason for a missing OpenRouter row. It adds nothing to the session or to the context of the model.

Each Codex account has a line for its period end. It always says `billing date not verified`:

```text
Codex1 period end: 2026-11-05T12:00:00.000Z (local 2026-11-05 07:00 EST); state:cached; provider checked:2026-10-24T10:00:00.000Z (2h ago); source:token-file; collected:2026-10-24T12:00:00.000Z; billing date not verified
Codex3 period end: unavailable; source:none (no login); billing date not verified
```

`provider checked` is the age of the information, or `age unknown`. `collected` is only the time at which Pi read the file.

[Maintain the footer](ops-footer-maintenance.md) has the layout rules, the sources and the tests.
