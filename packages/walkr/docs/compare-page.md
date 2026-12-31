# The Compare page

This page describes each part of the Compare page in the browser. [Compare](compare.md) has the steps.

## Parts of the page

| Part | Content |
| --- | --- |
| Bar | The logo and the word `walkr`, **Sessions**, the type, title and state of the session, **Previous**, **Next**, **Workflow**, **Renderer**, **View**, **Show all**, **Pickr on** or **Pickr off**, and **Theme** |
| Session list | The saved sessions, see [The session list](#the-session-list) |
| Session header | `Herdr space <workspace>` and `Repository <name> at <revision>` beside the workflow, when the session has them |
| Round line | Only in a linked session. "Round 2. Earlier round:" with the title of the earlier session, and one "Next round:" line for each later round, oldest first. A title selects that session. |
| Brief, answers and original | The request, your answers before the start, the original text and the outcome of the agent. A text session has the original text in a folded box above the options. |
| Stage | The options in their original order |
| Decision panel | The cards, the note and the two buttons, see [The decision panel](#the-decision-panel) |

- **Sessions** opens and closes the list.
- **Previous** and **Next** step through the matching sessions in list order, also through sessions that the list does not draw yet.
- **Workflow** shows only the sessions of one workflow, for example `logo-options`, or `All workflows`. It applies together with the search.
- **View** is `Side by side` or `One option`, which has one tab for each option. The browser saves the view for each type.
- The page shows each time in the local time of your browser, as `YYYY-MM-DD HH:MM`.

### Fold an option

In `Side by side`, each option has **Fold left**, **Fold right** and **Solo**. These change only the layout. Frames, zoom, comments and your pick stay. A newly selected session starts unfolded.

- **Fold left** and **Fold right** close the column into a narrow rail with its label and pick mark. The open columns share the free width. Select the rail to open the option again.
- **Solo** opens one option and folds the others in place.
- **Show all** opens all options in equal columns. It shows in the bar only when an option is folded.

### Option formats

| Format | Display |
| --- | --- |
| `html` | A sandboxed frame that runs no script and loads nothing from a network. Inline styles, inline SVG and `data:` images show. |
| `text` | Plain text |
| `markdown` | Plain text. The Markdown source shows as it is, never as live HTML. |

Each frame has a zoom control with 25%, 33%, 50%, 67%, 75% and 100%. Zoom changes only the display.

### Layout by window size

| Condition | Layout |
| --- | --- |
| The area below the bar is at least 1244 px wide. That is a window of 1268 px with a closed session list, or 1548 px with an open one. | The decision panel stands in a side column of 380 px on the right of the options. The two fill the height below the brief. The side column scrolls on its own. The page does not scroll. |
| A narrower area (the stacked layout) | The side column stands below the options. Each option column keeps at least 280 px of content height. When the window is too short for both, the area below the bar scrolls. |
| A window of 900 px or less | The option columns stack too and have no minimum height. The whole page scrolls, also the bar. With a folded option, the rails and the open options share one row instead. |

Four options in `Side by side` form a 2 x 2 grid in a window wider than 900 px. In the wide layout, the grid scrolls inside the stage. In the stacked layout, it scrolls with the main area. A fold or **Solo** changes the grid to one row of columns, and **Show all** brings it back.

The note and the two buttons stay at the bottom of the side column while the panel is in view. In the stacked layout, they stay at the bottom of the area below the bar. The note grows to at most 30% of the window height, also when you drag its corner. A longer note scrolls inside the field.

## The session list

A session is one saved record of Compare or Feedback. The sessions that wait for your answer come first, then the others. Each group shows the newest session first, by creation time. The search, **Workflow** and **Archived** keep this order.

A row shows the type, the title, the time and the state. It also shows the line `Herdr: <workspace> · Repo: <name>`, without a part that the session does not have. A Compare row adds your pick, `New` until you open the session, and `Round 2` or higher for a later round.

- The page checks for changes every 2 seconds, so a new session needs no new address. After your answer, the session moves into the second group. A new round can move an old Feedback session back into the first group. The page keeps your selection and focus.
- The list starts with up to 20 rows, and **Load more** adds 20. A line says how many rows it draws, for example `20 of 45 sessions`. If a change moves the row with keyboard focus past the last visible row, the list extends to include it.
- The search finds each session, also one that the list does not draw. Each word must be in the title, the Herdr space, the repository, the workflow or the session ID. Upper and lower case are the same.
- A Splice session with an outcome is closed and does not wait for you, also when you answered no item.
- With no session, the page shows how to start one.
- The [mirror](../mirror/README.md) is read-only. Its rows have no action.

### Archive, restore and delete

- **Archive** takes a session out of the list and out of the waiting count. The record does not change, and a direct link still opens the session. An agent that waits for the session still gets your answer. A new round of an archived Feedback session puts it back in the list.
- **Archived** above the list shows the archived sessions. **Restore** puts one back.
- **Delete** shows only on an archived session.

Warning: **Delete** removes the session from the disk for good. There is no undo. An agent that still waits for the session gets the error `NOT_FOUND`, and its `wait` ends with exit code 1. The text tells the agent not to create the session again.

The page asks before it archives a session that needs an answer or waits for the agent, and before each delete. The delete question names the title.

A record that Walkr cannot read gives a row with the error code. **Archive** and **Delete** then ask first and warn that Walkr cannot read the record. The question names the session ID.

The page reads only the Compare root and the Feedback root. A record of a [retired mode](modes.md#retired-routes-and-records) gives no row and no error.

## The decision panel

| Part | Content |
| --- | --- |
| Your decision | The heading. After the submit, it holds the result: the pick, the next round, the note and the outcome of the agent. A round from your feedback shows as "Next round: from your comments and note." |
| Pick one option | One card for each option: its label, its `summary`, the mark `Recommended` on the option that the agent recommends, and a small preview. The last card is **No option fits**, with no preview. |
| Next round cards | Only when the agent sent suggestions, and only after your first selection. They stay when you change the pick. **From my comments and note** comes first, then one card for each suggestion with its label, its `summary` and its preview, when it has them. Round 20 has none. |
| Note | At most 8000 characters. It keeps its text and focus when the page reads the session again. |
| **Submit (done)** and **Next round** | See [Pick, comment and submit](compare.md#pick-comment-and-submit). The page sends nothing for another session than the selected one. |

- A click anywhere on a card picks it, also on its preview. The picked card has a coloured border and background.
- Each set of cards is one radio group. The arrow keys move the pick. `Tab` enters the group at the picked card, and the next `Tab` leaves it.
- In the side column, each card has its own row. In the stacked layout, cards share a row when each one can be at least 170 px wide.
- A preview of `text` or `markdown` shows the first 8 lines without blank lines, at most 600 characters. A preview of `html` is a frame at a third of its size. A preview takes no click and no focus, and a screen reader skips it.
- When the first Next round card is out of view as the cards appear, the page scrolls one time, by the smallest amount that shows it above the note and the buttons. The checks of the page never scroll it and never load a preview again.
- While a request waits for its confirmation, you cannot change the cards, the note, the buttons, the comments or **Pick this option**. So a retry sends the same request. A reload shows the same waiting values again. An answer that proves that nothing was saved unlocks them and keeps their text.
- When a session is too large for the panel (64 KB), the panel leaves out the previews, then also the summaries. The option columns still show each option summary.

### The line about the agent

After the submit, a status line outside the A2UI surface shows whether the agent has the result. It has `role="status"`, so a screen reader announces a change. It changes within about 2 seconds, with no reload.

| The session has | The line |
| --- | --- |
| No receipt and no outcome | "Waiting for the agent to read your result." |
| A receipt (`receivedAt`) | "The agent received your result at `YYYY-MM-DD HH:MM`." |
| An outcome and no receipt | No line. The outcome shows in the result, so the agent has it. This is an older session, or an agent with an older command. |

## Pickr

Pickr lets you mark parts of an option and comment on each. It works for `html`, `text` and `markdown`, in both [renderers](#the-a2ui-renderer-preview). In Feedback, it works on [previews and option overviews of the current round](feedback-page.md#pickr).

- **On and off.** The bar button **Pickr on** or **Pickr off** and the key `P` switch it. The browser remembers your choice in `walkr-compare:pickr`. It starts on. The button shows in open Compare sessions, and in Feedback sessions with an open preview or option overview. A session with no such part keeps the stored choice.
- **While Pickr is on**, a click in an option opens the comment dialog. It never follows a link or presses a button, and the wheel does not scroll the option. While Pickr is off, the option and the wheel behave as usual, and the marks stay visible.
- **The frame under the pointer** has a label with up to two parents, the name of the part, dots for the depth, and whether the part is marked.
- **The wheel** toward you selects the next larger part, up to the whole option. Away from you, it selects the next smaller part. It steps at most once every 70 ms. At either end, the frame pulses and stops. After a wheel step, the frame keeps its depth while you move the pointer, until a wheel step returns to the deepest part.
- **Parts of a text or Markdown option** are its blocks: paragraph, heading, list item, code block, blockquote and table row. An option splits into at most 2,000 blocks. The rest of the text stays in one last paragraph.
- **Marks.** A marked part keeps an outline and a badge, also when you scroll or zoom. The list below the option shows the path and the comment of each mark, with a control to remove it. A row opens the comment dialog. After the submit, a row scrolls to the part, and the marks are read-only.
- **The dialog** stays in place while you type, also on a part that an animation moves. A scroll, a zoom or another layout change places it at the part again.
- **Drafts.** Folds, zoom changes and the checks of the page keep the marks. The marks of a submit that waits for its confirmation survive a reload.

### Pickr keys

`P` works when the comment dialog is closed and the focus is not in a text field. The other keys of the first table also need a visible frame under the pointer. The radio groups of the panel keep their arrow keys.

| Key | Action |
| --- | --- |
| `P` | Turn Pickr on or off |
| Wheel, or `[` and `]` | Larger part (`[`) or smaller part (`]`) |
| `0`, `Delete`, `Backspace` | Remove the mark on the part |
| `C`, `Enter`, click | Open the comment dialog for the part |
| `Escape` | Forget the kept depth |

These keys work in the open dialog, also while you type:

| Key | Action |
| --- | --- |
| `Ctrl+Enter`, or `Cmd+Enter` on macOS | Save the mark |
| `Escape` | Cancel and close the dialog |

### When Pickr cannot read an option

Pickr shows "Pickr cannot read this option." when the browser does not let the page read the frame, or when a link moved the frame to another address. It then saves nothing and keeps the existing marks, until the frame shows its own document again. Not verified: Servo, the web view of Sheprd.

A console error `Blocked script execution` for an option frame can come from a browser extension, for example Plasma Integration. The answers and Pickr still work, and Walkr needs no fix. To check, use a browser profile without extensions.

Warning: do not open an option as its own page. A link there moves the whole tab, and the policy of the option does not hold for the page that it opens.

## The A2UI renderer (preview)

**Renderer** switches the whole session between `Current` and `A2UI`. Both show the same live session and use the same draft, and the switch sends nothing. `Current` stays the default until the owner approves the replacement.

- `A2UI` marks the words that an option adds or changes against the original text. It always shows the full text. When the comparison would take too much work, a notice says why there are no marks.
- Neither renderer runs Markdown as HTML.
- The browser remembers your choice in `walkr-compare:renderer`. To force a renderer, put `#<session-id>;renderer=a2ui` or `#<session-id>;renderer=current` at the end of the private page address. This part of the address stays in your browser.

Not verified: accessibility with assistive technology, and the quality of the options of a real model.
