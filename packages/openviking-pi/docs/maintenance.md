# Maintain the OpenViking copy

This page is for the maintainer of the kit: where the code comes from, what the kit changed, and why. A user of the kit needs only [the README](../README.md). To take a new version, follow [the refresh steps](../../../docs/guides/memory-maintenance.md#refresh-the-vendored-copy).

## The source

The kit vendors `examples/pi-coding-agent-extension` version 0.4.42 from the OpenViking fork at tag `portable-v0.10.0`, commit `145ad19b451aaf0e08fd6ddbd00795ab6ff5396f`. The fork records upstream base `v0.5.9` (`bcb3127477e645ac2d3198b7ece9f1f28a9520b2`) in `scripts/upstream-base`.

- The script `sync.mjs` of the fork makes `shared/` from `examples/agent-hook-plugin/lib/` and `skills/` from `examples/skills/`.
- The license is Apache-2.0, from `examples/LICENSE`. The root of the OpenViking repository uses AGPL-3.0.
- In `DESIGN.md` and in comments, issue numbers and paths below `examples/` are those of OpenViking.
- Pi loads `index.ts` directly, with no build step.
- The fork has the user guide `docs/en/agent-integrations/11-pi.md`, the shared behavior in `16-capability-reference.md` beside it, and the shared settings in `docs/en/configuration/02-client.md`. `docs/en/guides/working-memory-default-off.md` says how to turn on Working Memory again on a server.

## What the kit changed

These files differ from the fork after `sync.mjs`:

| Files | Change |
| --- | --- |
| `README.md`, `docs/` | Written for the users of the kit |
| `package.json`, `package-lock.json` | The exact version of the MCP client and newer dependencies. JSON has no comments, so only this row records it |
| `index.ts`, `tools.ts` | Recall only for prompts of the user. The tool list `OPENVIKING_PI_TOOLS`. No session-history note when that list has no `session_history` |
| `config.ts` | Archive summaries on resume by default, the type of the tool-call timeout, the queue folder of the destination |
| `lib/pending-destination.mjs`, `lib/pending-destination.d.mts` | New: a queue folder for each server address, account, user and auth mode. `config.ts`, `index.ts`, `takeover.ts` and the doctor use it, and `DESIGN.md`, `docs/behavior.md` and `skills/ov-memory-doctor/reference.md` describe it. The queue code in `shared/` is unchanged |
| `DESIGN.md` | Rewritten: the reasons, the default of takeover and the file list of this copy. `docs/behavior.md` has the events, the limits and the failures |
| `shared/config-schema.mjs`, `shared/mcp-proxy-config.mjs`, `shared/mcp-proxy-config.d.mts`, `lib/mcp-bridge.mjs` | The setting `mcpToolCallTimeoutMs` |
| `shared/doctor-core.mjs` | Finds a root key error with a text search in any case. Checks and reads each file through one descriptor. No part of a key in the JSON report |
| `shared/setup-wizard.mjs` | Private backups, and a check for changes by others before the file is replaced in one step |
| `shared/workspace-config.mjs` | Checks the path of the workspace file and limits the read from the open file |
| `skills/ov-experience-memory/SKILL.md` | A stop rule: after an empty or missing first result, a busy server or an open circuit breaker, no more Experience searches in that session |
| `skills/openviking-memory/SKILL.md`, `skills/openviking-skills/SKILL.md`, `skills/ov-memory-doctor/SKILL.md` | The tools that a pane of the kit has. The doctor skill also starts with `--json --offline` and names the finding that is expected in the kit |
| `tests/config.test.mjs`, `tests/handshake-once.test.mjs`, `tests/local-fork.test.mjs`, `tests/mcp-bridge-config.test.mjs`, `tests/session-history.test.mjs` | The local helper for a test home. Cases for changes by others during setup, user events, timeouts and the destination of queued text |
| `tests/takeover-drain.test.mjs` | The queue folder of one destination |
| `tests/doctor.test.mjs`, `tests/mcp-bridge.test.mjs`, `tests/mcp-tools.test.mjs` | Cases for removed credentials, the tool-call timeout and the tool list |
| `tests/lifecycle.test.mjs` | New: Pi session tests |

## Local fork: differences

The fork itself differs from upstream OpenViking in these points:

- **Takeover stays off.** `loadLocalConfig` in `config.ts` turns takeover on only when a settings layer or `OPENVIKING_TAKEOVER` says so. The shared default is off too since upstream v0.5.0, so the result is the same today. The guard holds when that default changes. `loadConfig` stays equal to the shared loader.
- **Tool results.** They are captured only with `captureToolResults`, and credentials are removed (`lib/capture-utils-local.mjs`, used by `decode.mjs`). Only ordinary text and tool parts that the shared code knows are captured. The shared flow itself captures every tool part.
- **`captureMode: "keyword"`** looks at each turn alone. The shared flow keeps or drops a whole batch by the messages of the user. The check also uses the filter for short answers, and cuts the text only for the check.
- **Old checkpoints.** On a branch that is no fork, old `ov-sync-watermark` entries become the capture position (`decode.mjs`). `ov-capture` entries go first, and a forked session captures its own history. `ensureSession` in `index.ts` makes or reads the session with `auto_create`. When the server can do neither, nothing is captured or queued.

That `captureMaxLength` and the filter for short answers do not act on the normal capture comes from upstream.

## The MCP client

The version is exact, `2.4.0`, to repair [GHSA-6prh-2h8m-c8cw](https://github.com/advisories/GHSA-6prh-2h8m-c8cw). Its default blocks a redirect to another scheme, host or port, so that identity headers, session ids and tool arguments do not go there.

Warning: do not set `redirectPolicy: 'follow'`. It opens the fault again.

`tests/mcp-redirect-security.test.mjs` checks this with invented credentials and a local HTTP server. A new version of the OpenViking server does not update the client of an installed extension.

## The upstream installer

Do not use these in the kit. They are for an install without the kit:

- The installer `curl -fsSL https://openviking.ai/install | bash`, on Windows (Beta) `irm https://openviking.ai/install.ps1 | iex`, and `install.sh --harness pi` in a checkout of OpenViking. They copy the extension to `~/.pi/agent/extensions/openviking`, where Pi finds it by itself. With the module of the kit too, Pi would load it twice.
- The doctor looks for that copy. So its section "Plugin install" always reports a missing extension in the kit.

Not verified: the address of the installer was not opened for this page.
