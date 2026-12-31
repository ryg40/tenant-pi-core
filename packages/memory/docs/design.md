# Design of the memory viewer

This page gives a developer the rules for the page of [the memory viewer](../README.md) in `ui/`, with their reasons.

A reader of the viewer comes with one of two questions:

- "What do my agents remember about X, anywhere?" The view **All memory** and the search answer it.
- "What is in this one store?" The view of one source answers it.

## The rules behind the page

- **It only reads.** The viewer must never change a memory, a note or a wiki page of a source. `check-readonly.mjs` refuses a write call in the code. The one exception is [the review of AgentCore records](sources/agentcore.md#review), in a source with the setting `review`.
- **Facts of a store and labels of the app stay apart.** The reader shows the text of the source, then its metadata, then the labels of the app. So nobody takes a label for a fact.
- **Content stays in memory.** There is no lasting cache, no log of content, and no automatic export.
- **What costs money waits for a click.** **All memory** loads when the page opens. AgentCore has a cost for each read, so its records load only on request. Such a source is called lazy.
- **Scores are not compared.** Each store ranks its matches in its own way, so the search shows one group for each source and never one mixed list.
- **Content is never markup.** The code has no `innerHTML`: a text of a memory could hold HTML. The server also sends strict headers: `no-store`, a content security policy, `nosniff`, and `no-referrer`.
- **The sample mode is safe.** It uses invented records, no login, and no network call. The banner says so.
- **In servr, the viewer has no login of its own.** It answers only the server that started it, with [a secret of that start](../../servr/docs/web-app.md#the-memory-section). A standalone run uses HTTP Basic with a password file.

## Colors and themes

The viewer is one section of the local web app of the kit. It has the eleven themes of Artifactr and Walkr, with Torch Light as the default. One stored choice, the key `human-review:theme`, serves all sections. An old value such as `system` gives Torch Light. The page stores nothing else in the browser.

`ui/theme.css` is a copy. Change a palette in its source, `packages/walkr/src/theme.css`. `ui/app.css` maps its own names to the theme in one block at the top.

The bar at the top is the same as in the other sections: the name of the section, the links in the groups Live and Preview, the search, and the list **Theme**. It stays at the top of a wide screen.

The color and the logo of a source belong to the source, not to the theme:

- The color marks only a source. It is a line of 4 px beside its entries (2 px in the rail), the color of its name, and its part of the bar of counts. The name is always written too, so the color never carries a meaning alone.
- A logo stands on a white plate in each theme. A logo that does not load, or a source of an unknown type, shows an empty plate beside the name.

| Source | In light themes | In dark themes |
| --- | --- | --- |
| OpenViking | `#0B6F60` | `#4CC2AE` |
| okknow | `#7B4BC4` | `#B99AF0` |
| llm-wiki | `#855600` | `#E0B04F` |
| hermes-memory | `#B4335A` | `#F08AA8` |
| AgentCore | `#2660A0` | `#7FB2EA` |

Keep a contrast of at least 4.5:1 for each light color on the white ground and on a pane, because names are written in it. Panes are flat, with no `backdrop-filter`.

## Type

| Text | Font | Size |
| --- | --- | --- |
| Interface | `--sans` of `ui/theme.css`: Avenir Next, Nunito Sans, and system fonts. No web font | 12.5 px, line height 1.45 |
| Headings | The same, weight 700 | 18 px for the page, 13.5 px for a section |
| Text of a memory | `ui-serif`, Charter, Georgia | 12.5 px with line height 1.5 in the reader. 11.5 px in a list, at most 72 characters a line |
| Identifiers, addresses, and dates | `--mono` of `ui/theme.css` | 11.5 px |

Labels use sentence case. Only the group names Live and Preview in the top bar are in capitals.

## The views

**All memory** has three parts:

- **The bar of counts** has one segment for each source, as wide as its share of the counted entries, with 2 px between two segments. A source with no count or with zero has no segment, and the table says why.
- **The table of sources** has one row for each source: source, state, entries, newest entry, and largest scopes. The name opens the source. It is a table, so that the columns can be compared.
- **The recent list** has the newest entries of all sources, each with the name of its source.

**The search** has one switch and one count for each source. Lazy sources are off until the reader selects them. With no source selected, the page sends no request, because the server would then use its own default.

**The view of a source** has a path bar, the list, and the reader. The path bar shows the source, each folder as a link, and the open entry as its last part. A long path wraps. The search of a lazy source without a path covers all its namespaces, and says so.

At 900 px or less, the columns stand one below the other, the reader opens as a page, and the path bar stays above it.

## The rail

The rail at the left has one entry for each provider, with **All sources** at the top. All OpenViking sources stand under one entry, with one item for each agent user. The groups come from the type and the name of each source, so a new agent user needs no change in the code.

**When it reads.** Each level of folders is one request, so the rail reads no folder when the page opens. It reads when the reader opens a level or enters a source.

- To show the open folder in the tree, it reads the levels above it, one after the other from the root, at most 12 for one view. It stops at a level that does not list the next one, so a wrong path costs no more reads.
- A closed tree reads nothing. The path bar still shows the whole path.
- For a lazy source, it reads only the root. The root lists the namespaces without a request to AWS. A namespace has no control to open it: its link loads it.
- After the read of a namespace, also a refused one, it reads only the root again, to show the new states.
- An answer for a level that is closed by now, or for a source that is no longer open, changes nothing on the page.

**What stays open.** A tree that a link opened closes when the reader enters another source. A tree or a group that the reader opened or closed stays so while the rail is drawn again. Only entering a source opens it again.

**What it shows.** A folder has its count when the source gives one. One mark shows the current place: the folder, or the source when the tree does not show the folder. A failed read offers **Try again**, and the focus stays on that button when it fails again. A long name is cut, and its title has the whole name. Below the sixth level, the tree moves no further to the right. The rail scrolls by itself.

At 900 px or less, the button **Sources** opens the rail and moves the focus into it. Escape or a chosen source closes it. Escape gives the focus back to the button, and a chosen source moves it to the content.

## States

A failure in one source must not hide the others.

| State | What the reader sees |
| --- | --- |
| Loading | A message that names the read. A list of entries also has `aria-busy` |
| Empty | Whether a folder, a search, the recent list, or the list of sources is empty |
| Partial | A notice that the read does not cover the whole source, and the notes of the source |
| More | A link to the next page in a folder. In the search, a link to the source, and in the search of one source, the advice to narrow it |
| Failed source | Its own error. The other rows and groups still work |
| Stale | The word `Stale`, the error, and the details. The old counts and data stay |
| On request | `On request` in the table. Only a namespace that is not loaded says `Load namespace · reads AWS` |
| Namespace | Loaded, empty, partial, denied, or failed. A failed or denied one keeps its message and says that a new try reads AWS |

- The view of a source shows its data before the status arrives. A late status changes only the view that asked for it, and a failed status adds a notice and removes no data.
- A refused namespace shows its refusal in the list and in the rail, and stays the last part of the path bar.
- A search shows the path and the message of each failed namespace beside the results.
- Two sources of one type share a color, stand beside each other, and keep separate segments. The full name, for example `OpenViking · Alice`, shows everywhere except in the rail, where the item has only the agent user.

## Keyboard, focus, and motion

- The page works with the keyboard alone, and each control has a visible focus ring.
- `/` goes to the search. Escape closes the reader. The arrow keys, Home, and End move in a list and in the rail. In the rail, Right opens the folders of a row and Left closes them.
- The skip link goes to the content without a change of the address.
- The focus stays on a search switch when the results arrive. The reader has a link back, also while it loads or after a failure. When it closes, the focus goes back to its entry if that is still in the list.
- Lists and the reader load apart from each other: closing the reader neither repeats nor stops the read of the list.
- The only motion is a fade of the reader of 120 ms. `prefers-reduced-motion` turns it off.

## How the reader shows a text

- The raw view and **Copy text** use the text as the source gave it. Plain text keeps its line breaks.
- Markdown becomes DOM text nodes, never parsed HTML. Only an `http` or `https` address becomes a link, and it opens only when the reader selects it. Images never load.
- Hostile text must not make the page slow. Quotes nest at most eight levels, and deeper marks stay as text. The label of a link has at most 300 characters. The code reads a line in one combined scan, and the end of a heading backwards.

## The browser check

`tests/browser/browser-check.py` drives Chrome with Python Playwright against a sample server on a loopback address. It refuses a server that is not in sample mode.

It uses the real page and its security policy, but replaces the API replies by `browser-fixtures.mjs` and `scenarios.json` beside it. So it can show stale sources, all states of a namespace, and errors for one namespace without a live store. A refused namespace is an HTTP error there, as from the server. Held replies prove that the data of a source comes before its status.

It checks the page, not the adapters. Keep these files out of `sample/`, which the running viewer uses.
