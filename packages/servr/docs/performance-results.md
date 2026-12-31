# The speed of the Servr pages: results and lessons

This page is for a maintainer who changes the delivery of a page. It has the last result of each page and the lessons of the speed rounds. [Measure the speed of a Servr page](performance.md) has the steps and explains the numbers. The results of earlier rounds are in the Git history of `packages/servr/docs/performance.md`.

Each number is of one time and one data set, so compare a new run only with your own.

## What is a good value

These are goals. No check of the kit enforces them.

| Number | Goal |
| --- | --- |
| Your page after a change | Not worse than before the change |
| Bytes of the first view of an app page | At most 120 KB on the wire |

## The weight of each page

The last run of `scripts/servr_measure.py` is of 2026-12-31 (UTC), on the development host, with a scratch server without data:

| Page | Requests | Wire B | HTML B | JS B | CSS B | Elements | Cold s | Warm s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `/travelr` | 7 | 23,596 | 926 | 5,203 | 14,417 | 51 | 0.001 | 0.000 |
| `/artifactr` | 10 | 31,059 | 1,617 | 12,210 | 13,102 | 98 | 0.001 | 0.001 |
| `/configuratr` | 12 | 81,272 | 31,505 | 23,522 | 21,432 | 2,518 | 0.161 | 0.042 |

The last run with real data is of 2026-12-07, on the public host, with 138 artifacts and 238 Travelr sessions. servr did not compress its answers yet, so today the bytes are nearer to the column of gzip:

| Page | Requests | Wire B | gzip-9 B (computed) | Elements | Cold s | Warm s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `/travelr` | 4 | 750,160 | 83,400 | 11,133 | 0.0203 | 0.0160 |
| `/artifactr` | 7 | 214,249 | 37,132 | 2,254 | 0.0158 | 0.0049 |
| `/configuratr` | 9 | 340,042 | 81,773 | 2,093 | 0.2578 | 0.0267 |

## Lessons

The first four took the phone LCP of the Walkr app page from 3,896 ms to 1,476 ms.

1. **Name every file in the first page.** A file that the browser finds only after a script costs one more round trip of 562 ms. `modulepreload` and `preload` links took 1,060 ms off the Walkr page. On the app pages of servr, the `Link` header of `route-preloads.json` took 728 ms off `/travelr`. The addresses in `packages/servr/app/src/route-reads.json` must equal those of the client, with the query. Else the browser reads twice.
2. **Stay within 6 requests.** servr speaks HTTP/1.1, and a browser opens 6 connections to a host. 16 requests came in three waves. One JavaScript file and one style file (speed round 2, `bundleStrategy: 'single'`) made one wave and took off 800 ms more.
3. **Start the first read from a script at the top of `<head>`.** A `preload` link cannot send the page token of Walkr. The script must stand before the style sheets, or it waits for them. It reads the token from `<html>`, because the body is not there yet. The policy needs the hash of the script.
4. **Draw the first view on the server.** The Walkr server puts the rows of the session list into the page, so the first paint needs no script. The app must draw rows of the same size in the same place, or the browser records a later, larger paint.
5. **Keep out what the first view does not need.** The Feedback code in the bundle cost about 10,000 B. `feedback.js` and the A2UI renderer load on demand. The first A2UI pane then comes after 4.35 s in place of 2.46 s. Configuratr reads one explanation when you open it, not all 112 KB.
6. **Do not put the scripts into the page itself.** The page has `no-store`, so each view would load about 90,000 B again (estimated, not measured).
7. **Pass `Accept-Encoding` on.** Without it, servr compressed the files of Walkr itself, and the first view had 97,649 B in place of 88,544 B. With it, the stored Brotli files go out. The Walkr server does not compress its classic files, so that page is smaller through servr.
8. **Let the app take over between two tasks.** The Walkr page waits one macrotask, then replaces the drawn rows with `flushSync`. The blocking time stays 0 ms, and nothing flashes.
9. **Expect a later first paint of an app page.** The shell, the code of the page, and the first read come one after the other. With the shell in the cache, `/artifactr` painted at 2,636 ms in place of 4,180 ms, before the preloads.

### Lessons for a run

- The app page of Artifactr draws only the visible rows. So its number of elements depends on the window, and its repeat view grows with the titles of the first 200 items.
- In a new browser context, the cache does not always keep the static files. Then a repeat view of a classic page loads everything again.
- At a high load of the computer, the desktop numbers vary by a factor of two.
