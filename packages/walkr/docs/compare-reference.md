# Commands and request format of Compare

This page lists the commands of `walkr-compare`, the fields and limits of a create request, and the saved record. [Compare](compare.md) has the steps, and [HTTP interface](http.md) has the routes.

## Commands

```sh
walkr-compare create /absolute/request.json
walkr-compare create -                                       # the JSON request on standard input
walkr-compare open [<session-id>]
walkr-compare list
walkr-compare view <session-id>
walkr-compare wait <session-id> [--timeout <seconds>]
walkr-compare received <session-id>
walkr-compare outcome <session-id> /absolute/outcome.json     # { actionId, summary }
walkr-compare outcome <session-id> -                          # the JSON request on standard input
walkr-compare --here <command> ...                           # run on this computer; ignore the key remote
walkr-compare close                                          # optional Sheprd link only
```

`walkr compare ...` runs the same commands.

| Command | What it does and prints |
| --- | --- |
| `create` | Saves a session and prints `{ sessionId, replay, status, url }`. With a [public origin](remote.md#a-public-origin-behind-a-reverse-proxy), it adds `localUrl`. With the [Sheprd link](server.md#sheprd-link-optional), it adds `sheprd`. |
| `open` | Prints the private page address of this server run. It opens no browser. |
| `view` | Prints one record. It sends no receipt. |
| `wait` | Reads the session each 500 ms until the result or the timeout. The default timeout is 240 seconds, the maximum 3600. It prints `{ status: "ready", sessionId, receivedAt, result }` or `{ status: "timeout" }`. |
| `received` | Sends only the receipt and prints `{ sessionId, receivedAt }`. Use it after you read a result with `view`. |
| `outcome` | Saves what the agent did with the result. It works once, after the submit. |

**The receipt.** Before `wait` prints a result, it sends the receipt, which the page shows. The receipt is saved one time, so a later `wait` prints the same `receivedAt`. On a timeout, `wait` sends nothing and exits 0.
When the receipt fails, for example on an older server, after a network fault or without a valid ISO time in the answer, `wait` still prints the result and exits 0. The JSON then has `"received": false` in place of `receivedAt`, and standard error has the cause.

| Exit code | Cause |
| --- | --- |
| 2 | `open` with a session ID that is unknown or not valid |
| 3 | [Remote mode](remote.md#remote-mode): the call did not reach the remote host, or its answer was lost |
| 1 | Every other failure, for example `received` for an open session (`INVALID_TRANSITION`) |

## Create request

This example shows each field. The contents are cut. [Compare](compare.md#make-a-comparison-with-the-command) has a short request that runs as it is.

```json
{
  "actionId": "compare-dlq-1",
  "workflow": "cfn-options",
  "title": "Add a dead-letter queue to the order stack",
  "brief": "Compare ways to add a dead-letter queue.",
  "clarifications": [{ "question": "How must the options differ?", "answer": "By cost" }],
  "repo": { "name": "my-app", "revision": "3bc9b6c" },
  "herdr": { "workspace": "my-app" },
  "source": { "label": "Current text", "format": "text", "content": "The original text of a text revision." },
  "recommended": "b",
  "nextRounds": [
    { "roundId": "cheaper-b", "label": "Refine B for cost", "summary": "B with one alarm less",
      "preview": { "format": "text", "content": "Queue: order-dlq\nAlarm: queue depth over 10\nNo alarm on message age" } },
    { "roundId": "mix-a-b", "label": "Mix A and B" }
  ],
  "previous": { "sessionId": "20261122T090000Z-0123456789ab", "roundId": "mix-a-c" },
  "options": [
    { "optionId": "a", "label": "A: queue only", "summary": "+1 resource", "format": "html", "content": "<!doctype html>...A..." },
    { "optionId": "b", "label": "B: queue and alarm", "summary": "+2 resources", "format": "html", "content": "<!doctype html>...B..." }
  ]
}
```

The server refuses an unknown field and a value outside these rules with `INVALID_REQUEST`, or `INVALID_ID` for an ID, and saves nothing. The whole request has at most 8 MiB.

| Field | Needed | Rule |
| --- | --- | --- |
| `actionId` | Yes | Names this request, see [Repeat a request](#repeat-a-request) |
| `workflow` | Yes | 1 to 64 lowercase letters, digits or hyphens |
| `title`, `brief` | Yes | Text, at most 200 and 8000 characters |
| `options` | Yes | 2 to 4. Two options with the same content are refused. |
| `optionId` | Yes | 1 to 64 letters, digits, dots, underscores or hyphens |
| `label` of an option or a next round | Yes | At most 200 characters |
| `summary` of an option or a next round | No | At most 2000 characters |
| `format`, `content` of an option | Yes | `html`, `text` or `markdown`, at most 1 MiB for each option |
| `clarifications` | No | At most 12 pairs of `question` and `answer` |
| `repo` | No | `{ name, revision? }`. The name has 1 to 100 letters, digits, dots, underscores or hyphens, the revision at most 200 characters. |
| `herdr` | No | `{ workspace }`. 1 to 100 visible characters, with spaces allowed inside and no control or format characters. |
| `source` | No | The original text, `text` or `markdown` |
| `recommended` | No | The `optionId` that the agent recommends. The page marks it. |
| `nextRounds` | No | 1 to 4 suggestions `{ roundId, label, summary?, preview? }`. A `roundId` follows the rule of `optionId` and is unique in the list. |
| `preview` of a next round | No | `{ format, content }`, with the formats of an option. The content is not empty and has at most 16 KB (16384 bytes). |
| `previous` | No | `{ sessionId, roundId? }`, the link to an earlier round |

**Origin fields.** When the request has no `repo` or no `herdr`, `walkr-compare` fills them in:

- `repo.name` comes from the Git repository of the working directory: the name of the main checkout or of the `origin` remote, never the folder name of a linked worktree. `repo.revision` is the short `HEAD` commit.
- `herdr.workspace` comes from the Herdr workspace that runs the command. In herdr-core, `HC_TERMINAL_ID` names the terminal, and the name is the part of `where` in `hc ls --json` before ` / `. In Herdr 1, it is the workspace label, found with `HERDR_ENV=1` and `HERDR_PANE_ID`.
- These reads change nothing and have a limit of 2 seconds. Outside Git or Herdr, the field stays out, without an error. A value in the request always wins.
- An older server can refuse a filled field as unknown. The command then tries once more without it, with the same `actionId`.

**Linked rounds.** `previous.sessionId` names a session of the same root with a submitted result. `roundId` names a suggestion of that session. After `nextRound: "@feedback"`, leave `roundId` out. A chain has at most 20 rounds. A session of round 20 takes no `nextRounds`, and its submit takes no `nextRound`.

## The result

`result` is `{ pick, comments, note?, nextRound?, pickr?, submittedAt }`.

| Field | Content |
| --- | --- |
| `pick` | An `optionId`, or `null` when no option fits. `null` needs a note, a comment, a Pickr mark, or a `nextRound` that is a `roundId`. |
| `nextRound` | `@feedback` for a round from the pick, the comments, the marks and the note, or the `roundId` of the chosen suggestion. Without it, the comparison ends. |
| `pickr` | 1 to 50 marks on parts of options. Absent when there are none. |

```json
{ "pickr": [
  { "optionId": "a", "component": "div.card", "path": "body > main > div.card[2]", "comment": "Keep the badge.", "text": "Pro $19 / month" }
] }
```

| Field of a mark | Rule |
| --- | --- |
| `optionId` | An option of the session |
| `component` | The name of the part, at most 200 characters: `data-component`, else `data-c`, else `#` with the `id`, else `tag.firstClass`, else `tag`. Parts with the same name beside each other get a number from 1, for example `li[2]`. |
| `path` | At most 2000 characters. The names from the root of the option (`body` for HTML, `option` for text or Markdown) down to the part, joined with ` > `. Each pair of option and path is unique. |
| `comment` | Needed, at most 8000 characters |
| `text` | Optional. The first visible text of the part, with folded white space, at most 200 characters. |

An older client can send a `rating`. The server ignores it. It drops a mark that has only a whole `rating` from 1 to 4 and no comment, and keeps the rest of the request. Views and replies leave out such a saved mark.

## The saved record

A session is one file: `<root>/sessions/<session-id>/session.json`, or `<root>/archive/<session-id>/session.json` in the archive. The default root is `~/.local/.walkr/compare`. The variable `HUMAN_REVIEW_COMPARE_ROOT` [changes it](server.md#settings). Tests and trials use a disposable folder.
The file is JSON with `schema: "walkr-compare-session"`, `version: 1` and a `checksum` of the rest of the record. An older record without the optional fields below reads as before.

| Field | Content |
| --- | --- |
| `sessionId`, `createdAt`, `updatedAt`, `revision` | The identity, ISO times, and a counter that grows with each change |
| `status` | `open` or `submitted` |
| The fields of the create request | As the request supplied them. Each option also has `contentSha256`. Content is stored exactly. |
| `round` | Only with `previous`: the round of the earlier session plus 1. A session without it is round 1. |
| `seenAt` | When you first looked at the session. Without it, the list shows `New`. |
| `receivedAt` | When the agent first confirmed that it read the result, in the time of the server |
| `result` | See [The result](#the-result), with its action ID |
| `outcome` | `{ summary, at }` from the agent, with its action ID |

A row of the session list has `round` only when it is greater than 1, and `previousSessionId` only when the session has `previous`. It has no `receivedAt`. The record does not name its later rounds: the page finds them through `previousSessionId`.

### Storage path rules

- The root is a canonical absolute path. It belongs to the current user, and neither the group nor others can write to it. Walkr makes a missing root folder with mode 0700.
- The root, the folders above it, `sessions`, `archive` and each session folder must not be symbolic links. Folders have mode 0700. A record has mode 0600 and one hard link.
- A session ID starts with the creation time: `YYYYMMDDTHHMMSSZ-<12 hex>`.
- A write goes to a temporary file in the session folder, then `fsync`, `rename` and an `fsync` of the folder.
- Archive and restore move the session folder with one `rename`. The record keeps its bytes, so it has no field for the archive.
- Only **Delete** of the page removes a record, and only from `archive`. The folder first gets the name `.deleted-<session-id>`, so no reader finds it while its files go.
- A session folder without a record is an interrupted create. Walkr keeps it.

## Repeat a request

- `create`, `submit` and `outcome` carry an `actionId`. The same action with the same request returns the first result. The same action with another request returns `ACTION_CONFLICT`.
- A second submit for a submitted session, from any action, returns `outcome: "already-submitted"` with the first result.
- A repeated `create` also finds an archived session. After a delete, the action ID is free, and the same request makes a new session.
- On the page, a submit, an Expand or an answer can end with `COMMIT_UNCERTAIN`, a lost connection or an unreadable answer. The page then keeps the request in the browser and offers a retry of the same request. A reload never sends it by itself.
- Archive, restore and delete have no action ID, and the page keeps no request for a retry. It reads the list again. An archive or restore of a session that is already there returns `replay: true`. A repeated delete returns `NOT_FOUND`.
- A restart of the server keeps every session.
