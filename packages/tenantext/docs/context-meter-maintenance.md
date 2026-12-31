# Maintain the context meter

This page is about `extensions/context-meter/` and its values. Users read [Context meter](context-meter.md).

## Load the meter alone

A kit profile loads the meter with the package `packages/tenantext`. In a profile without that package, add `extensions/context-meter/index.ts` as a Pi extension and run `/reload`. Place it after the extensions that change the request, because its hook sees only earlier changes.

For a test without a model request, replace the provider and the model with your own, and send no prompt. Your other settings still load:

```bash
pi --offline --no-session --no-extensions \
  --provider example-provider --model example-model --thinking low \
  -e ./extensions/context-meter/index.ts
```

## Measurement

- The used tokens are `ctx.getContextUsage().tokens`, and the window is `ctx.model.contextWindow`. An unknown value stays unknown.
- The blocks come from `buildSessionProjection()`, so from the messages that count now, with summaries and context edits, not from the whole history. The event `context_with_system` gives the values of a request after the earlier context handlers.
- `before_provider_request` measures the system instructions in the request: `instructions`, system and developer messages in `input` or `messages`, `system` of Anthropic and Bedrock, and `systemInstruction` of Google, also below `config`. The same text in two fields counts once. For another form, the meter uses `ctx.getSystemPrompt()`, never both. Changes to the system prompt count as instructions.
- Pi has no event after the last handler, so a later change of the request stays unseen. The report says so, and names the source of its number.
- Text counts as four characters for each token, and an image as 1,024 tokens. Hidden reasoning, tool schemas, the frame of a message and the real tokenizer can give other numbers. This is no estimate of a bill.
- The bar scales the blocks to the use that Pi reports, and gives leftover cells to the largest fractions. Above the window, the bar is full. Without any source, the use goes to `prompt`.

## Drawing

`renderMeter` draws the own bar with its status row, and `contextBar` in `bar.ts` the bar for both, always exactly as wide as asked. In the footer, the totals stand inside the bar.

| Columns | The own meter |
| --- | --- |
| 0 | Nothing |
| 1 to 19 | One row. The stage and the percentage come first, the stage as one letter where needed. `U` is `UNK`, never a normal use |
| From 20 | The bar, and a row with the stage, the percentage and `SYS!` |
| From 40 | Also the totals |
| From 60 | Also the next-move chip |
| From 80 | Also the advice |
| From 120 | Also the marks as numbers |

A label takes the longest form that fits its block. A mark goes before a label.

### Colors

| Block | RGB |
| --- | --- |
| `sys` | `129;161;193` |
| `prompt` | `136;192;176` |
| `assistant` | `122;162;247` |
| `think` | `170;150;232` |
| `tools` | `202;182;146` |
| `free` | `27;33;46` |

The used blocks have one brightness (Rec. 601 luma 155 to 190) and dark letters. Neighbors differ by at least 30° in hue. Amber `255;196;96` and red `255;122;122` stand only in stage words, alerts and the free block after a mark, so a used block never looks like a warning. The footer uses the same palette, in `bar.ts`.

## Who shows the bar

- `createContextMeter` in `service.ts` counts, and owns no widget, command, footer or timer. Its only request is the one of the next-move chip. The own meter and the footer each create one, and only one of the two sends this request.
- The footer sends `tenantext:ops-footer:ownership` with `{ active: boolean }`. The own bar hides while it is active, and comes back after it when it is on. The meter asks with `tenantext:ops-footer:query` at the start of a session, so the load order does not matter.
- The service counts again at the start of a session, after a message, a turn, a run, a compaction, a change in the session tree or of the model, and at each request. `/reload` starts fresh. The end of the session removes the hooks and the widget.
- Drawing reads only values in memory. The text of a message is dropped after each event, and only the known settings go to the disk, through a temporary file. The report adds nothing to the context. In RPC mode it is a notification. Print and JSON modes show no bar and no report.
- `/tenantext context` is another report, about the sources at the start.

**The next-move request.** `next-move.ts` sends a POST with a `choice` question and this state:

```json
{"context_used_pct": 82, "turns": 46, "last_tool_error": false, "last_user_message": "ok now also add the tests"}
```

One service sends the requests of a session. Before its first request, a service asks on the event bus with `tenantext:context:next-move-claim` whether the other one already sends them. The answer goes to both with `tenantext:context:next-move-answer`. The first service that asks keeps the job until the end of the session or `/reload`. Both events name the session, so two sessions on one bus do not disturb each other.

This service has at most one open request, asks only after a run, and never when it draws. A run that ends during a request sends none. The end of the session and `/tenantext-decisions off` stop an open request. An HTTP error, a timeout or a broken answer counts as a failure, an unsure answer does not. An answer, also an unsure one, or another address clears the count. The switch reaches the meter through the event `tenantext:decisions`.

## Tests

The tests draw each line from 0 to 200 columns. For the request: one run gives one request with the meter, the footer or both, loaded by Pi itself, 400 runs against a failing server give one request, 10,000 runs in 28 hours about 170, `/tenantext-decisions off` gives none, and the end of the session stops an open one.

By hand and without a model request, try a narrow pane, the full screen, many changes of the size and the commands. Not verified in a live terminal: a change of the size during an answer, a compaction and a change of the model.
