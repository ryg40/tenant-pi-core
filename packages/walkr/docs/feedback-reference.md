# Items, commands and request format of Feedback

This page lists the commands of `walkr-feedback`, the fields and limits of its requests, and the rules of the answers. [Feedback](feedback.md) has the steps, and [HTTP interface](http.md#feedback-routes) has the routes.

## Commands

```sh
walkr-feedback create /absolute/request.json
walkr-feedback append <session-id> /absolute/append.json
walkr-feedback relay /absolute/queue-folder
walkr-feedback progress <session-id> /absolute/progress.json
walkr-feedback open [session-id]
walkr-feedback list
walkr-feedback view <session-id>        # the record and its current page address (url)
walkr-feedback wait <session-id> [--timeout <seconds>] [--after-revision <n>]
walkr-feedback patch <session-id> /absolute/patch.json
walkr-feedback round <session-id> /absolute/round.json
walkr-feedback received <session-id>
walkr-feedback outcome <session-id> /absolute/outcome.json
walkr-feedback close
```

`walkr feedback ...` runs the same commands. With `-` in place of a file path, `create`, `append`, `progress`, `patch`, `round` and `outcome` read the JSON from standard input. `--here`, the exit codes and `close` work as in [Compare](compare-reference.md#commands), and [remote mode](remote.md#remote-mode) holds for both.

`wait` returns one of these. The default timeout is 240 seconds, the maximum 3600.

| `status` | When |
| --- | --- |
| `expand` | An Expand request is open |
| `ready` | The last answer has a higher revision than `--after-revision`. `wait` sends the receipt first, which the page shows. |
| `timeout` | Neither came in time |

The sessions are below `~/.local/.walkr/feedback`. `HUMAN_REVIEW_FEEDBACK_ROOT` [changes the folder](server.md#settings).

## Create request

[Make a session with the command](feedback.md#make-a-session-with-the-command) has an example with a `component`. A value outside the rules is refused with `INVALID_REQUEST`, or `INVALID_ID` for an ID, and nothing is saved. A request has at most 8 MiB.

`actionId`, `workflow`, `title`, `brief`, `repo`, `herdr` and `clarifications` follow the [rules of Compare](compare-reference.md#create-request), also the way in which the command fills in `repo` and `herdr`. The page shows both under the title in the session list and in the session header. `layout` is `single`, `list` or `tree`. `previous.sessionId` starts a separate thread after an earlier session.

### Items

A session has 1 to 12 items.

| Kind | Content |
| --- | --- |
| `component` | `preview` and optionally `explanation` |
| `decision` | Options, each with an optional `summary`, `explanation` and small `overview`, or with **Expand** |
| `grill` | As `decision`. Option 1 starts with its full explanation and overview, options 2 and 3 wait for **Expand**. |

| Field of an item | Rule |
| --- | --- |
| `itemId`, `kind`, `title` | Needed. An `itemId` follows the rule of `optionId`. |
| `options` | 2 or 3, for an open `decision` or `grill`. Each has an `optionId` and a `label`, and optionally `summary`, `explanation`, `overview` or `expandable`. An option with an `overview` cannot be `expandable`. |
| `recommended`, `prompt` | Optional, with `options`. The recommended `optionId`, and the question text, at most 4000 characters. |
| `status` | `open`, `settled` (with `settledAnswer`) or `skipped` |
| `actions` | A preset, see [Action presets](#action-presets) |
| `parentId`, `branchLabel` | Optional. The parent item and the text of the branch in a tree. |
| `tileWidth` | Optional: `full`, `half` or `third`. `create` and `append` take it, `round` does not. Without it, [the page chooses](feedback-page.md#tile-width). |
| `summary` | Optional. A folded tile shows at most 160 characters of a summary, so keep it short. |

A request with one `decision`:

```json
{
  "actionId": "fb-retry-1",
  "workflow": "decision",
  "title": "Sync retry",
  "brief": "Pick one.",
  "items": [{
    "itemId": "retry",
    "kind": "decision",
    "title": "When to retry?",
    "recommended": "timer",
    "options": [
      { "optionId": "timer", "label": "After one minute" },
      { "optionId": "button", "label": "On a click" }
    ]
  }]
}
```

### Preview and overview

A `preview` belongs to a `component`, an `overview` to an option. Both are `{ "format": "...", "content": "..." }` with the format `html`, `text` or `markdown`. A preview has at most 1 MiB, an overview at most 256 KiB. HTML shows in a frame without scripts and without network.

| Optional field | Value | Effect |
| --- | --- | --- |
| `height` | A whole number of pixels from 160 to 1200 | The start height of the frame, for example `"height": 560` |
| `fit` | Only `"content"`, only on a `preview`, never beside `height` | The frame shows the whole document, and the board scrolls |

`create`, `append`, `patch` and `round` refuse any other use of these fields. An earlier round keeps them with its content. A text or Markdown block ignores both. An older server refuses `fit` as an unknown field: [restart it](server.md#start-and-stop) after an update.

### Action presets

The default is `accept-revise` for a `component` and `submit-revise` for a `decision` or `grill`.

`accept-revise` and `accept-only` show **Accept**, `submit-revise` and `submit-only` show **Submit**. The two `revise` presets add **Another round**.

The page and the store apply the same rules:

- `component`: **Accept** works with or without a comment. **Another round** needs a comment or a Pickr mark.
- `decision` and `grill`: **Accept** or **Submit** needs a listed option, or `Custom / another direction` with a comment. **Another round** needs a pick, a comment or a mark.

## Append

- An append adds one or more open `component` items with new IDs to a listed session with the status `open` or `partial` and no final outcome. A session has at most 12 items, with the answered ones.
- The checks are those of `create`. Append also refuses script tags, inline event handlers and literal `javascript:` addresses in HTML.
- Walkr saves the whole request in one revision, or nothing. The command prints `sessionId`, `itemIds`, `status`, `revision` and `replay`.
- An append sends no receipt for an answer. The answer to the last open item sets the status to `submitted`.

## Rounds

- Only an item whose current answer is `another-round` takes a round, up to 20 rounds for each item. Every other or unknown item, and a session with a final outcome, is refused without a change.
- The store moves the earlier round with its content, answer, marks and times to `item.rounds`. It writes the new content into the item, sets `item.response` to `null`, updates `item.roundAt`, `doc.round` and `revision`, and sets the status to `open`, or to `partial` when other items keep their answers.
- `round` works on a session that is already marked `received`. If the earlier answer was not, `round` marks it.
- A round of an archived session puts it back in the list. The waiting count and the Walkr badge in servr then count it again.
- Each answer of the page carries the `round` that the page showed, from 1. When it is not the current round, the store refuses the whole request with `409 STALE_ROUND` and saves nothing. The page loads the new round and tells the owner. An answer with `pickr` must have `round`. An answer with neither stays valid for older pages. An exact repeat of a saved answer returns the first result and skips this check.
- An older running server does not know `round`. The command then ends with an error that tells you to restart the server.

## Repeat a request

This holds for `create`, `append`, `patch`, `round` and `outcome`. The same request with the same `actionId` returns `replay: true` and adds nothing. A different one with this ID fails with `ACTION_CONFLICT`. In an archived session, a repeated `append` fails with `INVALID_TRANSITION`, as do `round` and `outcome` in Splice. A repeated `create` makes a new session only after a delete. Walkr saves a round before it moves an archived session. When the save or the move fails, send the same request again: Walkr finishes the move and adds no second round.

## Pickr marks

`wait` returns the marks in `responses[].pickr`. `view` has them in `items[].response.pickr` and `items[].rounds[].response.pickr`. The field is absent when there are none.

| Target | Mark | Unique within the item |
| --- | --- | --- |
| `component` preview | `{ component, path, comment, text? }` | `path` |
| `decision` or `grill` overview | `{ optionId, component, path, comment, text? }` | `(optionId, path)` |

One entry of `responses` from `wait`:

```json
{
  "itemId": "banner",
  "title": "Compact warning banner",
  "kind": "component",
  "decision": "another-round",
  "comment": "Tighten the header spacing.",
  "pickr": [
    {
      "component": "div.banner",
      "path": "body > div.banner",
      "comment": "Keep the warm accent.",
      "text": "Sync paused: retry when online."
    }
  ],
  "submittedAt": "2026-11-30T20:00:00.000Z"
}
```

For a `decision` or `grill`, an answer with a mark but no pick has `"pick": null`.

- An item takes at most 50 marks over all its options. The lengths of the fields, and the marks of an older client, follow [the rules of Compare](compare-reference.md#the-result).
- A mark of an overview names an option that has an overview in this round. It need not be the picked one. One invalid mark fails the whole request, and nothing is saved.
- Marks do not reopen an item. When all items have answers, the store returns `already-submitted`. A mix of answered and open items, or a settled item, gives `INVALID_TRANSITION`. In both cases nothing is saved.

## Coordinator and runner

A fast, capable runner draws the small sketches and waits for the answers, so that the coordinator does not have to:

- The **coordinator** writes a detailed brief: the exact items, the links of the decision tree, the action presets, the facts of each option and what each overview shows.
- The **runner** draws the small HTML overviews, creates the session and hands the address back. It answers each **Expand** with `patch` without asking, and returns the answers of the owner.

A runner at thinking level `medium` can be `pi` with `astra`, when configured.
