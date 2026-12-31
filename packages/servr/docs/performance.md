# Measure the speed of a Servr page

This page is for a maintainer who changes a page of servr or its delivery. [The results so far](performance-results.md) has the last numbers of each page, the marks for a good value, and the lessons.

Two rules make two runs comparable:

- Compare a host only with the same host and the same data. The number of artifacts, Travelr sessions, and other data decides most of the weight of a page.
- Run both at a similar load of the computer, and write the load down (`uptime`).

## Choose the script

| Question | Script |
| --- | --- |
| How large is the page, how many files does it need, and how fast does the server answer? | [`scripts/servr_measure.py`](../../../scripts/servr_measure.py), without a browser |

## Measure the weight and the answer time

You need a checkout of the kit and a running servr. The commands run in the checkout. When servr does not use the port 6790, add `--port <port>`.

Known fault: in the core edition, the script stops with exit 3 and `/chat answered 404`, because it also asks for a page that this edition does not have.

1. Restart servr and open none of its pages, so that the first answer is really cold. Without a restart, `cold s` is only the first request: servr can answer it from its last inventory of Configuratr, also an old one.
2. Measure before the change. The table goes to the screen, and `--json` gives each file and each run:

   ```sh
   python3 scripts/servr_measure.py            # a table
   python3 scripts/servr_measure.py --json     # each file, each status and each run
   ```

3. Make the change, and restart servr with the changed code. [The reload rules](development.md#reload-rules) say why, and what a change of an app page needs.
4. Measure again, before you open a page, and compare the row of your page.

The script has no option for one page. It always measures `/travelr`, `/artifactr`, and `/configuratr`.

### What each number means

| Column | Meaning |
| --- | --- |
| `req` | The HTML and each file, one time each |
| `wire B` | The bytes on the socket, with the status line and the headers. The script accepts `gzip`, `deflate`, `br`, and `zstd`, so a compressed answer counts with its compressed size |
| `body B` | The bodies as sent, without the headers. Compare this one with a sum of file sizes |
| `html B`, `js B`, `css B`, `other B` | `body B`, split by content type |
| `gzip-9 B` | What the decoded bodies would weigh with gzip level 9 (computed) |
| `elements` | The start tags in the HTML of the first run, without the elements that a script adds |
| `cold s`, `warm s` | The time from the connect to the first byte, as `time_starttransfer` of `curl`. `cold` is the first of the `--runs` requests of the HTML (3 by default), and `warm` the median of the others |

- The files of a page are each `src` and `href` of a `<script>`, `<link>`, or `<img>`, then the static imports of each script and the `@import` lines of each style sheet, to the end. A dynamic `import()` shows as `lazy` and is not read.
- Each page counts as a first view with an empty cache, so a shared file counts for each page.
- A browser also loads what a script asks for later, for example `/api/state`. So its number of requests can be higher.

### What the script does not do

- It sends only `GET`, only to a loopback address, and only for the pages and the files below `/static/` and `/_app/`.
- It never asks for `/login`, a path below `/api/`, or a path whose request changes something, such as `/walkr`, `/logout`, and `/memory` (`STATE_PATHS` in the script). It lists a link to another path as `skipped`.
- It signs in with the local token of `~/.local/state/tenant-servr/cli-token`, or below `$XDG_STATE_HOME`, and never prints it. `--token-file` names another file.
- It follows no redirect. A page or file that does not answer 200 stops the run with exit 3, because a missing file would make the page look lighter. Exit 2 is a refused argument or token file.

## What no run has measured

- The public site through its proxy and its login.

## Speed rounds and results

[Results and lessons](performance-results.md) has them, with speed round 2 of the Walkr page (all files in one wave of requests).
