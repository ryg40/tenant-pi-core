# Maintain servr

This page is for a developer of the package. A user of servr does not need it.

The package uses only the standard library of Python 3 and no database. Node is needed only to build the app in `app/`, for the live Walkr server, and for the memory viewer.
It is separate from `packages/tenantext`, because Pi loads every skill of a package entry. Each command finds the server from its own real path, so a link to it works.

## The files

| Path | What it holds |
| --- | --- |
| `skills/artifactr/`, `skills/servr/`, `prompts/servr.md` | The skills, the two commands in `scripts/`, and the Pi prompt `/servr` |
| `server/cli_shared.py` | What both commands share: the configuration, the addresses, the `/healthz` check, SSH, and the search for the scanner |
| `server/migrate.py` | `servr migrate` |
| `server/artifactr_store.py` | The store, the configuration keys, and the background worker for the pictures |
| `server/artifactr_thumbnail.py` | The renderer. It runs only in a Bubblewrap sandbox |
| `server/servr_server.py` | The server: the route table, the pages, and the policies |
| `server/app_build.py`, `app/` | The build of the app pages, and the static SvelteKit app itself |
| `server/login.py`, `server/key_store.py` | The login and the sessions, and the password systems (only for the command) |
| `server/events.py` | [The event channel](events.md) |
| `server/local_sockets.py` | The owner of a local connection, from the TCP tables of Linux |
| `server/last_result.py` | The cache of slow child commands: it gives the last result and refreshes it in the background |
| `server/band_counts.py` | The counts of the badges |
| `server/walkr_front.py`, `server/memory_front.py` | The Walkr pass and the Memory pass |
| `server/configuratr_page.py`, `_known.py`, `_write.py`, `_snapshot.py`, `_skills.py` | The Configuratr page: its data, the lists of the model fields, the writes, the snapshot, and the skill boxes |
| `server/edition.py` | The agent programs of this edition: Pi always, and another one only when the Herdr skill has its file `scripts/harness_<name>.py` |
| `server/travelr_page.py`, `_records.py`, `_job.py`, `_runner.py`, `_issues.py`, `_issue_jobs.py` | Travelr: the page, the record store, the jobs, the runner, the tracker reader, and the checks and drafts of issues |
| `server/travelr_split.ts` | The Pi extension of the runner. It sends the repeated part of a prompt as its own message, so that the model can take it from its cache, and it sets the user agent `travelr` |
| `server/travelr_initiatives.default.json`, `docs/travelr-sample.json` | The default initiatives, and sample data of schema version 3 |
| `server/web/` | The styles and scripts of the classic pages, with the vendored `marked` and `highlight.js` (see `THIRD_PARTY_NOTICES.md`) |
| `api/openapi.json` | The contract of the routes below `/api/v1/`, written by hand. Tests check each answer against it |
| `systemd/tenant-servr.service` | The unit of [the user service](user-service.md) |

The contracts and numbers have their own pages: [the event channel](events.md), [Travelr records](travelr-records.md), and [how to measure the speed](performance.md) with `scripts/servr_measure.py`, with [the results](performance-results.md).

## Reload rules

- `/static/` files stay in memory with a hash of the bytes and of the scripts that they import. After a change of a file, restart servr.
- The server reads a build of the app as one unit: the fallback page, the hashes of its inline script for the policy, and the list of its files. It takes a new build when `current` changes. When the hash of the source in `app/` does not fit the build, the classic page answers.
- Build files are stored compressed (`.br` and `.gz`). No build output stays in the checkout. The name of a build comes from the hash of the source.
- The server keeps its last read of the store for 2 seconds, so many open pages cost one read.

## The theme file

`server/web/theme.css` has the colors and fonts of the eleven themes. The values are a copy of `packages/walkr/src/theme.css`, because this package also works without Walkr. Change a value there first, then in the copy. A test of `tests/test_servr.py` compares them.

- The choice of the reader is the browser storage key `human-review:theme`, the key of Walkr. The Walkr page runs on the same origin, so one choice serves both. An unknown value shows Torch Light, and no page writes a value by itself.
- `theme.js` stands before the styles in each page and sets the theme before the first paint. Without a script, a page shows Torch Light.
- A stored page is sandboxed and has no storage. The viewer therefore gives the theme to a Markdown page in the query `theme`, and sends a message when the reader changes it.

### The chat tokens

Torch Light (`torch-light`), Statue Light (`statue-light`), Statue Dark (`statue-dark`), and Soft Day (`day`) also have 63 colors for a chat view. Other programs can read these blocks, so their form is a contract. A change of the form breaks such a program.

