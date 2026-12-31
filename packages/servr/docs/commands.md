# The commands servr and artifactr

For steps, start with [the package page](../README.md). Both commands work without a configuration file. The option `--json` or `--here` stands before the command word, for example `servr --json status`.

## servr

| Command | What it does |
| --- | --- |
| `servr start` | Starts the server on `127.0.0.1:<port>`, by default port 6790. The first start also makes [the login key](login.md). |
| `servr start --foreground` | Does the same checks and then becomes the server process. The [user service](user-service.md) runs this form. It prints no address and does not wait for the server to answer. |
| `servr status` | Prints `running` or `stopped`, the addresses, and the facts of [the status](#the-status). |
| `servr off`, `servr stop` | Stops the server and the live Walkr server. `--keep-walkr` leaves Walkr running, unless [the user service](user-service.md#stop-and-restart-the-service) started it. |
| `servr setup --port N` | Sets the port. Run `servr off` first, because the command refuses while a server runs on the old port. |
| `servr setup --key-store STORE` | Sets [the store of the login key](login.md#choose-where-the-key-is-stored): `auto`, `keychain`, `bitwarden`, `vault`, or `file`. |
| `servr setup --public-origin ORIGIN`, `--no-public-origin` | Sets or removes the address of [a reverse proxy](proxy.md). |
| `servr login status`, `servr login rotate [--fresh]` | Shows where the key is, or [makes a new key](login.md#make-a-new-key). |
| `servr walkr-url [SESSION-ID]` | Prints [the private address of the Walkr page](walkr-page.md#get-the-address-in-a-shell). |
| `servr events [--count N] [--last-id ID]` | Prints the messages of [the event channel](events.md), one line each, as a test client. `--count` ends it after N messages. |
| `servr build [--if-needed] [--no-install \| --ci]` | Builds [the app pages](app-pages.md#build-the-app). |
| `servr migrate [--dry-run]` | Copies the files of [an earlier kit version](pages.md#take-over-the-pages-of-an-earlier-kit-version). |
| `servr travelr ...` | The jobs of [Travelr](travelr.md#the-commands). |

### What start prints

`start` prints the line `root:` with the address of the root page and, with Walkr installed, the line `walkr:`. Walkr counts as installed when the program `walkr-compare` is on the `PATH`. After a first start, the line `login:` names the store and the item of the new key. The last line is the address of `/artifactr`. A second `start` starts nothing and prints the same lines.

- When another program uses the port, `start` refuses and names `servr setup --port N`. A server of another user on this port also counts as another program: `status` then says `stopped`.
- A server of an older kit version (`node server.mjs`) used the same port, and `servr off` does not stop it. `start` and `artifactr doctor` name a program that looks like it and the command that finds its process: `ss -ltnp 'sport = :N'` on Linux or `lsof -nP -iTCP:N -sTCP:LISTEN` on macOS. When it is that old server, end it with `kill`.
- A server from before the login gives a line `note:` in `start` and `status`. Then restart servr.

`~/.local/state/tenant-servr/` holds the state file `server.json` and the log `server.log`.

### What off stops

`off` stops the server only when the process ID in the state file is the one that the server itself reports. It also stops the live Walkr server, but only with proof that this server belongs to this clone. Without proof, it sends no signal:

- For another Walkr server, it prints the process ID, the command line, and the `kill` command.
- For a process that is not proven to be Walkr, it prints the process ID and a `ps` command that shows it.

The saved Compare sessions stay, and the next `walkr-compare` command starts a new Walkr server. A `walkr-compare wait` that runs at that moment ends with an error. Run it again, or use `--keep-walkr`.

### The status

`servr --json status` prints one object, for example:

```json
{"state": "running", "url": "http://127.0.0.1:6790/artifactr", "schema": 2, "pid": 12345, "port": 6790,
 "host": "127.0.0.1", "modules": ["artifactr", "walkr", "memory", "travelr"],
 "pages": {"root": "http://127.0.0.1:6790/", "artifactr": "http://127.0.0.1:6790/artifactr", "walkr": "http://127.0.0.1:6790/walkr",
           "memory": "http://127.0.0.1:6790/memory/", "travelr": "http://127.0.0.1:6790/travelr"},
 "walkr": {"socket": "open"}, "memory": {"state": "running"},
 "events": {"url": "http://127.0.0.1:6790/events/v2", "version": 2, "token_file": "/home/me/.local/state/tenant-servr/events-token"},
 "store_host": "HOST"}
```

| Key | Meaning |
| --- | --- |
| `state` | `running` or `stopped`, and no other word. Always present. |
| `url` | The address of `/artifactr`. Always present. For a server from before `/artifactr`, it is the root address, as `pages.artifactr`. |
| `schema` | From the running server. A server from before `/artifactr` has none. |
| `pid` | Only when the server runs. |
| `modules`, `pages` | The sections that can work and their addresses, with the port of the configuration. |
| `walkr` | `open` or `closed`. Absent without Walkr, as `pages.walkr`. The text form shows it in the line `walkr:`. |
| `memory` | `running` or `stopped`, when the memory viewer can start. |
| `page_forms` | For each section with an app page: `form` is `app` or `classic`. A classic page has a `reason`: `no_app_pages`, `app_pages_invalid`, `restart`, `no_build`, or `build_mismatch`. See [why a page is classic](app-pages.md#why-a-page-is-classic). Absent when the running server does not tell its sections. |
| `events` | The address of the event channel and the file with its token, never the token. Only when the server runs and has the channel. |
| `store_host` | Only with a remote store. |

When the server is stopped, the command finds the modules by the rule of the server. The output holds no token and no port of the live Walkr server.

## artifactr

Warning: `delete` and `upload --replace` have no undo. With a remote store, they work on the other computer.

| Command | What it does |
| --- | --- |
| `artifactr upload FILE [--title TEXT] [--repo NAME] [--replace SLUG] [--thumb IMAGE]` | [Stores a page](pages.md#store-a-page) and prints `slug:`, `view:`, and `expires:`. |
| `artifactr upload - --name FILENAME` | Reads the file from standard input. Only the last part of the name counts. `--size` and `--sha256` refuse other bytes. |
| `artifactr thumb SLUG IMAGE` | [Gives a stored page a picture](pages.md#give-a-page-a-picture). |
| `artifactr list` | One line for each page, the newest first: slug, title, expiry, and `archived`. |
| `artifactr --json list` | The same pages as one JSON array. Each object has `slug`, `title`, `expires`, `repo` (or `null`), `created`, `fileName` (or `null`), and `archived`. |
| `artifactr open [SLUG]` | Prints the address of the list or of one page. See [Sheprd](#sheprd). |
| `artifactr archive SLUG [SLUG ...]`, `artifactr restore SLUG [SLUG ...]` | [Moves pages](pages.md#archive-and-restore-pages) to the archive or back. |
| `artifactr delete SLUG [SLUG ...]` | [Deletes pages](pages.md#delete-pages) for good. |
| `artifactr retitle [--apply]` | [Repairs titles](pages.md#repair-titles-that-are-file-names) that are file names, only in the store of this computer. |
| `artifactr retention [DAYS \| none]` | Prints or sets the age at which [the server deletes pages](pages.md#delete-old-pages-by-age) of the store of this computer. |
| `artifactr setup --remote HOST`, `--local` | Sets or removes [a remote store](remote-store.md). |
| `artifactr doctor` | Checks the store, the port, the server, the retention, and the browser for pictures. It names the scanner but does not run it. The last line is `doctor: PASS` or `doctor: FAIL`. The line for Walkr does not change this result. |

`artifactr --here COMMAND` uses the store of this computer for one call.

### Sheprd

The kit no longer tests Sheprd, but `artifactr open` still calls it. No setting turns this call on or off.

- When the store is on this computer, `HERDR_ENV=1` is set, and a Sheprd command exists, `open` also runs `sheprd browser open <url>`.
- It looks for `sheprd` on the `PATH`, then for `~/.local/bin/sheprd`, then for the old path `~/.local/state/herdr/gpui/bin/herdr-gpui`.
- In an old setup, `sheprd config set artifacts.url http://127.0.0.1:6790/` puts an Artifacts button in the activity bar of Sheprd. Give the port of your setup. Through a port forward, the local port can differ from 6790.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 2 | Refused input. For `walkr-url`, an unknown session or an invalid ID |
| 3 | The server did not start or answer, or the remote store did not answer. For `travelr run`, `retry`, and `issues`: another run holds the lock, or two model calls in a row failed |
| 4 | Walkr or Node is absent (`walkr-url`), or `travelr put` refused the content of a job |
| 5 | The secret scan stopped the upload. See [what to do](pages.md#when-the-secret-scan-stops-an-upload) |
| 6 | No password system can take the login key, or the store did not take it. See [the login](login.md#choose-where-the-key-is-stored) |
