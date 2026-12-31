# Context meter

The context meter shows how full the context of your Pi session is: what the model has in view now, compared with what it can take. In a kit profile it is the bar of [the operations footer](ops-footer.md#context-bar). The meter counts on your computer. It makes no model call, and sends nothing unless you set up [the next-move chip](#next-move-chip).

## Display

The colored blocks are in use, and the dark block at the right is free:

| Block | What it holds | Color |
| --- | --- | --- |
| `sys` | The system instructions | Light blue |
| `prompt` | Your messages, images, summaries and messages of extensions | Green |
| `assistant` | The answers and the tool calls | Blue |
| `think` | The saved thinking text | Violet |
| `tools` | The tool results, with the output of shell commands | Sand |
| `free` | The space that is left | Dark |

The free block changes its color at three marks, `▏`, here with their default values. The footer shows no `OK`, and `?%` for `UNK`:

| Stage | Used | Free block | What to do |
| --- | --- | --- | --- |
| `OK` | Below 60% | Dark | Go on |
| `PLAN` | From 60% | Blue | Finish this piece of work, and prepare a handoff |
| `WARN` | From 75% | Amber | Start a new session, or type `/compact` to shorten this one |
| `CRIT` | From 90% | Red | Add no large text. Start a new session or type `/compact` now |
| `UNK` | Not known | Gray | Check the model and wait for the next answer. After a compaction, this is normal |

- `SYS!`, `sys!` or `sys 20.8k!` means that the system instructions have 10,000 tokens or more, by default. [`/tenantext context`](tenantext.md) shows what fills them.
- `◆` is the point at which a coordinator gets the order to hand off. See [the handoff point](ops-footer.md#the-handoff-point).
- `/context-meter` opens the report with the numbers behind the bar and the next mark. The shares of the blocks are estimates. The total is the value of Pi, and the percentage shows also above 100%.

A small block has a short name or none. Without color, with `NO_COLOR` set or with `TERM=dumb` in the shell that starts Pi, the used blocks are `▓`, the free space is `·` and the marks are `│`.

## Hide or show the meter

The bar of the footer goes away only [with the footer](ops-footer-settings.md#hide-or-show-a-row). Without the footer, the meter has a bar of its own below the editor, with a row for the stage and the totals. These commands switch that one:

| Command | Result |
| --- | --- |
| `/context-meter`, `/context-meter report` | Opens the report. Scroll with the arrow keys, and close it with Enter or Escape |
| `/context-meter on` | Shows the own bar in this session |
| `/context-meter off` | Hides it in this session. This does not stop [the next-move chip](#next-move-chip) |
| `/context-meter save` | Saves the settings of this session as your default. Read [the warning](#settings) first |
| `/context-meter help` | Shows the commands |

## Settings

Warning: with one mistake in the file, Pi shows a warning and uses all defaults. `/context-meter save` then replaces the whole file, and it always drops unknown keys. Correct the file and run `/reload` first.

The file is `~/.pi/agent/context-meter/settings.json`. When `PI_CODING_AGENT_DIR` is set, as in the start command of a kit profile, it is `context-meter/settings.json` in that folder. Write only the keys that you want to change, then run `/reload`:

```json
{
  "preparePercent": 50,
  "transitionPercent": 70
}
```

| Key | Default | Values |
| --- | --- | --- |
| `enabled` | `true` | `false` hides the own bar of the meter |
| `preparePercent`, `transitionPercent`, `criticalPercent` | `60`, `75`, `90` | The marks of `PLAN`, `WARN` and `CRIT`. They must rise, from 1 to 100 |
| `systemPromptWarningTokens` | `10000` | A whole number above 0, for `SYS!` |
| `nextMoveUrl` | `""` | The address of [the next-move chip](#next-move-chip). Empty: off |
| `nextMoveKeyEnv` | `"TENANTEXT_NEXT_MOVE_KEY"` | The name of the variable that holds its key. The key is never in this file |
| `nextMoveTimeoutMs` | `150` | How long the meter waits for the answer, from 1 |
| `nextMoveMinConfidence` | `0.3` | From 0 to 1. How far the best answer must be ahead of the second |

## Next-move chip

The chip suggests your next move, for example `next: compact 0.99`: `continue`, `compact`, `handoff`, `commit` or `validate`. The number is the probability of this answer. It is off until you set `nextMoveUrl`. It needs a decision server, a program that answers a question with a fixed list of choices.

Warning: each request sends the last 300 characters of your last message, also words before a long gap, because each gap counts as one space. Use only a decision server on your own computer, not a paid or remote service.

1. Test your server. Go to `packages/tenantext` in the kit clone. Replace `<nextMoveUrl>` with the full address with port and path, and `...` with the key of the server. The test sends the invented messages of the kit, not yours:

   ```bash
   TENANTEXT_NEXT_MOVE_KEY=... node --experimental-strip-types scripts/next-move-check.ts "<nextMoveUrl>"
   ```

2. When the server needs a key, export `TENANTEXT_NEXT_MOVE_KEY` in the shell in which you start Pi. The meter sends it to that address with each request.
3. Set `nextMoveUrl` in [the settings file](#settings), and start Pi again in that shell.

After a run of the agent, the meter sends the used context in percent, the number of your messages, whether the last tool failed, and the end of your last message. Without a known use, it sends nothing. The bar and the footer share one request for each run. It goes out also when both are hidden.

The chip shows from 60 columns up, in the footer only when its row has room. A late, failed or unsure answer shows nothing, and the meter does not ask again. After a failure, it waits 30 seconds, then twice as long each time, up to 10 minutes. `/ops-footer report` and `/context-meter report` show this state in the line `Next-move chip:`. A compaction, another model or a move in the session tree removes the chip.

### Switch: /tenantext-decisions

`/tenantext-decisions off` stops the next-move requests of the meter and the footer and clears their chips: in this session at once, in others of this profile from their next start or `/reload`. Each other profile needs its own switch. `on` allows them again. `status`, or no word, shows the state and whether `nextMoveUrl` is set. The switch is also in `/tenantext settings`, as **Decision-server calls**. It is the key `decisions` in `tenantext/settings.json` of the Pi agent folder, and holds also when the main Tenantext extension is off.

Other parts, such as [the memory search](../../../docs/guides/privacy-memory.md#memory-search) and its measuring mode, can still ask a decision model.

## Palette

[The page for the maintainer](context-meter-maintenance.md#colors) has the colors.