- The block stands at the end of the rule whose selector list holds `:root[data-theme="<theme>"]`. In this file, the rule of Torch Light has the list `:root, :root[data-theme="torch-light"]`. Each other rule with a block has only its own selector.
- These two lines mark the block, each with two spaces before it and nothing after it:

  ```css
    /* chat-tokens:start */
    /* chat-tokens:end */
  ```

- Between them stand 63 lines and no other line, one token on each. Each line matches `^  --chat-[a-z0-9-]+: (var\(--[a-z0-9-]+\)|#[0-9a-f]{3,8});$`. The name is the one of the chat design with `-` for `_`, for example `--chat-primary-hover` for `primary_hover`. Each block has the same tokens in the order of the chat design.
- A value is `var(--<token>)` for a palette token of the same file, or a hex color in lower case for a color that has no token in one of the two files. It has no `color-mix()`, and `var()` has no second argument.
- The other seven themes have no block. The rule of Torch Light here is also the bare `:root` rule, so these themes get its tokens. In the Walkr file they get none.

## Reasons behind some checks

- **The policy of a stored page** names the host, not `'self'`, because the web view of Sheprd refuses the frame with `'self'`. A `[::1]` host keeps `'self'`, because a policy cannot name an IPv6 address.
- **`/walkr` and Sheprd.** Servo, the web view of Sheprd, sends `same-origin` for a click on a link of the root page. It sends `cross-site` for an address that you type or that Sheprd opens. That request gets the text page with the link **Open the Walkr page**, and a click there passes. The text page cannot be framed, so another site cannot make that click. These facts come from the source of Servo at the pin of Sheprd, not from a capture.
- **The listeners of the Walkr port.** The TCP tables show neither the IPv6-only flag nor the network interface of a listener. servr cannot tell a harmless one from one that gets the connection, so it refuses. A wrong pass could send the agent token to that process.
- **The other checks of `/walkr`.** Linux adds the line of a connection to its tables before servr accepts it, so servr does not try again. A missing line can also mean a closed client or a client in another network namespace. Linux prints the listeners of a table first, so many connections on a busy computer do not reach the limit of 100000 lines. This look is a snapshot and does not prove who serves a later request. On macOS, a record of an older protocol passes when `/health` names that protocol, because `walkr-compare open` replaces such a server without sending the token. A record over 64 KiB, or with a port or a process ID that is no positive whole number, counts as no record.
- **The Memory pass** sends only the headers `Host`, `Origin`, `Accept`, `Content-Type`, `Sec-Fetch-Site`, and `X-Tenant-Memory-Action` to the viewer. For a public request, it sends the loopback host and no `Origin`, so the viewer refuses a review itself too.
- **The Configuratr writes** hold the lock folder `settings.json.lock` of Pi, write a temporary file in the same folder, and rename it. The file keeps its mode, and each other entry stays byte for byte.
- **`servr off` and Walkr.** The command line must be `node <this clone>/packages/walkr/src/server-entry.js`, and `/health` must name the process and the protocol of a private and current record. On Linux, the process must also own each listener on the port. macOS has no such check and no way to pin a process. There `off` reads the argument list from the kernel, and again directly before the signal.
- **`servr walkr-url`** switches the Sheprd link of Walkr off for its call, so Sheprd never gets the address on the port of Walkr.
- **A replaced picture.** The name of a picture has a key from the version, the form, and the drawing rule. At each start, the worker removes pictures of another key. A picture that the user gave has its own name, so a server of an older version leaves it. The new one moves in before `meta.json`, and the old one goes after it, so a failed replace keeps the picture of the version that stays. After an error, the command removes the marker `.replacing` only while `source` is still the old file.
- **An event source without commands.** The counts of Walkr sessions and the event channel read the session files directly. They send the Walkr server no request.

## Where a session stands in Travelr

The app selects a named initiative for a session only when the source of its latest milestone names that session. The app applies these rules:

- The source of a session must have its session key, which is not empty.
- For an event, the link, the kind, the label, and the time must be those of the session. A milestone with only a date also needs the update time of the workstream.
- No other successful session of the repositories of the initiative may end at that same moment. At the end of a page, the app waits for the next page to rule that out.
- The page shows a draft at an issue by the repository and the number of the issue, not by a proposed link.

## Test seams

These variables are for tests, not settings. The command prints a warning line when one is set. The first two hold a command line, split as in a shell.

| Variable | Effect |
| --- | --- |
| `ARTIFACTR_SCAN_COMMAND` | Replaces the scanner. It runs in the scratch repository. Exit 0 is clean, 1 is a finding, and another code means that the scanner could not run. |
| `SERVR_SSH_COMMAND` | Replaces `ssh` for the remote store. It gets the same arguments: the options, `--`, the host, and the remote command line. |
