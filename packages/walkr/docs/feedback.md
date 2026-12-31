# Feedback

Feedback shows smaller pieces of work in your browser, each one as a tile that you answer. The agent reads your answers, adds a next round to the same page when you ask for one, and saves an outcome at the end.
In this guide, "you" or "the owner" are the person who answers, and "the agent" is the coding agent.

A session has 1 to 12 items of three kinds:

- **`component`**: one preview of a user interface, a diagram or a text. You accept it or ask for another round.
- **`decision`**: one question with 2 or 3 options. Questions can form a tree, in which an answer leads to the next question.
- **`grill`**: a question of a grill-me session. Option 1, the recommended one, has a full explanation and a small HTML overview. **Expand** asks the agent for the same on options 2 and 3.

To compare 2 to 4 complete options of one change, use [Compare](compare.md). Both modes share one page, one session list and one [server](server.md).

## Ask the agent for a session

You need an installed Walkr ([install guide](../INSTALL.md)).

1. In Pi, type `/walkr-feedback` with your request, for example `/walkr-feedback show me the new banner`.
2. Open the link that the agent gives you. The link opens all your sessions, not only this one: give it only to a person who may read, answer and delete them all.
3. Answer the tiles, see [Answer in the page](#answer-in-the-page).

An accepted component or a submitted decision permits no deployment, push or other outside action.

## Make a session with the command

These are the steps of the agent. A person can also do them by hand.

1. Write the request to a file, for example `/absolute/request.json`:

   ```json
   {
     "actionId": "fb-banner-1",
     "workflow": "component-review",
     "title": "Status banner component",
     "brief": "Check spacing and hierarchy of the compact alert banner before wiring it into the header.",
     "repo": { "name": "my-app", "revision": "3bc9b6c" },
     "herdr": { "workspace": "my-app" },
     "layout": "single",
     "items": [
       {
         "itemId": "banner",
         "kind": "component",
         "title": "Compact warning banner",
         "summary": "Single-row warning with inline retry button",
         "actions": "accept-revise",
         "tileWidth": "full",
         "preview": {
           "format": "html",
           "content": "<!doctype html><html><body style=\"font-family:system-ui;margin:16px;background:#fff;color:#111\"><div style=\"padding:10px 14px;border:1px solid #d97706;border-radius:8px;background:#fffbeb\">Sync paused: retry when online.</div></body></html>"
         }
       }
     ]
   }
   ```

   `repo`, `herdr`, `layout`, `summary`, `actions` and `tileWidth` are optional.
2. Create the session. Replace the path with the path of your file.

   ```sh
   walkr-feedback create /absolute/request.json
   ```

   The command prints JSON with `sessionId` and `url`. The agent gives `url` to the owner, because [the link opens all sessions](#ask-the-agent-for-a-session). It does not open the page: that marks the session as seen. A person who does these steps opens it in a browser.
3. Wait for an answer:

   ```sh
   walkr-feedback wait <session-id> --timeout 240 --after-revision 0
   ```

4. Do what the `status` of the reply says, then wait again:

   | `status` | What to do |
   | --- | --- |
   | `timeout` | Run the same command again. The session stays open. |
   | `expand` | The owner pressed **Expand**. [Send the details](#fill-options-on-demand). |
   | `ready` | Read `responses`. For an answer `another-round`, [add the next round](#add-the-next-round). `accept` and `submit` close their item. When `sessionStatus` is `submitted` and no answer asks for a round, go to step 5. |

   `ready.responses` includes earlier answers that are still current. Handle each pair of `itemId` and `round` once. A missing `round` means 1.
   Set `--after-revision` only to the `revision` of the last `ready` reply. The `revision` of an `append`, `patch` or `round` can skip an answer that you have not read.
5. When every item is closed, write `/absolute/outcome.json` with `{ "actionId": "...", "summary": "..." }` and save it. It works once.

   ```sh
   walkr-feedback outcome <session-id> /absolute/outcome.json
   ```

When you do not know whether a command reached the server, repeat it with the same file and the same `actionId`.

## Answer in the page

The first open tile is unfolded. A click on the title of another tile unfolds it.

Warning: your first saved answer to an item is final for that round.

1. Look at the preview, or select an option. **Custom / another direction** is for an answer of your own and needs a comment.
2. Write a comment, or [mark a part](compare.md#comment-on-a-part-of-an-option) of the preview or overview with Pickr.
3. Press a button of the tile:
   - **Accept** or **Submit** closes the item. A decision needs a selected option first.
   - **Another round** asks the agent for a new version. A preview needs a comment or a mark first. A decision needs a pick, a comment or a mark.

The answered tile moves to the **Done stack** at the end, or waits there with the text `With the agent` until the next round. The next open tile unfolds.

With two or more open items, you can answer them in any order and send them together: fill them out, write a session note if you want, and press **Submit all ready** in the row below the tiles. The browser keeps your drafts over a reload. **Clear drafts** deletes the unsent comments and marks.

**Expand options 2 & 3**, or **Expand this option**, asks the agent at once for a longer explanation and a small overview. They appear while you look at the page. Your comments, your selection and your marks stay.

## Fill options on demand

Give the first option its details at the start, and the others a short `summary` and `"expandable": true`. When the owner presses **Expand**:

1. `wait` returns at once with `"status": "expand"` and `"expand": [{ "itemId": "...", "optionIds": ["opt-2", "opt-3"] }]`.
2. Write a patch file with `actionId`, `itemId` and the requested `options`. Each has its `optionId` and an `explanation`, an `overview` or both.
3. Send it:

   ```sh
   walkr-feedback patch <session-id> /absolute/patch.json
   ```

4. Wait again with the same `--after-revision`, also when `patch` ends with `INVALID_TRANSITION`: the owner has answered already, or did not ask for this option. After a successful patch, the page shows the details at its next check, within about 2 seconds.

## Add the next round

After `Another round`, update the same session. Do not create a new one.

1. Write a round file with an `actionId` and `items`. Each item has the `itemId` that the owner answered with `another-round`, and its new content:
   - For a `component`: a new `preview` and optionally an `explanation`.
   - For a `decision` or a `grill`: new `options` and optionally `recommended`, `prompt` and `explanation`.
2. Send it:

   ```sh
   walkr-feedback round <session-id> /absolute/round.json
   ```

3. Wait again. Use the `revision` of the last `ready` reply, or `0` when there is none yet.

An open page shows the new round at its next check. The earlier rounds stay above it, read-only, with their answers and marks. [Rules for rounds](feedback-reference.md#rounds) has the limits.
To start a separate thread, use `create` with `previous.sessionId`.

## Append component previews

Use one session when several versions arrive one after another, for example from several designers. Each designer sends a finished version to the agent that runs the session and starts the next one without waiting.

1. Create the session with the first version, and give its link to the owner once. Ask the owner to keep at least one item unanswered while more versions are due.
2. For each later version, except one after **Another round** (step 5), write an append file with a new `itemId`:

   ```json
   {
     "actionId": "add-banner-v2",
     "items": [
       {
         "itemId": "banner-v2",
         "kind": "component",
         "title": "Banner with the action on the right",
         "preview": { "format": "html", "content": "<p>Sync paused. <strong>Retry</strong></p>" }
       }
     ]
   }
   ```

3. Add it to the session:

   ```sh
   walkr-feedback append <session-id> /absolute/append.json
   ```

4. Between arrivals, run `wait` with `--timeout 2`. Start with `--after-revision 0`, and raise it only to the `revision` of the last `ready` reply: the one of an `append` can skip an answer. Send each answer to its designer once.
5. For a version that the owner asked for with **Another round**, use `round` with the same `itemId`, not `append`.

The new tiles appear at the next check of the page. The current tile, the focus, the drafts and the earlier answers stay. When the last open item is answered, the session closes. If it closes, moves to the archive or is deleted, stop and report the versions that remain. [Rules for append](feedback-reference.md#append) has the limits.

## Splice: one review for several designs

Splice compares static HTML designs of several builders in one session, blind and by letter. See [Splice](splice.md).

### The renderer queue

`walkr-feedback relay` posts the designs of the builders and returns the feedback in files. See [The renderer queue](splice.md#the-renderer-queue).

## More about Feedback

| You want to | Page |
| --- | --- |
| Look up a part of the page | [The Feedback page](feedback-page.md) |
| Look up a command, a field or a limit | [Items, commands and request format](feedback-reference.md) |
| Let a second agent run the session | [Coordinator and runner](feedback-reference.md#coordinator-and-runner) |
| Find, archive or delete a session | [The session list](compare-page.md#the-session-list) |
| Use another computer | [Open Walkr from another computer](remote.md) |
| Change a setting or solve a refusal | [The Walkr server](server.md) |
| Call the routes or change the code | [HTTP interface](http.md#feedback-routes) and [Development](development.md) |

### Frame heights

`height` and `fit` set the height of a preview. See [Frame heights and zoom](feedback-page.md#frame-heights-and-zoom).
