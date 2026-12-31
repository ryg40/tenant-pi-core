# The settings and the tools of OpenViking for Pi

Look up a setting, a tool or the command `/viking` here. To install the module, read [the README](../README.md).

## Where a setting goes

Write a setting into `~/.openviking/ovcli.conf`, beside the server and the key. The section `plugin` counts for each OpenViking plugin on the computer. The section `plugin.pi` counts for Pi and wins over `plugin`:

```json
{
  "url": "http://127.0.0.1:1933",
  "api_key": "your-api-key-here",
  "plugin": {
    "pi": {
      "enabled": true,
      "autoCapture": true,
      "takeoverEnabled": false
    }
  }
}
```

Most settings also have an `OPENVIKING_*` variable, which wins over all files. Set it in the shell that starts Pi. The `.openviking/config.json` or `config.local.json` of a repository wins over `ovcli.conf` without a question, for example for `autoCapture`, `autoRecall` and `bypassSessionPatterns`. A change counts from the next start of Pi. [The OpenViking facts](../../../docs/guides/memory-reference.md#openviking) have the whole order of the layers. [`shared/config-schema.mjs`](../shared/config-schema.mjs) declares every setting with its default, its limits and its variable. The extension has no settings file of its own.

To write the server and the key with questions, run `node <clone>/packages/openviking-pi/scripts/setup.mjs`, with the folder of the kit for `<clone>`. It shows the changes, asks before it writes, and makes a private backup of the file.

## Capture, recall and logs

| Setting | Default | Effect |
| --- | --- | --- |
| `autoCapture` | `true` | Sends each turn. The old name `syncTurns` still works |
| `captureMode` | `"semantic"` | `"keyword"` keeps a turn only when its own text has a word such as "remember" or "decided". It drops slash commands. A turn that it keeps goes out whole. With takeover on, each turn goes out |
| `captureToolResults` | `false` | Sends the output of tools too, up to `captureToolMaxChars` for each |
| `commitTokenThreshold` | `100000` | The server commits the session at this number of waiting tokens. Not used with takeover on |
| `recallLedger` | `true` | See [the recall ledger](#the-recall-ledger). Variable: `OPENVIKING_RECALL_LEDGER` |
| `mcpEnabled` | `true` | `false`: no tools and no skills of OpenViking. Recall, capture and takeover go on. It has no variable |
| `mcpToolCallTimeoutMs` | `60000` | The time for one tool call, with a new connection. Variable: `OPENVIKING_MCP_TOOL_CALL_TIMEOUT_MS`. Other requests use `timeoutMs` |
| `logLevel` | `"error"` | `"silent"`, `"error"` or `"info"` |
| `debugLogPath` | `""` | Writes debug records as JSON Lines to this path. Variable: `OPENVIKING_DEBUG_LOG`, or the old `OV_DEBUG_LOG` |

- **Credentials.** The extension removes common credential fields, Bearer values and arguments such as `--api-key` from tool inputs and outputs. This is best effort: other forms, such as JSON inside a longer text, pass. So `captureToolResults` stays off by default.
- **What is captured.** Only ordinary text and the tool parts that the extension knows. It drops each other block, for example an image, and some added text, such as a time at the start of a line. Credentials in your text and the answers stay. By default, short answers such as `ok`, slash commands and long text go out too: `captureMaxLength` does not cut them.

### The recall ledger

The extension adds memories to the prompt only on the way to the model, not in the session file of Pi. Without the ledger, an earlier prompt would lose its memories in the next request, and the prompt cache of the provider would miss. So the ledger keeps the added text of each prompt in `~/.openviking/pi-recall-ledger/<session>.json` and adds it again. A lost ledger costs one cache miss.

The search always uses the present prompt. The memories are in the same turn.

## Context takeover

With takeover on, OpenViking replaces the older part of the conversation with its own summary. It is off, and Pi compacts the session, unless you set `takeoverEnabled` or `OPENVIKING_TAKEOVER`.

The extension commits the session on the server and waits for the summary of that archive. Only then does the model get the summary, as a message `[OpenViking Session Context]`, in place of the older turns. The newest turns stay as they are.

- A turn does not wait for the summary. The extension looks again at each later turn.
- When a message can never reach the server, takeover stays off for the session.
- The summary names the archive, so the model can read the older messages with `openviking_list` and `openviking_read`. The archive can differ from the session of Pi, because the capture removes and filters text.

| Setting | Default | Effect |
| --- | --- | --- |
| `takeoverEnabled` | `false` | Variable: `OPENVIKING_TAKEOVER` |
| `takeoverTokenThreshold` | `30000` | The number of sent tokens that starts a commit |
| `takeoverKeepRecentTurns` | `3` | Your newest turns that stay whole |
| `takeoverOverviewBudget` | `3000` | The size of the summary, in tokens |
| `takeoverOverviewPollMs` | `2000` | The time between two reads of the summary when Pi compacts |
| `takeoverOverviewPollMax` | `15` | The number of these reads, at most 25 seconds in all |

[The design](../DESIGN.md#takeoverts) has the details and what happens at each failure.

## Session start and folders

- **The profile.** At the start of a session, the extension asks for your profile and adds it to the system prompt of each turn.
- **`resumeArchiveInject`.** The kit sets it to `true` unless you set it. With takeover off, the newest summary of the session then comes with the profile after a resume or a compaction.
- **`bypassSessionPatterns`.** In a folder that matches, the extension does not touch OpenViking: no capture, no recall, no tools and no sealing. `*` stops at a `/`, and `**` does not. So a plain path does not match the folders below it. Write `"/tmp/scratch**"` for a whole tree. The variable takes commas between folders, no JSON.

## Tools

At the start of a session, the extension asks the server for its tools and gives each one to Pi as `openviking_<name>`. The tools stay the same until the next session. Connection and list have 5 seconds together.

- **`OPENVIKING_PI_TOOLS`** limits the tools: a list of names without the prefix, for example `OPENVIKING_PI_TOOLS=find,read,search,remember,rule_search,list`. Unset or empty gives all. An unknown name is no error, only a line in the debug log. The `herdr` skill of the kit sets it for [each pane that it starts](../../tenantext/skills/herdr/SPAWN.md#smaller-session-starts).
- **A `viking://` address in a file tool.** The extension blocks the call of `read`, `grep`, `find`, `ls`, `write` or `edit`, and names the OpenViking tool to use. Keep `read`, `grep`, `glob`, `list`, `write` and `edit` in your list when the hint shall name a tool that exists.
- **Do not connect the same server twice**, for example in `mcp.json` or with `pi-mcp-adapter`. Each tool would then show under two names.

One server returned these tools. `/viking` shows how many yours has:

| Tool | What it does |
| --- | --- |
| `openviking_find` | Searches memories, resources and skills, and gives a ranked list |
| `openviking_search` | Searches deeper, with the session as context. `mode="context"` gives one finished text |
| `openviking_read` | Reads the full text of files, by lines with `offset` and `limit` |
| `openviking_list`, `openviking_tree` | Show a folder, or the whole tree below it |
| `openviking_grep`, `openviking_glob` | Search in the files, or for file names |
| `openviking_download` | Gives a one-time address for the original bytes of a file, for `curl` |
| `openviking_remember` | Stores messages in a session of their own and starts the extraction of memories at once |
| `openviking_write`, `openviking_edit` | Write text to a file, or replace an exact text in it |
| `openviking_add_resource` | Takes in an address, a repository or a local file. For a local file, the server gives a one-time address, and the model sends the file there with `bash` |
| `openviking_list_watches`, `openviking_cancel_watch` | Show and cancel the tasks that read a resource again |
| `openviking_forget` | Deletes the one address that it gets, for good |
| `openviking_health` | Checks the server |

A server with `rule_search` also gives `openviking_rule_search`: it finds rules for a planned action. `rule_probability_threshold` is `0.65` by default. When not all rules fit, the result says `delivery.complete=false`, with an address for the rest when there is one. Read the rest before you act.

- **Limits.** A text result has at most 50 KiB and 2,000 lines. Rules are cut only between two whole rules.
- **Calls.** The extension checks the arguments against the schema of the server. It fills in only a missing or empty `session` of `openviking_session_history`. It never repeats a failed call by itself. A cancel ends only the wait: a write that the server accepted stays. It reads the key and the address again before each call.
- **Redirects.** A tool call follows no redirect to another scheme, host or port. When your server has one, set the final address in `OPENVIKING_MCP_URL`. That address then gets your key at each start of a session, and the tool calls, but no turns or recall.

The extension also brings the skills `openviking-memory`, `openviking-skills`, `ov-experience-memory` and `openviking-rule-search`, which tell the model when to use a tool, and `ov-memory-doctor`.

## The command `/viking`

`/viking` shows the session, the number of tools, or why there are none. `/viking commit` commits the session now.
