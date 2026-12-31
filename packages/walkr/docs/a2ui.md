# The A2UI module

[A2UI](https://a2ui.org/) (Agent-to-User Interface, Apache-2.0) describes a user interface as JSON data, and the page draws it with its own components. `src/a2ui.js` and `src/a2ui.css` are the small A2UI v1.0 renderer of Walkr, with no external dependency. This page is for a developer who changes it or sends it messages. The page and the tests load the same file.

```js
import { checkA2uiMessages, createA2uiHost } from "./a2ui.js";
checkA2uiMessages(messages);   // { ok: true, messages, surfaces } or { ok: false, error }
const host = createA2uiHost(document, { onAction, onChange });
host.element;                  // Put it in the page.
host.apply(messages);          // { ok, errors }: one boundary for each surface
host.close();
```

## Behavior

- The module takes the messages `createSurface`, `updateComponents`, `updateDataModel` and `deleteSurface`, and the components of the basic catalog.
- A Button with `action.event` gives the A2UI `action` message to `onAction`. The module sends nothing to a server.
- `onChange({ surfaceId, path, value })` follows each write of an input to the data model.
- `updateDataModel` changes the bound values in place. `createSurface` and `updateComponents` draw the surface again.
- A control acts only for the current draw of its surface. After a new draw, a delete or a failed draw, an old Button sends no action and an old field writes nothing.
- Each surface has its own boundary. A refused or broken surface shows an error line, and the other surfaces of the call go on.
- The draw uses only `createElement`, `textContent` and classes. The page policy stays `script-src 'self'; style-src 'self'`. Only the frames of `walkr_optionDetails` and `WalkrFrame` load a document.
- The check never throws. It refuses a value that it cannot read, a key `__proto__` anywhere in a message, an unknown component or property, and a media URL other than `https:` or `http:`. A media item draws only as a link.

**Checks of an input.** `@checks` takes the functions `required`, `length`, `and`, `or` and `not`, and a `@path` binding. A failed check disables a Button and shows its `message`. `required` counts a text of spaces as empty. `length` measures a text, and a list or an object fails it. A rule that the budget of the draw cannot finish fails as a whole, also inside `not` or `or`. A click on a Button checks again with a budget of its own.

**Not supported**: `regex` and the other check functions (a pattern can stall the page), function call actions, `@accessibility`, `@catalogId` and other catalogs.

## Limits

The constants are `A2UI_LIMITS` and `A2UI_DRAW`.

| Limit | Value |
| --- | --- |
| One call | 8 messages, 64 KB of JSON, 200 components, 4 new surfaces, a JSON depth of 32 |
| One surface | 200 components. The tree from `root` expands to at most 2000 drawn components. |
| One draw | 2000 component instances, 64 K text characters and 10000 condition steps of `@checks`. A key of a bound object counts as one step. The conditions and messages of `@checks` count too. A draw that runs out stops with the line "Surface too large". |
| A `formatString` text | Read one time. Each character of the template and of each inserted value counts against the text characters. |
| One template | 200 items |
| A write to the data model | An array index from 0 to the array length, at most 999. No path step `__proto__`, `constructor` or `prototype`. |

## Extensions

Walkr uses these properties beyond the v1.0 basic catalog. The check accepts them. Other renderers can ignore them. Except `WalkrFrame` and the headings, each one stands in `@metadata.extensions`, the place of the specification for vendor data, because the catalog has no property for it: an option there has only `label` and `value`.

| Extension | On | Content |
| --- | --- | --- |
| `walkr_optionDetails` | ChoicePicker | A list of details for its options, see [Option details](#option-details) |
| `walkr_readOnly` | TextField, CheckBox, ChoicePicker | `true`, `false` or a `{"@path"}` binding. While true, a TextField is read-only and the other two are disabled. The value does not change. The Compare panel binds it to `/locked`. |
| `walkr_maxLength` | TextField | A whole number from 1 to 65536: the most characters that the user can enter. The note of the panel has 8000, the limit of the store. Refused on the variant `number`, because a browser does not apply it there. |
| `walkr_draftKey` | TextField | 1 to 128 visible ASCII characters (`[!-~]`) that name the question whose text the field holds. A renderer that keeps unsent text over a new draw keys it by `(surfaceId, walkr_draftKey)`. Refused on the variant `number`. |
| `walkr_hideLabel` | TextField, ChoicePicker | `true`. The input shows no label text and keeps its accessible name from `label` (`aria-label`). A literal `label` must have nonblank text. |
| `walkr_fold` | Column | A nonblank summary of at most 256 UTF-16 units, or a path binding. Draws `details` with a `summary`. An update of the model keeps the fold open or closed. |
| `walkr_chatRole` | Column | `"agent"` or `"owner"`. Draws one turn of a chat thread (`<article>` with `data-a2ui-role`): `"agent"` with a guide line on the left, `"owner"` as a message bubble on the right. |
| `walkr_composer` | Column | `true`. Draws a rounded message box (`data-a2ui-composer="true"`) with a borderless TextField and an action bar at the bottom. |
| `walkr_tileWidth` | Column | `"full"`, `"half"` or `"third"`, literal only. Draws `data-a2ui-tile-width`. The Feedback page maps it to the tracks of its grid. |
| `walkr_frameHeight` | Column | A whole number of pixels from 160 to 1200, the start height (`style.height` through the CSSOM, like `weight`). A CSS `resize` rule of the page still lets the user drag it. Feedback sets it around an HTML frame whose request has `height`. |
| `walkr_expanded` | Button | `true` or `false`, literal only, not beside `@checks`. Draws `aria-expanded`. When the child is a Text of the variant `h1` to `h5`, the heading holds the button (`data-a2ui-part="heading"`, class `a2-tile-heading`), and the Button ID names the button. Feedback sets it on the title of each tile and Done row. |
| `walkr_display` | Text | `"pill"`, `"pill-accent"`, `"pill-ok"`, `"pill-warn"`, `"code"` (`<pre>`) or `"status"` (`<p role="status" aria-live="polite">`) |
| `walkr_marks` | Text | Up to 200 sorted `[start,end]` pairs in literal text, with no overlap, in UTF-16 units. A range includes the start and excludes the end. Each mark uses one draw instance. |
| `walkr_activeTab` | Tabs | A path binding to the index of the tab, from zero. A selection writes the index. An absent or invalid index shows the first tab. |
| `WalkrFrame` | Its own component | See [Frames](#frames) |
| `walkr_pickr`, `walkr_fitOverview` | `WalkrFrame` | See [Frames](#frames) |
| `variant` `h1` to `h5` | Text | A heading. The v1.0 catalog has only `caption` and `body`. The first A2UI prototype of the kit draws the headings too. |

A Column takes at most one of `walkr_fold`, `walkr_chatRole`, `walkr_composer` and `walkr_tileWidth`. Compare does not use `walkr_tileWidth`, `walkr_frameHeight` and `walkr_expanded`.

`filterable` is part of the v1.0 ChoicePicker. It adds a filter field that hides the options without the filter words, and a line "No option matches". A hidden option keeps its pick. Compare does not set it, because its panel has at most five cards.

### Option details

`walkr_optionDetails` is a list of `{ value, description?, recommended?, preview?, content? }`. `value` names one option of the picker.

- `description` is a text or a binding. It shows below the label, and the filter reads it.
- `recommended: true` shows the mark Recommended.
- `preview` is `{ "text": "..." }` or `{ "frame": "/path" }`. A text is literal, nonempty and already cut by the sender. It draws with `textContent`. A frame path belongs to the origin of the page: no scheme, no host, no query, at most 2048 characters. It draws at a third of its size as an `iframe` with `sandbox=""` (no scripts, an opaque origin, no forms, no popups), `tabindex="-1"`, `loading="lazy"` and no scroll bar. The preview box is `inert` and `aria-hidden`, so a click goes to the option and a screen reader skips it. The filter does not read the preview.
- `content` names one component of the surface, drawn inside the card below the label. The check looks for a missing target, a cycle and the instance budget.
- With `displayStyle: "chips"`, a chip shows no preview, and `content` is refused.

### Frames

The `frame` of a `WalkrFrame` is a literal path, with no external address, query or fragment. `label` is a nonblank title of at most 256 UTF-16 units. The path is one of these:

- Compare: `/_walkr/compare/o/<64 lowercase hex>/<session-id>/<option-id>`
- Feedback: `/_walkr/feedback/o/<64 lowercase hex>/<session-id>/<item-id>[/rounds/<round>]/<preview|option-id>`

`walkr_pickr: true` stands on a current `component` preview or an open option overview of Feedback. Pickr checks the address before it attaches or saves a mark. The server checks the kind and state of the item, also for an option with the name `preview`.
`walkr_fitOverview: true` stands beside it on an open option overview, so that the page can measure the height.

A Compare option and a Feedback frame with one of these two get `sandbox="allow-same-origin"`, never `allow-scripts`. Every other Feedback frame keeps `sandbox=""`. See [the frames of HTML content](http.md#the-frames-of-html-content).
