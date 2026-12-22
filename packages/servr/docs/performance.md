# Servr performance

This page gives the method and the baseline numbers of the page weight and the times of each Servr page. A later change of the delivery or of a page compares with these numbers. Run the same method again after the change, on the same hosts.

The numbers are of two hosts:

| Host | Use | System | Servr code | Measured |
| --- | --- | --- | --- | --- |
| Development host | the local address only; a small artifact store (2 items) and no Travelr data | Debian 12, Python 3.11.2 | server process of `3a66edb6`; static files read from the checkout at `08416932` (only the Configuratr files differ) | 2026-12-07 |
| Public host | the public site, 138 artifacts, Travelr with 238 sessions (`page.json` 294,404 B) | Fedora 44, Python 3.14.10 | script run: the code of `3a66edb6` plus one change that was not on `main` on that date | 2026-12-07 |

The data of a host decides most of the weight of the Travelr and Artifactr pages. So compare a host only with the same host.

## The measure script

[`scripts/servr_measure.py`](../../../scripts/servr_measure.py) measures the first view of each page with plain HTTP requests. It needs the running server and its CLI token.

```sh
python3 scripts/servr_measure.py            # a table
python3 scripts/servr_measure.py --json     # each file, each status and each run
```

- Pages: `/travelr`, `/artifactr` and `/configuratr`.
- Safety: the script sends GET only. Each request passes one allow-list: the pages and a file below `/static/`.
  It never requests `/login`, a path below `/api/` or a path of `STATE_PATHS`, the paths whose request changes state: `/walkr` (that GET starts `walkr-compare`), `/_walkr/`, `/logout`, `/memory` and the write paths of Artifactr and Configuratr.
  A link to another path is listed as skipped. A page or a file of a page that does not answer 200 stops the run with exit 3: a missing file would make a page look lighter. The script follows no redirect.
- Sign-in: the header `X-Tenant-Servr-Token` with the CLI token of `$XDG_STATE_HOME/tenant-servr/cli-token` (default `~/.local/state/tenant-servr/cli-token`). The host is a loopback address only. The script never prints the token.
- Files of a page: each `src` and `href` of a `<script>`, `<link>` or `<img>` tag of the HTML, then the static imports of each script and the `@import` lines of each style sheet, to the end. A dynamic `import()` is listed as lazy and not fetched. A file that more pages use is counted for each page: each page is a first view with an empty cache.
- Requests: the HTML and each file, one time each.
- Bytes on the wire (`wire B`): the bytes received on the socket, with the status line and the headers. The request sends `Accept-Encoding: gzip, deflate, br, zstd`, so a compressed answer counts with its compressed size.
- Bodies (`body B`): the bodies as sent, with no status line and no headers. Compare this column with a number of bodies only, for example a sum of file sizes.
- By type (`html`, `js`, `css`, `other`): the bodies as sent, split by content type.
- `gzip-9 B` (computed): the sum of each decoded body after gzip level 9. It shows what compression would give.
- Elements: the count of start tags (`<` and a letter) in the HTML of the first run. It does not count elements that a script adds.
- Time to first byte: from the connect to the first byte of the answer, as `time_starttransfer` of `curl`. Each page gets 3 GETs of its HTML (`--runs`). Run 1 is cold. Warm is the median of the other runs.
- A cold time is cold only when no other client loaded the page shortly before: the server keeps the Configuratr inventory for 60 s.

## Baseline

### First view by the script, development host

Run at 2026-12-07T20:54:06Z, `--runs 3`.

| Page | Requests | Wire B | Body B | HTML B | JS B | CSS B | Other B | gzip-9 B (computed) | Elements | TTFB cold s | TTFB warm s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `/travelr` | 4 | 78,775 | 77,454 | 1,507 | 2,667 | 73,280 | 0 | 15,377 | 38 | 0.0007 | 0.0004 |
| `/artifactr` | 7 | 66,613 | 64,367 | 5,574 | 24,403 | 34,390 | 0 | 19,111 | 108 | 0.0018 | 0.0005 |
| `/configuratr` | 9 | 353,736 | 350,885 | 225,677 | 58,046 | 67,162 | 0 | 84,115 | 2,130 | 0.5752 | 0.0319 |

### First view by the script, public host

Run at 2026-12-07T20:54:10Z, `--runs 3`, from a copy of the script outside the checkout.

| Page | Requests | Wire B | Body B | HTML B | JS B | CSS B | Other B | gzip-9 B (computed) | Elements | TTFB cold s | TTFB warm s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `/travelr` | 4 | 750,160 | 748,837 | 672,890 | 2,667 | 73,280 | 0 | 83,400 | 11,133 | 0.0203 | 0.0160 |
| `/artifactr` | 7 | 214,249 | 212,001 | 153,208 | 24,403 | 34,390 | 0 | 37,132 | 2,254 | 0.0158 | 0.0049 |
| `/configuratr` | 9 | 340,042 | 337,191 | 217,987 | 55,037 | 64,167 | 0 | 81,773 | 2,093 | 0.2578 | 0.0267 |

## Limits

- Not measured: the public site through its proxy and its login.
- The measure script counts the files that the HTML names and their static imports. A browser also loads what a script asks for after the start, for example `/api/state`.
- Each number is of one time and one data set. A host with more artifacts or Travelr sessions gives larger pages.
