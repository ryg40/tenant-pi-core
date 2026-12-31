# What OpenViking for Pi does at each event

This reference is for the maintainer. [The design](../DESIGN.md) has the reasons.

## Events

| Event of Pi | What `index.ts` does |
| --- | --- |
| `resources_discover` | Gives Pi the folder `skills/`, unless `mcpEnabled` is `false` |
| `session_start` | Starts [the start chain](#the-start-chain) and does not wait for it |
| `input` | Only with [sealing](secret-sealing.md): replaces secrets, or stops the message |
| `before_agent_start` | Waits for the start. Connects to the tools again when an earlier turn got none, once in each turn. Looks once for a waiting archive of the takeover. Notes the prompt for the recall, only when the user wrote it. Adds [text to the system prompt](#the-text-in-the-system-prompt) |
| `context` | Runs the recall of a new prompt, replaces the covered turns under takeover, and adds the memories |
| `tool_call` | Blocks a file tool with a `viking://` address, and fills in a missing `session` of `openviking_session_history`. Then sealing puts in the real values, but [some tools keep the references](secret-sealing.md#what-goes-to-the-server) |
| `tool_result` | Sealing first. Then adds a note to the result of a `bash` command with a `viking://` address |
| `turn_end` | Captures the branch. Under takeover, it also counts the tokens and can [move the boundary](#the-steps). Updates the status line |
| `session_before_compact` | Under takeover, tries to give Pi the summary. Else captures, commits unless `autoCommitOnCompact` is `false`, and Pi compacts |
| `session_compact` | Asks for the opening again: the profile, the overview of the newest archive with `resumeArchiveInject`, and the session-history note |
| `session_shutdown` | Closes the MCP connection. Then stores the state of the takeover, or captures and commits |
| `agent_end` | Drops the recalled text of the run |

With `enabled` off, the extension registers nothing. In a folder of `bypassSessionPatterns`, nothing goes to the server, and only the skills and the two rows on `viking://` addresses still act. With capture off, `turn_end` and `session_before_compact` do nothing.

The commits of the flow keep no messages back (`keep_recent_count: 0`). Between them, the server commits by itself at a number of tokens or after an idle time, by the policy that the flow sets on the session.

### The start chain

1. Start the MCP connection, at the same time as the next steps.
2. Remove old entries of [the other queue folders](../DESIGN.md#the-host-and-the-queue-hostmjs-decodemjs).
3. Make the session on the server, or find it. When neither works, the chain ends here; see [the next section](#when-the-server-does-not-answer).
4. Open the recall ledger, and read the boundary of a takeover from the branch.
5. Run the session start of the flow. With capture on, it tries to send the queue, at most 50 entries by default (`OPENVIKING_PENDING_REPLAY_LIMIT`). Then it gets the profile, the archive overview, and the session-history note.
6. Register the tools. A failure shows once, not with `logLevel` `"silent"`.

### When the server does not answer

Pi runs as usual, except with sealing on.

- **At the start.** Pi shows `OpenViking: failed to create session`, not with `logLevel` `"silent"`. Nothing is captured or queued for this session yet. The next prompt tries again. When it works, the capture also takes the turns that are missing.
- **At a prompt.** The request to the model goes out without fresh memories.
- **At the end of a turn.** The messages go into the queue on the disk. The next capture of this session, or a session start with the same server, account, user and auth mode, tries to send them, [also with another key](../DESIGN.md#the-host-and-the-queue-hostmjs-decodemjs). An entry is dropped when the server refuses it or it has no tries left, and after this try also when it is too old.
- **At a call of an OpenViking tool.** The call fails, and the model sees the error.
- **With sealing on**, [text stops](secret-sealing.md#when-the-server-cannot-seal).

### The text in the system prompt

- **The opening** of the last session start or compaction. Under takeover it has no archive overview, because the model gets that in the messages.
- **One line with the names of the tools** that are really registered. Without a tool, there is no line.
- **With sealing on, a paragraph on references.** For a new secret, the model also gets [a note](secret-sealing.md#what-goes-to-the-server) beside the prompt.

The session-history note comes after a compaction, and in a session that already has messages. It does not come for a fork, whose messages belong to the parent, and after `/reload` only when the branch has a compaction. It is left out with `mcpEnabled: false`, with an `OPENVIKING_PI_TOOLS` list without `session_history`, with capture off, or with `sessionHistoryPointer` `false`.

### The status

The status line shows missing tools (not with `mcpEnabled: false`), the entries of the last turn, and the limit for a commit. Under takeover it shows the covered turns and the waiting tokens against the limit. `/viking` shows the session, the tools, and under takeover the turns and tokens. `/viking commit` captures and commits. Under takeover it also moves the boundary, or says why not.

## Context takeover

It is off unless a settings layer sets `takeoverEnabled` or `OPENVIKING_TAKEOVER` does. [The settings](settings.md#context-takeover) have the defaults.

### The state

| Field | Meaning |
| --- | --- |
| `coveredThroughEntryId` | The boundary: the last Pi entry that the archive covers |
| `coveredUserTurns` | The covered user turns of the active context, only for display |
| `overview` | The overview of the archive behind the boundary |
| `pendingTokens` | The estimated tokens since the boundary moved last |
| `lastSeenUserTurns` | The user turns in the last `context` event, only for display |
| `syncedEntryCount` | The captured entries of the branch, for old checkpoints |
| `archiveUri`, `historyUri` | The archive and the folder above it, for the recovery note |
| `pendingArchive` | An accepted archive without its overview yet, with its frozen boundary |
| `captureGap` | The capture or the takeover saw that the delivery of a message is not certain |

The state is a Pi entry `ov-takeover`. It is written when the boundary moves, an archive waits, or a gap is found, and at the shutdown. It is not written in each turn, because each entry holds the overview. A start reads the newest entry.

An entry of version 0.4.1 or older has a number of turns in place of the entry id. The first `context` event finds the place in the old way and changes it into an id, or drops it when it no longer fits.

### The steps

1. `turn_end` captures the new entries and adds their tokens to `pendingTokens`.
2. At `takeoverTokenThreshold`, and with more user turns than `takeoverKeepRecentTurns`, an attempt starts.
3. One copy of the branch fixes the new boundary (the entry before the oldest kept user turn), the tokens, and the number of captured messages after it. Without anything new before the boundary, the attempt ends.
4. The queue of this session is sent. A message that failed for a time can go out now.
5. The commit runs with that number as `keep_recent_count`, and asks for Working Memory. The server must name an archive and confirm Working Memory.
6. The overview of this archive is read once. When it is not there yet, the archive waits: each later `turn_end` and the next `before_agent_start` read it once more, and there is no second commit.
7. With the overview, and with the boundary still in the active context, the boundary moves. Tokens that came in the meantime count for the next one.
8. The `context` event then replaces the covered turns with one user message, `[OpenViking Session Context]`. The covered `system` messages stay in front of it, and the kept turns follow unchanged. With `takeoverKeepRecentTurns` 0, the boundary is the end of the branch at the commit and counts from the next user turn on.

### At a compaction of Pi

Takeover sends the branch, archives all of it (`keep_recent_count: 0`), and reads the overview up to `takeoverOverviewPollMax` times, with `takeoverOverviewPollMs` between two reads. Then Pi gets:

```ts
{
  compaction: {
    summary: "[OpenViking Session Context]\n...",
    firstKeptEntryId,   // the one that Pi chose
    tokensBefore,
    details: { source: "openviking" },
  }
}
```

The summary can overlap the turns that Pi keeps. After a success, the boundary is empty.

With a gap, a waiting archive or a running commit, takeover leaves the compaction to Pi at once. After a failed attempt, the state stays as it was, except that an accepted archive or a gap is remembered. Pi can still cancel its own compaction, and the boundary must then still hold.

### The recovery note

The summary in a request and at a compaction ends with a note on how to read the archive: its address, `openviking_list`, and `openviking_read` with pages. It says that the archive holds captured messages and not the unfiltered session. It comes only when both tools are active. It is added after the overview is cut to `takeoverOverviewBudget`, so the budget cannot remove it.

### When a takeover step fails

| Failure | What happens |
| --- | --- |
| The queue of this session is not empty | No commit. The boundary stays |
| A message of the session waits for another server, account, user or auth mode, or for no known one | No commit until it is sent, or until a session start removes it after the age limit |
| The server refuses a capture, also because of the key; then a later capture can still send the turns. Or a message is refused, cannot go back into the queue, or has no tries left when takeover sends the queue | `captureGap`: no new archive in this session, and Pi compacts by itself. An existing boundary stays in use |
| A session start or a capture drops a message from the queue | Takeover does not notice it |
| The commit fails, is skipped, or names no archive | The boundary and the tokens stay |
| The server does not confirm Working Memory for the commit | The same. A compaction goes back to Pi |
| The overview is not ready | The archive waits, as in step 6 |
| The archive is final (`.done` or `.failed.json`), and a last read finds no overview | The archive is dropped and its tokens are used up, so the next one needs new tokens. The boundary stays |
| Too little time is left in the handler | The commit waits for a later turn |
| The boundary left the active context while the archive waited | The archive is dropped without a read |
| The boundary is not in the active context: another branch, or a compaction | The whole context goes out. The boundary stays for a return to that branch |
| A step fails at a compaction | Pi compacts by itself |

## Limits

| What | Limit |
| --- | --- |
| A handler of the flow | 25 seconds, at shutdown 3 seconds |
| All takeover steps in one handler, with the capture | 25 seconds (`HANDLER_BUDGET_MS`), checked between the steps, so a request can end later |
| Least time for a commit | 10 seconds, of which 5 are kept for one read of the overview. The queue gets what is left before that |
| Sending the queue before a commit | 10 seconds, or `OPENVIKING_PENDING_DRAIN_BUDGET_MS`, and never more than the handler has. Checked before each batch, not during one |
| A request of `client.ts` | 10 seconds by default. The creation of the session, each read of an archive and `/health`: 5 seconds. A request for sealing: 30 seconds. A commit of the takeover: the time left in the handler, less 5 seconds |
| MCP: the connection and the list of tools together | 5 seconds |
| MCP: a tool call, with a new connection when needed | `mcpToolCallTimeoutMs`, 60 seconds by default |
| The text of one tool result, all blocks together | 50 KiB and 2,000 lines |

A cancel ends only the wait: a write on the server can still happen. A change of the server address or of a header opens a new connection at the next call. Closing it is enough, because the MCP endpoint of OpenViking keeps no session. Pi gets text and images. Each other block becomes a line of text, and structured text that repeats the normal text is dropped. A failed tool is an error for Pi.
