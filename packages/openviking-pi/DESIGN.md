# Design of OpenViking for Pi

This page tells the maintainer of the extension which file does what, and the reasons that the code cannot give. It comes from the OpenViking project and has changes of the kit.

- [The reference](docs/behavior.md) has the events of Pi, the state of a takeover, the time limits, and each failure.
- [The README](README.md) is for users: the install, and what goes to the server.
- [Maintain the copy](docs/maintenance.md) names the source and the changes of the kit.

## The parts

The extension gives a Pi session a lasting memory on an OpenViking server. With context takeover on, OpenViking also keeps the older part of the conversation. Takeover is off by default.

Three paths lead to the server:

- **The shared flow**, `shared/flow/`, does the capture, the commits, the recall and the opening of a session.
- **REST requests of its own** make the session, serve the takeover (its commits and archives), and serve the sealing.
- **The tools of the model** use the official MCP client over Streamable HTTP.

`shared/` is a generated copy. Do not edit it: [the script and its source](docs/maintenance.md#the-source) make it again. So the recall, the capture filter, the profile, the queue on the disk, the settings, the login and the folder patterns behave the same in every plugin. Only what belongs to Pi is written here: how a branch becomes messages, how a request of Pi is changed, and how the state survives `pi -c`.

| File | What it does |
| --- | --- |
| `index.ts` | The entry: the event handlers and the command `/viking` |
| `config.ts` | The settings, the login and the peer of the workspace |
| `client.ts` | The HTTP client for the REST API |
| `host.mjs` | Tells the shared flow what the events of Pi mean |
| `decode.mjs` | Turns a branch of Pi into turns, and finds the capture position |
| `recall.ts` | Puts the recalled text into each request |
| `takeover.ts` | Connects the takeover to Pi |
| `tools.ts` | Registers the tools of the server in Pi |
| `lib/takeover-core.mjs` | The logic of the takeover, without I/O |
| `lib/mcp-bridge.mjs`, `lib/mcp-result.mjs` | The MCP connection, and its results in the form of Pi |
| `lib/recall-ledger.mjs` | The record of the recalled text of each prompt |
| `lib/capture-utils-local.mjs` | The capture rules of the fork: text and tool parts, tool results, removal of credentials |
| `lib/pending-destination.mjs` | The queue folder of each server, account, user and auth mode |
| `lib/seal-adapter.mjs` | [Secret sealing](docs/secret-sealing.md) |
| `lib/uri-guard-adapter.mjs` | Applies the decision of the flow on a tool call |
| `scripts/`, `tests/` | The doctor, the setup and the live test; the tests for `node --test` |

Pi loads the TypeScript files directly, through jiti. A module that TypeScript imports has a declaration beside it. The bridge and the tools can be tested without Pi.

## What earlier integrations taught

- **OpenClaw** recalled for the present prompt, before the answer, and committed at a number of tokens. This extension does both.
- **The Claude Code plugin** had the most use. From it come the removal of injected blocks before the capture, the tool inputs without the raw outputs, the ranking by score, the commit before a compaction, and the return to an earlier session.
- **Hermes** recalled for the prompt before the present one. The first turn of a session then got nothing, and a new topic got the wrong memories.

## Settings and login (`config.ts`)

Every setting is declared in `shared/config-schema.mjs` and read through the same layers as in the other plugins. The extension has no settings file. It once had one with exactly the default values, and nobody could tell a choice of the user from a default.

`resolveConnection("pi")` gives the server address, the key, the account, the user, and the auth mode. The auth mode decides whether account and user go out automatically.

The peer is resolved in two steps, on purpose. `resolvePluginPeerId` takes the id from the settings. `resolveEffectivePeerId` maps it to the workspace. It also gives `legacyPeerId`, the id from before the Git rule, because the recall must still find memories under it.

Two old names stay because setups use them: `bypassPatterns` for `bypassSessionPatterns`, and `OV_DEBUG_LOG` for `OPENVIKING_DEBUG_LOG`. `EXTENSION_VERSION` comes from `package.json` and goes into the `User-Agent`.

## The HTTP client (`client.ts`)

No request throws. Each one returns `{ ok, result, status, error, traceId }`, and a failed connection has the status `0`. With the trace id you find the request in the log of the server. One method does throw: `readArchiveOverview`, for each failure other than `404`, so that the takeover can log a failed read apart from an archive that is not ready.

The headers are made for each request: `Authorization: Bearer` with a key, `X-OpenViking-Actor-Peer` for the peer, the `User-Agent`, the headers in `OPENVIKING_EXTRA_HEADERS`, and `X-OpenViking-Account` and `X-OpenViking-User` automatically only in the auth mode `trusted`.

The client has methods only for the takeover, and `fetchJSON` for the rest. Search, reading and files belong to the model, which reaches them over MCP. A second way to the same functions would drift away from the first.

## Recall (`recall.ts`)

`before_agent_start` only notes the prompt. The first `context` event of the run asks the server. Pi has shown the message of the user by then, so a slow recall delays the request to the model and never the screen. Later requests of the same run use the same text again.

**The request must begin with the same bytes in every turn.** Else the prompt cache of the provider misses. So each older prompt gets exactly the text that the recall ledger recorded for it, and only the newest prompt gets fresh text. The ledger keeps the last 500 of a session, and `recallLedger: false` turns it off. The key of a record is the entry id of Pi with a hash of the original message, because an entry id survives a compaction and a change of the branch, and a number of a turn does not. When Pi gives no entry ids, the newest prompt still gets its memories, but nothing old is added and nothing is recorded. A message that already has `<openviking-context` never gets a second block.

## The host and the queue (`host.mjs`, `decode.mjs`)

The session id on the server is `pi-<session id of Pi>`. Pi has no transcript file, so the handlers pass `getBranch()`, and each message entry becomes one turn with its entry id. The capture position therefore survives a restart, a compaction and a change of the branch. A fork has a new session id and starts from its own state. Progress of version 0.4.x is read once from the old entries `ov-capture`, or on a branch that is no fork from `ov-takeover.syncedEntryCount`.

**One queue folder for each destination.** An entry of the queue does not name its server. So `config.ts` gives the flow a folder `to-<16 hex digits>` for each server address, account, user and auth mode. When one of these changes, the new destination does not get the waiting text. A change of the key alone keeps the folder: with a key of another user, the old text goes out as text of the new user. Before such a change, also set `account` and `user`, or delete [the waiting text](../../docs/guides/memory-openviking.md#text-that-waits-for-openviking). At the start of a session, `index.ts` also removes entries over the age limit from the other folders and from the queue folder itself.

State and locks of a session are files in `~/.openviking/hook-state/pi/`.

## takeover.ts

Takeover makes OpenViking the keeper of the older conversation. Pi keeps the recent turns, and the model gets the overview of an archive in place of the rest. `takeover.ts` only gives the inputs and outputs. The logic in `lib/takeover-core.mjs` is pure, so that the unit tests can cover it. [Its reference](docs/behavior.md#context-takeover) has the steps, the state and [each failure](docs/behavior.md#when-a-takeover-step-fails).

**Only takeover commits.** With takeover on, the flow gets the thresholds 0 for the commits of the server and does not commit before a compaction or at the end. A second commit would archive turns that no boundary covers.

**The boundary is an entry id.** Pi shows the same session in two forms. `getBranch()` has every entry: also the state entries of the takeover, model changes, and what a compaction took away. The messages of the `context` event have none of these. A number of turns or a hash of the last message would point to different places in the two forms. An entry id names the same entry in both. So the code counts only on the form that Pi builds the context from (`projectContextEntries`): after the last compaction its kept entries and all that follows, without the entries that a context edit removed. It finds the first kept user turn in the messages by its time, because other extensions can change the content but leave the time.

**Doubt never removes text.** What stands between the boundary and the next user turn is in no archive, so it stays: a part of a run after a commit with `takeoverKeepRecentTurns` 0, or a branch summary of `/tree`. When the two forms do not fit together, nothing is cut. When the boundary is not on the present branch, the whole context goes out, and the boundary waits for a return to that branch.

**It never takes an older overview.** It reads `<archive_uri>/.overview.md` of the archive that this commit made. The newest overview of the session could describe another part of the conversation.

**It does not wait in a turn.** Pi hosts end a handler after 30 seconds: omp drops its result and lets it run on. So each handler gives the takeover 25 seconds from its own start. A summary usually needs longer, so the next turns look again. Only the compaction waits for it, because Pi needs its summary at that moment.

**The server's marks decide when an archive is final.** `.done` comes last, after the summary or without one, and `.failed.json` after a failure. A task record of the server expires, these files do not.

**The system messages stay.** From Pi 0.86, the messages hold the system prompt, the tools and later changes of both. The overview stands for the conversation, never for these. So each `system` message before the boundary stays in its order, and one in the kept part stays in its place. Pi 0.87 checks the tools at each request, so the kept ones make no double. Older versions have no such messages.

**The overview keeps its bytes.** Its time comes from the first kept message, so the request is the same between two commits and the prompt cache works.

**A failed compaction goes back to Pi.** The handler then returns nothing, and Pi compacts by itself. A session must never stay without a compaction.

## The MCP tools (`tools.ts`)

The official client does the protocol. The small bridge has one connection, with the same headers and peer as the recall. So the key also goes to its address, `/mcp` of the server or `OPENVIKING_MCP_URL`. It does not use the shared stdio proxy.

- **The catalog comes from the server.** `tools/list` gives names, descriptions and schemas. There is no list and no repair rule by hand that could go out of date.
- **The check comes before Pi.** Pi can change a value or drop an optional `null`. So `prepareArguments` checks the arguments against the unchanged schema first. Valid arguments go on as they are.
- **The tools stay fixed for the session.** Pi has no `unregisterTool`, and a change would rewrite the tool part of the system prompt and lose the prompt cache. For the same reason the tools add no text to the prompt themselves: one line of the extension names them.
- **A failed call is never sent again.** It could have been a write. Only the connection is made new for the next call. An error of the tool or of the protocol keeps the connection.
- **A failure of MCP stops nothing else.** Recall, capture and takeover go on.

The extension sets a mark of its own, so that another OpenViking extension can stand down. It removes the mark at shutdown, also at a reload, and a start that is still running cannot set it again or register tools.

[The MCP client](docs/maintenance.md#the-mcp-client) has its fixed version and the warning on redirects.

## The entry (`index.ts`)

**The start does not hold up Pi**, because it can need some seconds with a remote server. `session_start` begins it and does not wait. `before_agent_start` waits for the same start, so the first turn still has its profile and memories. A session that goes on with `pi -c` has no `session_start`, so this is its only start.

**A folder in the bypass list sends nothing to OpenViking.** It has no session, no tools and no sealing. The start makes no health check. Only sealing asks `/health`.

**The session-history note stays.** After a compaction or a resume, a note names the session and the tool `openviking_session_history`. It is in the system prompt of every later turn, because a note for one turn would be lost in the next. A compaction in the middle of a run cannot change the system prompt of that run. So for the rest of the run, the note stands behind the summary.

**The guard for `viking://` addresses.** `read`, `grep`, `find`, `ls`, `write` and `edit` cannot open such an address, and the model would lose turns on it. The extension blocks the call and names the right tool with a call that the server accepts. Two limits are on purpose:

- For `edit`, only `path` is looked at. The new text of an edit may mention an address.
- `bash` is not blocked, because an address in a command is often data. The result gets a note instead, which says that the model can ignore it.

The pattern of `grep` is a search text and no path. A tool without a hint in `host.mjs` is never blocked, so the OpenViking tools need no exception.

## Three more decisions

**The opening has the text of the profile, and only a list of the other memories.** `shared/profile-inject.mjs` puts the text of `profile.md` and of the peer's profile, shortened when it is long, into the system prompt. So this text goes to the model, and unless `skillCatalog` is `false`, the names and short descriptions of the server's skills. Preferences and entities are only names, each with at most 200 characters of the server's summary. This list has a size limit, and does not go out of date as copied text does. The recall fetches the content.

**The capture works on whole turns.** A turn has the wish of the user and the result together, and a memory needs both. A single tool call has neither. So `tool_call` serves only the guard and the sealing.

**The token estimate counts Chinese, Japanese and Korean text higher.** `estimateTokens` takes 1.5 tokens for a character from U+3000 on, and a quarter for each other one. Four characters for one token would count such text four to six times too low. The estimate is a little too high for it, the safe side for a budget.

## The tests with a real Pi

`tests/takeover-session-manager.test.mjs` runs the logic with the real `SessionManager` of Pi: state entries between turns, a compaction, and `/tree` away and back. It looks for Pi in a local or global install, or where `PI_SESSION_MANAGER` points. Without one, it is skipped.

The live test is by hand, with a real Pi, server and model.

Warning: set `E2E_LLM_BASE_URL` to your model server. Without it, the script sends the prompts and the model key to the default address of the upstream project. This key is `E2E_LLM_API_KEY`, or else `SUPER_RELAY_API_KEY`. The server in `OPENVIKING_URL` gets the conversation and `OPENVIKING_API_KEY`.

Start `scripts/e2e-live.sh` in a shell without `OPENVIKING_BEARER_TOKEN`, `OPENVIKING_MCP_URL` and `OPENVIKING_EXTRA_HEADERS`: they can send another login, or the test login to another server. Its variables stand at the top of `scripts/e2e-live.mjs`.

By default, it checks that the native history of Pi stays. With `E2E_TAKEOVER=1`, it checks the takeover with a very low threshold in three turns: the last request of the third turn has `[OpenViking Session Context]` and no longer the long filler text of the first turn, and the model called `openviking_list` and `openviking_read`. A wrong final answer gives only a warning.
