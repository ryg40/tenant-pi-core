# Maintain the operations footer

This page is for a person who changes the footer. [Operations footer](ops-footer.md) explains the rows for users, and [Change the footer](ops-footer-settings.md) the settings. The code is in `packages/tenantext/extensions/ops-footer`.

## Layout

Layout v4 is the default. All its rows are the Pi footer below the editor, and it sets no widget. Layout v3 has the same row texts: the directory row and the bar are a Pi widget above the editor (`ops-footer-top`), and the model row is the first row below it. Pi keeps the widgets above the editor in the order in which extensions add them.

- Whole rows move between layouts. The agent facts stay at the right of the directory row, the cost at the right of the model row. The cost never displaces a quota chip.
- No row starts with an alert word. An alert stands beside its group, and a word or a sign always goes with its color. After ten minutes, an unchanged alert has the muted color.
- Each row tries forms from long to short and takes the first that fits. It uses the width functions of Pi, without word wrap, and never exceeds the width that Pi gives. Only a quota row continues on a next row, and only between two accounts.
- `NO_COLOR` or `TERM=dumb` turns color off. Used blocks are then `▓`, free space `·`, marks `│`, and chips have brackets.
- The bar takes all numbers, thresholds and stages from `state()` of the shared context service and calculates no percentage. The colors and labels of the blocks are in [the context meter](context-meter.md#palette). In a used block, the first cell is one step lighter and a mark is dark. In the free block, a slightly lighter band starts at each threshold, and every other cell in it is a step lighter.

### The width of the quota rows

- An account takes the longest form that fits: the full name with all reset times, then without those of normal limits, then without all, then the short name, then only one window, an alert first. The period end goes before any reset time. The short names are `C1`, `CL`, `CP` and `OR`.
- A shared row never makes an account shorter than it would be alone on a row of that width. Only the period end is short on a row with two or more accounts (`end 10-05`, about 120 columns for three Codex accounts, 136 beside the memory rows).
- The first account of each row pads its label and a reset time before a later chip, so the chips stand in columns. It drops the padding before a reset time.

### The row budget

`maximumRows` counts all rows, in layout v3 also those above the editor. The model, the directory and the bar always stay, so with the default 8 the other rows share five. A quota row that continues counts one row for each line. When the rows do not fit:

1. An account with an alert stays first. The Codex account that carries `route ✗` counts as one.
2. A `no login` account drops before an account with a reading.
3. Then the last accounts in the fixed order drop, until the rest fits.
4. Quiet accounts also drop until the memory rows and an alert of the services fit. An account with an alert does not drop for them.
5. The last quota row shows `+N` for the dropped accounts.
6. The directory row shows `/ops-footer report`, or its cue `report`, for each loss that no `+N` shows: accounts that dropped with no quota row left or with the last account in its narrow form, a dropped memory row or alert, an alert that the form of a shown account leaves out, and a route error that no row shows.
7. The report names them: `Quota rows not shown: <labels>`, with the value of `maximumRows`.

### The memory rows beside the quota rows

From 100 columns up, each quota row leaves room for the shortest form of the memory row beside it, and the memory row takes the longest form that then fits. So it can be shorter there: `OV ✓ connected` in place of `OpenViking ✓ connected · idle · synced 3`.

- A quota row that does not fit beside them first continues on the next row.
- The memory rows move below the quota rows when that takes no more rows, or when an account would not show beside them.
- They also move when a quota row beside them would lose an alert or `+N`, but only when this costs no account, memory row or alert of the services.

### The narrow directory row

From 40 columns up, the agent state always stays, a Git alert keeps at least `git ✗`, and the hint at least `report`. When no complete row fits, the row shortens in this order: the path down to `pwd /h`, the hint to `report`, then without `cwd` the full hint and again `report`, the Git text to `git ✗`, the rest of the path.

## Snapshots of the sources

Each adapter gives a small snapshot in memory:

```typescript
interface StatusSnapshot {
  state: "ok" | "warning" | "error" | "unknown";
  summary: string;
  details?: string[];
  checkedAt: number;
  staleAfter: number;
}
```

`checkedAt` is in epoch milliseconds, and `staleAfter` is a lifetime in milliseconds. For a source on the event bus, the footer accepts at most one hour, and two hours for Codex, Claude and Copilot, which is two times their longest poll time.

For these three and each other quota row but Google, the lifetime is also at least `2 x healthPollSeconds + 33` seconds, the minimum lifetime: two polls, 30 seconds for one fetch and 3 seconds of margin. So one late poll shows no `stale`. The Codex collection stops after 16 seconds, a Claude or Copilot probe at its first request that times out, after 15 or 10 seconds. Known limit: when the poll time of the Claude or Copilot meter equals `healthPollSeconds`, a probe that takes over 33 seconds longer than the one before shows `stale` for some seconds.

### Integrations and work

An extension publishes data on `tenantext:ops-footer:status`:

```typescript
pi.events.emit("tenantext:ops-footer:status", {
  source: "MCP",
  state: "warning",
  checkedAt: Date.now(),
  staleAfter: 60000,
  active: 6,
  configured: 7,
  failed: 1,
  failedNames: ["example-server"]
});
```

| Source | Accepted optional fields |
| --- | --- |
| MCP | active, configured, failed, failedNames |
| OK, OV | state and freshness |
| Wiki | index: ready, building, or unknown |
| Hermes | state and freshness |
| work | working, blocked, done, prompts, background, dirty, review, deploy |

- Counts are finite whole numbers from 0 up to the limit of the adapter. `review` and `deploy` are booleans.
- `summary`, `details` and unknown fields never show.
- The footer shows the name of a failed MCP server only when `OPS_FOOTER_MCP_NAMES` lists it. Export it in the shell that starts Pi, with simple names and no URL or login:

  ```bash
  export OPS_FOOTER_MCP_NAMES=example-server,local-memory
  ```

- MCP counts come only from published data. The tool `mcp` alone gives none, and a tool in the list proves no connection.

The footer also reads the public status keys `openknowledge` (OK), `openviking` (OV), `llm-wiki` (Wiki) and `hermes-memory` (Hermes), with exactly `ok`, `warning`, `error` or `unknown`. It accepts the prefixes `OV ✓` and `OV ✗` too, known counters without the session ID after them, known forms of the wiki status, and the model label in `llm-wiki-model`. All other text is dropped. A status text that does not change does not count as new, except through changed OpenViking counters. A source that needs a reliable age publishes its times.

A health check wins over the event bus, and the event bus over a status text.

### Codex

The footer listens to `tenantext:codex:status` and asks with `tenantext:codex:refresh`: at its start, on a manual refresh and on each poll. It imports only the type of the snapshot.

- Labels, times, percentages and route fields are checked strictly, and no message of the provider shows. A window label is one to three digits with `m`, `h` or `d`, or `week`, `weekly` or `daily`. Each other label, also `primary`, shows as `window`. The label `5h` is left out.
- The plan passes only as a known plan name. It shows only in the report, as `plan:<value>`.
- A selected account shows also when the route health is unknown, so a response header is enough.
- `login` passes only as `false`: no windows, no date, the text `no login`, no alert, and no change of the state of the quotas. Two cases give it: the `tokenFile` exists but its `access_token` or `account_id` is empty, or the account is in `codex-accounts/settings.json` without `tokenFile` and without a login in Pi. An expired token is not this case: it keeps the last good reading and then shows an error.
- `subscription` passes only with the source `token-file` and real times with `Z` or `+hh:mm`. `periodEndsAt`, `providerCheckedAt` and `collectedAt` become epoch values. The state `unavailable`, a broken end time or a provider check more than five minutes in the future gives no date. The footer works out `cached`, `stale` and `past` at each paint. The period end never raises an alert or changes the state of the quotas. A snapshot without this field is valid.

**The route.** `◂ routed` needs an account name in the header `llm_provider-x-codex-account` of a gateway response, or `X-Codex-Account` of the router. The default routes of the gateway send none. `route ✗` and `stale` follow the routed account, else the last Codex account with a login, else the last Codex account. No other provider carries the route. Without a Codex account on the rows, `stale` goes to the last account and only the report shows the route. A route without an account and without a failure shows nothing.

### Anthropic and Copilot

| | Anthropic | Copilot |
| --- | --- | --- |
| Events | `tenantext:anthropic:status`, `tenantext:anthropic:refresh` | `tenantext:copilot:status`, `tenantext:copilot:refresh` |
| Window labels | `7d`, `opus`, `sonnet`, `fable` | `premium`, `chat`, `compl` |
| Other fields | Percentages, an ISO reset time, the source `pi`, the plans `free`, `pro`, `max`, `team`, `enterprise` | Percentages, counts, an ISO reset time, the source ID, the plan ID |
| No row | `absent`, or no valid window | `absent`, or no window, for example when every quota is unlimited |
| In the report | The freshness, the source, the plan, each window with its reset time | The same, with used against allowed |

An Anthropic snapshot `unknown` keeps the last good reading after a failed request, without an error.

### Google AI Ultra

The footer asks with `tenantext:google-ultra:refresh`. [The meter](google-ultra-usage.md) answers on `tenantext:google-ultra:status` with the percentage that is left, the reset time and the check time.

### OpenRouter

The footer sends `GET /api/v1/key` and `GET /api/v1/credits` with the key in the `Authorization` header.

| Value | How the footer gets it |
| --- | --- |
| Balance | `total_credits` less `total_usage` of the credits |
| Limit left | `limit_usd` less `spend_usd` of `data.effective_budget`, or by `remaining_usd`. Without that object, `data.limit` and `data.limit_remaining` |
| Amount | The balance. The limit left when there is no balance or when it is smaller |
| Fill of the chip | `min(max(amount, 0), 25) / 25` |
| Name | `left` for the balance, without a reset time. For a limit, the interval (`month`, `week`, `24h`) or `total`, with `resets_at` |
| Text after the chip | [The source of the amount](ops-footer.md#openrouter-money-left), with `(no balance)` when the credits gave none. It drops before the reset time |

The key is `OPENROUTER_API_KEY`, else the key of the provider `openrouter` from the model registry. The footer takes that one only when each model of the provider has the OpenRouter host as its base URL, because another host means a gateway key. It opens no login file. The key never goes into the shared file, the report or an error text.

| Case | Result |
| --- | --- |
| No key | No row and no request |
| `limit_usd` is null, or $0 | No row. For null, the footer does not ask for the balance |
| 401 or 403 | No row until the next poll |
| A failed request or an unknown form | The last reading stays for 15 minutes, or for the minimum lifetime when that is longer, then `stale` |

### The shared readings

All Pi sessions of a computer share one reading of a source, in `$XDG_CACHE_HOME/claude-pi-footer/` (default `~/.cache/claude-pi-footer/`), mode `600`. The file for OpenRouter is `openrouter-usage.json`.

- Before it asks, a session writes the time to `attemptAt`. A session asks only when the last time is 5 minutes old. Until then it takes the reading from the file.
- When it finds a time younger than 20 seconds and no reading, it reads the file again after 20 seconds.
- Each session asks one poll and 2 seconds after its last ask, one at a time. When it cannot write the folder, each session asks alone, once in 5 minutes.
- The OpenRouter file holds the times, the first 16 digits of the SHA-256 of the key, the limit, the spend, the reset interval and time, and the balance. A session with another key does not use it. A reading whose reset time has passed since the last `attemptAt` is due at once.

### OpenKnowledge and servr

| | OpenKnowledge | Servr |
| --- | --- | --- |
| Command, on the `PATH`, else in `~/.local/bin` | `okknow --json doctor` | `servr --json status` |
| At most once in | 5 minutes | 1 minute, one at a time |
| Stopped after | 30 seconds | 15 seconds |
| Fields that the footer reads | `state` | `state` and `url` |
| Where the command sends its request | Its configured server, with the login | `127.0.0.1` |

The footer sends no request for these two and shows no address or login. An unknown word, bad JSON or a failed run gives `Servr ✗ error`. The servr row is a terminal link (OSC 8) to `url`, only for an `http` or `https` URL without a user name, a password or a control character, and not without color. Herdr sends the links only while its mouse capture is off.

### Memory activity

The footer sees the memory tools of the agent, not the work that they start in the background. `agent_settled` calls `MemoryTracker.settle()`, which clears running calls and failed results of every memory source. It keeps good results and the advice `suggest wiki_retro`.

| State | Label | Next |
| --- | --- | --- |
| No operation | The published wiki status, or the OpenViking connection with `idle` | A tool start shows it as running |
| Running | `<operation> running`, with a count for more than one | The last running call ends |
| Returned | `<operation> returned` | A tool start or a later result replaces it |
| Failed | `<operation> failed`. The wiki shows `tool failed` in place of `active` or `status unknown`, and keeps `blocked`, `stale` and `warning` | A good result of the same source, or the end of the turn, clears it |

- While a call runs, the failure before it does not show, but a published error, warning or `stale` does. A call that fails beside others shows when no call of that source runs.
- Clearing a failure proves no connection.
- A successful `write` or `edit` or a reminder of the wiki gives `suggest wiki_retro`. A good `wiki_observe` or `wiki_retro` removes it, a failed one does not. It says nothing about the value of the work.
- The wiki row takes the model of the session when the wiki uses that one, else the published label. With its notices off, the wiki may publish none.
- The OpenKnowledge row counts `mcp__okknow__*` calls, and older `okknow_*` calls, direct or through the tool `mcp`.

### Who draws the context

The footer publishes `tenantext:ops-footer:ownership` with `{ active: boolean }` and answers `tenantext:ops-footer:query`. The widget of the context meter hides while the footer is active, and comes back in its earlier state after that. Pi has no way to ask who owns the footer, so the footer finds Powerline by the source of its commands and by the status key `powerline`.

## When the footer reads

- **Git.** It runs `git status`, the root lookup and the worktree list of the current folder, without a fetch. While the agent works, it polls at `gitCacheMs`, else every `gitIdlePollSeconds`. `agent_settled`, a new branch and `/ops-footer refresh` start a read at once, the end of a tool when the cache time has passed.
- All three commands run after a forced read, a new folder, a failure or 60 seconds, else only `git status`. One read runs at a time, and a request during it queues one more. Each process has a time and an output limit.
- A reading of Git stays fresh for the slower of the two poll times plus the time limit plus 1.5 seconds, so a normal poll shows no `stale`. A failed read keeps the last good values and their time, and the row shows the failure. Changes in other worktrees do not show, unless a source of the kind `work` sends them.
- **Events** of Pi change the agent state, the waiting prompt, the compaction, the model, the thinking level, the session name, the messages, the tools and the tree. Pi says only whether prompts wait, not how many, so the report says `pending` or `none`, and only a source of the kind `work` gives a number. It has no event for a retry, so the row says `working` until `agent_settled`.
- **Cost and tokens** count the assistant, nested tools, compactions, branch summaries and usage entries of the active branch. The cost is the reported one, not the bill of a subscription.
- **Drawing** starts no network call and no Git, and the rows are cached by width and state. Pi draws the full screen again for each request, so the footer asks only when a row at the last width changed. An idle footer asks about once a minute.
- **The end of the session** removes all listeners and timers and stops running Git processes. The footer keeps no history.

## Tests

Install the dependencies as in [Develop tenantext](development.md#tests), then run in `packages/tenantext`:

```bash
node --experimental-strip-types --no-warnings --test test/ops-footer.test.ts test/footer-memory.test.ts
npm test
npm run typecheck
```

The first command tests the widths, the adapters, the life of a session with mocks, and temporary Git repositories. `npm test` takes more than a minute.

This command prints the rows of both layouts at four widths:

```bash
node --experimental-strip-types scripts/footer-preview.ts --layout all
```

Not verified: a resize in Herdr on a phone or in full screen, streaming, compaction and a model change in a live session.
