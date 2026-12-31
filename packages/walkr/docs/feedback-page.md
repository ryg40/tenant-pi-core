# The Feedback page

This page describes each part of a Feedback session in the browser. [Feedback](feedback.md) has the steps. The session list, the bar and the themes are the same as on [the Compare page](compare-page.md).

## Board and dock

The page is one screen and does not scroll itself. From top to bottom:

- **The head**: the session title and state, an alert, the links to earlier rounds, the Pickr bar, and the brief in `Brief and answers`. The brief is closed while an item is open.
- **The board**, the only part that scrolls. It has one tile for each item, and the Done stack at the end.
- **The dock**: the receipt on the left. With two or more open items, the right side has the session note, the count `N of M open items ready`, **Clear drafts** and **Submit all ready**.

In a window of 900 px or less, the page stays one screen and the bar is one row. The session list is a drawer over the board. It is closed when a Feedback session loads. `Escape` and the choice of a session close it.

## Tiles

| State | Which items | What it shows | A click on the title |
| --- | --- | --- | --- |
| `active` | The first open item (the active unit) | Unfolded: the pills (`Now`, kind, `Round n`, `Draft` or `Ready`), the position `N of M`, the title with the zoom of an HTML preview, the `summary` in at most two lines or else the winner line, the content, the comment box and the buttons | Folds it. A second click unfolds it. |
| `waiting` | The other open items | Folded: the pills, the title and the winner line. No frame loads. | Unfolds it in place. The active unit stays unfolded. |
| `open` | A waiting item that you unfolded, or the top tile of the second column | As `active`, without `Now` | Folds it back. The draft stays. |
| `agent` | An item with the answer **Another round** | Folded with a dashed border: `With the agent` and `You asked` with your comment | Unfolds a read-only view of the thread |
| `done` | An item that is `settled` or `skipped`, or answered with **Accept** or **Submit** | One row in the Done stack: `✓ Accepted`, `✓ Submitted`, `✓ Settled` or `Set aside`, the title, the answer on one line and the time | Opens the row with the read-only thread |

**The winner line** is the first of these that applies: the option of your draft (`Your pick`), the recommended option with its `summary` (`Recommended`), the item `summary`, or a default such as `HTML preview` or `2 options, no recommendation`. It stops at 160 characters, so an agent keeps both summaries short.

**Which tiles start unfolded.** The active unit does. When the board shows two columns, the top tile of the second column does too: the first open tile after the active unit that fits beside it. The rule applies again after each answer and each change of the board width. A tile that you fold stays folded, also when it becomes the active unit, until you unfold it, the tile gets a new round, or the session changes.
When you fold and unfold a tile, when the item gets a new round, and after a reload, the tile starts again with its first zoom and scroll.

**The order.** The active unit comes first, then the other open items in the order of the request, then the items with the agent. The Done stack holds the settled and skipped items first, then the answered ones by time, the newest last.
After **Accept** or **Submit**, the tile moves to the end of the Done stack. The next open item becomes active, the board scrolls to its top, and the focus goes to the new title. After **Another round**, the tile goes to the end of the open tiles. With the next round, it comes back after the active unit with the pill `New round`.
A tile moves only after the server saved the answer. The move is one slide of 240 ms, or none with reduced motion, and a screen reader hears where the item went.

**The tree.** When an item has a `parentId`, or `layout` is `"tree"`, the order is a parent, then its children. The board has no indent. A child shows the title of its parent above its own, with the `branchLabel` as a pill. A parent that was decided before (`settled` with `settledAnswer`) is a row of the Done stack, so the earlier decisions read there from top to bottom.

**A Done row** always has the full width. The title and the answer share its line in equal parts, and a short one leaves the rest of its part to the other. A cut text ends with an ellipsis. An open row shows the whole title. The row of a `component` that was settled or skipped at the start shows its HTML preview read-only.

## Tile width

The item field `tileWidth` sets `full`, `half` or `third` of the board. Without it, the page chooses from the latest round:

