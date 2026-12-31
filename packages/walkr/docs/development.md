# Development

This page explains the design of Walkr to a developer who changes the code. [The A2UI module](a2ui.md) and [HTTP interface](http.md) are the references.

## The build of the app page

[The server page](server.md#turn-the-app-page-on-or-off) has the commands. The classic page is `src/compare.html` with `src/compare.js`. The app page reuses its code: Svelte components draw the bar with its links, filters and theme picker, the session list, the session header, the alert and the option tabs. A thin Svelte wrapper holds the fixed DOM IDs for the plain JavaScript of `src/compare.js`: the option stage, the frames, Pickr, the decision panel and the Feedback board.

**The build folder** is `app/build/`. Each build has a folder named by the hash of its source: the files of `app/` and the page code of `src/` that the app loads. The link `current` names the build that the server sends. `previous` names the one before it, so an open page still finds its files after a new build. A build removes only older build folders that no link names.

**The files** are minified and have a hash of their content in their names. Brotli and gzip copies lie beside them. The browser keeps them for a year, so a later visit loads none of them again.

**The load order** aims at a first view without waiting for the JavaScript:

1. The app is one JavaScript file and one CSS file, and the fallback page names both, so the browser asks for the whole first view at once. `walkr build` adds a preload link for each entry and page node of the Vite client manifest, with its static imports and CSS, that the page does not name yet. The build stops with exit 3 when the manifest is missing, names no entry, or names an entry with no file.
2. A script at the top of the page, before the stylesheets, restores the saved theme and starts the first read of the sessions. The page code takes that answer once.
3. The server draws the markup of `src/compare.html` with the first 20 rows of the session list into the fallback page, at the marker `<!--walkr-page-->`. The browser paints it when the stylesheets are in.
4. When the JavaScript runs, it reads the drawn rows, removes the static copy and mounts the Svelte components in one frame. So there is no flash and no second largest paint.

With no session, or when the read fails or takes too long, the server draws nothing and the app draws the page. The time of a row is in the local time of the server until the JavaScript draws it in the local time of the browser.
The Feedback view and the A2UI preview are not in the bundle. The page loads `/_walkr/compare/feedback.js` or `/_walkr/compare/compare-a2ui.js` when it needs one, the same files as the classic page.

## The decision panel

The panel of Compare is one A2UI v1.0 surface. The page builds its messages itself (`decisionMessages()` in `src/compare.js`). No agent sends a surface to this page.

- **Submit (done)** sends `{ actionId, pick, comments, note?, pickr? }`. **Next round** adds `nextRound`: the `roundId` of the selected suggestion, or `@feedback`. The cards of the next round are a second radio group, bound to `/next`.
- The panel draws again when the Next round cards appear. The new draw keeps the pick, the card, the note with its caret and the focus.
- One A2UI call takes 64 KB. A larger panel [leaves parts out](compare-page.md#the-decision-panel). An HTML preview goes by the path of its frame, so it adds only that path. A result that is larger shows as plain text.

The A2UI renderer of the whole page builds separate surfaces for the round links, folds, tabs, panes and comments. Long texts go in runs of at most 8000 UTF-16 units in separate calls. No run is a summary. The word comparison stops at 64000 UTF-16 units in total, one million alignment cells or 200 marks.

## The Feedback surfaces

`createA2uiHost` draws every part of the Feedback page from checked messages, one surface for each `apply` call.

- **Layout surface** `fb-layout`: the board (outcome, wall, empty line, the heading `Done · N of M`, Done stack) and the dock (receipt, batch). Each item has one slot `slot-<index>`, in the order of the tiles. A slot of the wall carries `walkr_tileWidth`.
- **Item surfaces** `fb-item-<index>`: the folded tile, the unfolded tile or the Done row. Each title is a Button with `walkr_expanded` and the action `toggleTile`, inside its heading. An unfolded body starts with one closed fold `Earlier rounds (n)`, with an agent turn and an owner bubble (`walkr_chatRole`) for each round. Then come the current round and the saved answer or the composer (`walkr_composer`). An item with many rounds or a text preview over 8000 characters spills into child surfaces, so that each call stays inside 200 components and 64 KiB.
- **Batch, outcome and receipt surfaces** `fb-batch`, `fb-outcome` and `fb-receipt`: the outcome is the first part of the board. The other two mount in the dock.

A start `height` of the request goes through A2UI as `walkr_frameHeight`. `fit` does not: the page reads it from the session and measures the frame itself.
The unfolded tiles, the active item, the zoom, the scroll of a body and its open folds live in memory until the page loads again. A check that changes the order keeps them.

## Tests

Run `npm ci --ignore-scripts`, then `npm test` in this package. The tests use real servers with credentials, disposable roots and jsdom for the page.

| File | Covers |
| --- | --- |
| `test/compare.test.js` | The store, the routes and the frame policy, the page with its controls, and the command with its background server |
| `test/a2ui.test.js` | The A2UI module |
| `test/compare-mirror.test.js` | The GET-only mirror and the copy script |
| `test/retired-routes.test.js` | The write routes of the retired modes answer 404 and create no file |
| `test/server-lifetime.test.js` | The idle stop, and the replacement of a server of an older protocol |
| `test/app-page.test.js` | The app page with a fixture build, and the fallback to the classic page |
| `app/tests/` | The app itself. Run `npm test` in `app/`. |
