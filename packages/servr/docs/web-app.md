# The sections of the web app

servr shows its sections at one address, with the same band at the top of each page. Walkr, Travelr, and Configuratr have their own pages.

| Section | Address | What it shows |
| --- | --- | --- |
| [Artifactr](#the-artifactr-section) | `/artifactr`, `/v/<slug>` | The stored pages |
| [Walkr](walkr-page.md) | `/walkr` | The comparisons and feedback requests of your agents |
| [Memory](#the-memory-section) | `/memory/` | The memories of several memory systems |
| [Travelr](travelr.md) | `/travelr` | The progress of the work across repositories |
| [Configuratr](configuratr.md) | `/configuratr` | The kit and its settings on this computer |

The root page `/` has one link for each section. When the package of a section is missing, the section stays in the band and its page says in one sentence what is missing.

`servr start` starts the web app and the memory viewer. The live Walkr server starts at the first use of `/walkr` or of a `walkr-compare` command, and it stops by itself after 45 minutes without use.

## The band

The band has a link for each section in two groups, the list **Theme**, and **Log out**. The group Live has Artifactr and Walkr. The group Preview has Configuratr, Travelr, and Memory.

The Walkr page has the links of the band only through servr or on the public origin. On the own port of the Walkr server it has none.

### The badges

- **Artifactr** counts the pages that you have not opened. A page counts until you open its viewer or mark it as seen. A download or **Open alone** does not count as opened. An archived page does not count.
- **Walkr** counts the Compare and Feedback sessions that wait for you. An open Compare session waits. A Feedback session waits while it is open or partly answered, unless it waits for the agent. The count also works while the live Walkr server is off.

With a count of 0 or after a failed read, there is no badge. The page reads the counts when it loads, every 60 seconds while you see it, and when you come back to it.

servr keeps the pages that you opened in `~/.local/state/tenant-servr/artifactr-seen.json`, with mode 0600 and one list for each user. Each page from before the first start with this file counts as opened. When the file cannot be read, the count starts at 0 again.

### Themes

The list **Theme** has eleven themes. Torch Light is the default. One choice holds for each section, also for Walkr, and the browser keeps it. The light or dark setting of your system does not count. The theme also holds for the Markdown pages in the viewer. A stored HTML page keeps its own colors.

## The Artifactr section

`/artifactr` shows the stored pages as a table with 15 rows, or as a gallery with 12 cards. Search, filters, and sorting cover the whole list, not only the page that you see.

servr has two forms of this section, [the app page and the classic page](app-pages.md). The classic page puts the latest change first, and the app page the newest upload.

### Find a page

- Words in the search box match the title, the file name, the repository, or the type.
- Choose a repository, or write `repo:"<name>"` in the search box.
- **New only** shows the pages that the badge counts, and turns off when none is left. These rows have the word "New". When the count cannot be read, the app shows no such mark.
- On the app page, **Group by repo** groups the list by the repository name. On a phone, use **Filters** and **Select**. While **Select** is on there, the title shows the details.
- The address of the list holds your search and your place, so you can keep it as a link.

### Look at a page

- Choose the title or **Open viewer** to open the page in the viewer. In the app, choose the picture or the line below the title to see the details without opening it.
- In the viewer, a bar shows the facts of the page, a link to the list, and the links **Newer**, **Older**, and **Open alone**. **Newer** and **Older** leave out archived pages.
- When a page has a new version, the viewer offers **Reload**. It does not load the page again by itself. When the page is gone, the bar says so.
- A Markdown page shows code blocks with a language name in color. A language that the viewer does not know stays plain text.
- The list looks for changes every 3 seconds while you see it.

### Archive and delete in the browser

Warning: **Delete** on the archive page has no undo.

- **Archive** moves a page to `/artifactr/archive`. **Restore** there moves it back. The archive list has 15 rows for each page, the newest first.
- **Delete** is only on the archive page. The app page first lists the pages in a dialog with a separate button. On the classic page, the first click changes the button to **Confirm delete**, and a second click within 0.5 to 4 seconds deletes the page.
- In the app, check rows one by one or with Shift and a click for a range. The checks stay when you change the page of the list. A check for a page or a group takes only what you see. **Select all new** takes all pages that you have not opened, when no search or filter is set.
- The app changes one page at a time. You can undo a finished archive or restore. You cannot undo **Mark as seen** or a delete. When the app calls a result unknown, look at the list before you try again.
- An archived page still expires by the [retention](pages.md#delete-old-pages-by-age).

## The Memory section

Warning: with a settings file, `/memory/` shows private memory. It is behind the login of servr. On Linux, servr also accepts only a connection of your own user.

`/memory/` shows [the memory viewer](../../../docs/guides/memory-viewer.md), a read-only page of the package `packages/memory`. That guide has the steps to add it. [Add a source](../../memory/docs/add-a-source.md) has the steps for the settings file `~/.config/tenant-servr/memory-sources.json`. Without that file, the viewer shows sample data and says so. When the file is not private, the viewer does not start, and the page says why.

- servr runs the viewer as a child process on `127.0.0.1` with a free port. It starts with the server, or again at a request when it is gone. It stops with `servr off` and when servr is gone.
- The viewer needs Node 24 or later and its dependencies. servr takes the first such `node` on its own `PATH`. Without them, servr still runs, and the page says what is missing.
- The viewer answers only servr. At each start, servr gives it a secret through standard input and adds that secret to each request. The secret is in no argument, variable, file, or log, and a browser never gets it.
- servr passes only a fixed list of requests: the files of the page, its reads, and the review of a record. A path with `..`, an encoded dot, or a double slash never passes. Each other path gets 404, or 405 for a `POST`.
- No part of a request chooses the host or the port of the viewer. A redirect from the viewer becomes 502.
- A request of another web page gets 403. On the public origin, only the reads pass, and the review write answers 404.