| Item | Width |
| --- | --- |
| `component` with an HTML preview | `full` |
| `component` with a text or Markdown preview that has a line of more than 100 characters, a pipe-table line of more than 72 characters, or more than 4000 characters | `full` |
| Each other `component` | `half` |
| `grill` | `half` |
| `decision` where 2 or more options have an `overview`, `expandable: true` or an expansion | `full` |
| `decision` that is very brief: 2 or 3 options, no item `explanation`, a `prompt` of at most 160 characters, and each option with a `label` of at most 40 characters, a `summary` of at most 80 characters, and no `explanation`, `overview` or `expandable` | `third` |
| Each other `decision` | `half` |

- A tile alone on the board is `full`.
- Below a board width of 1080 px, a `third` tile takes half. Below 720 px, each tile takes the full width.
- The board is a grid of six tracks with rows of 4 px, and each tile spans the rows that its height needs. So a small tile fills the hole beside a tall one.
- The options of a `decision` or `grill` stack in one column at every width, with `Custom / another direction` on its own row.

## Tile height

An unfolded tile fits the board. Its head and foot stay in view, and its body scrolls inside. It is at least 320 px high, so on a lower board the board scrolls. A folded tile can be lower. Under a full-width active unit, about 100 px of the next row stay in view.

When two lines do not show the whole `summary`, **Full summary** opens it in a scroll box of at most six lines. A tile whose content would be larger than 64 KiB with this button and its earlier rounds leaves both out and shows the summary in that box. The title, the comment box and the buttons stay.

## Frame heights and zoom

Each HTML `preview` and `overview` shows in a frame.

| Frame | Height | Zoom at the start |
| --- | --- | --- |
| Current `component` preview | The free height of the tile, unless the request sets `height` or `fit` | `Fit` |
| Current `component` preview with `fit: "content"` | The height of its document at the current zoom, from 160 to 20000 px. Before the first measure, about the height of the board. | `Fit` |
| Option overview of an open item | Before it loads: the `height` of the request, or about a quarter of the board (160 to 480 px). Then the height of its document at the current zoom, from 160 to 1200 px. | 100% |
| `component` preview of an earlier round | 320 px | 100% |

Above the largest height, the frame scrolls inside. The page measures a frame after it loads, and after each change of its width or zoom.

- **`Fit`** is the largest level, from 25% to 100%, at which the width of the document fits the frame, with room for a scroll bar. At 25%, a wider document scrolls sideways.
- **The zoom row** in the title has `−`, the percent button (100%), `+`, **Fit** and **Full page** (25%). A level that you choose holds until the tile starts again. Earlier rounds and overviews have a zoom row of their own. An open Done row starts at `Fit`.
- **Drag** an option overview or a preview of an earlier round to make it taller or shorter. The page then no longer fits an overview until the tile starts again. You cannot drag a preview with `fit: "content"`: its tile and its open Done row have no height limit, so the board scrolls and the frame does not.
- A frame that the page cannot read keeps its start height.

[Preview and overview](feedback-reference.md#preview-and-overview) has the fields `height` and `fit` of the request.

## Pickr

Pickr has [the same keys and dialog as in Compare](compare-page.md#pickr). In Feedback:

- It works on open items of the current round: on `component` previews and on the option overviews of `decision` and `grill`. An overview from **Expand** takes marks as soon as it appears.
- With no open preview or overview, the page hides the button and keeps your choice.
- Over an overview, the wheel selects parts and does not scroll the board. Press `P` to turn Pickr off.
- A text or Markdown preview shows as literal text, never as HTML. The largest part is `preview` or `overview`.
- An answered preview keeps its outlines and a read-only list of marks. Answered overviews and earlier rounds show the marks in your answer, with the option ID for each mark of an overview. Pickr does not attach to an answered, Done or archived overview.

## Drafts and submit

- The browser saves the comments, the selected options and the marks of each session in `walkr-feedback:draft:<session-id>`. They survive the checks of the page, a reload and **Expand**. A notice says when the browser cannot save them.
- An open tile with a complete draft shows `Ready` and `Your pick` when it is folded.
- A successful submit clears the draft of that item. A new round starts without marks.
- **Submit all ready** sends one request. Above 8 MiB, the page sends nothing and asks you to submit fewer items. It never splits the request.
- After the agent reads an answer, the dock shows "The agent received your response at" with the time.
