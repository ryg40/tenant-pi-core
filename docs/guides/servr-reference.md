# servr reference

This page has the commands, the login, the pages and the files of the `servr` module. For the steps, read [servr and artifactr](servr.md). [The package page](../../packages/servr/README.md) links the pages with the store, the routes and the exit codes.

## The commands of servr

servr listens on `127.0.0.1:6790` and accepts only loopback requests.

| In a shell | In an agent session | What it does |
| --- | --- | --- |
| `servr start` | `/servr start` | Starts the server. See [the login](#the-login-of-servr) for the first start. |
| `servr status` | `/servr status` | Prints `running` or `stopped` and the URLs of the pages. `servr --json status` prints the same facts as one JSON object (see [the status](../../packages/servr/docs/commands.md#the-status)). |
| `servr off` or `servr stop` | `/servr off` | Stops this server and also the live Walkr server of this clone, on Linux and on macOS. Without proof it sends no signal and prints the next command. The saved Compare sessions stay. |
| `servr off --keep-walkr` | None | Stops this server and leaves the live Walkr server running, unless [the user service](../../packages/servr/docs/user-service.md#stop-and-restart-the-service) started it. |
| `servr setup --port N` | None | Sets another port. |
| `servr walkr-url [SESSION-ID]` | `/servr walkr` | Prints the private address of [the Walkr page](#the-walkr-page-on-servr). |
| `servr events` | None | Prints the messages of [the live channel](#files-and-channels-of-servr). |

The output of `start` has these lines:

- `root:` with the URL of the root page `/`, which links to `/artifactr`, `/walkr`, `/memory/`, `/travelr` and `/configuratr`.
- `memory:`, with the `memory` module: the section [Memory](memory-viewer.md).
- `walkr:`, when Walkr is installed: the Walkr page `/walkr`.
- The last line: the URL of the index page `/artifactr`.

## The commands of artifactr

Warning: `artifactr delete` and `upload --replace` have no undo, and `artifactr retention <days>` makes the server delete old pages, also archived ones. With a saved remote store, the commands `upload`, `thumb`, `list`, `archive`, `restore`, `delete` and `open` work on that computer, not on this one. Put `--here` first to use the store of this computer.

| Command | What it does |
| --- | --- |
| `artifactr upload <file>` | Runs the secret scanner of the kit (`scripts/scan.sh --level warn tree`) on the file first. A finding stops the upload. Then it writes the file into the store `~/.local/share/tenant-artifactr/store/`. |
| `artifactr upload <file> --replace <slug>` | Replaces the stored file under the same slug, so the link stays. The old file is gone. |
| `artifactr delete <slug> [<slug> ...]` | Deletes the named artifacts for good. `artifactr archive` keeps them. |
| `artifactr open [slug]` | Prints the URL of the index page `/artifactr` or of the viewer page of one artifact. For a store on this computer, in a Herdr pane (`HERDR_ENV=1`) with the Sheprd command, it also runs `sheprd browser open <url>`. No setting turns this call on or off. The kit no longer tests Sheprd. `artifactr open` starts no other browser. |
| `artifactr retention <days>` | On this computer only: makes the server delete each artifact, also an archived one, whose last upload or replace is older than that number of days. A running server starts within one hour. `artifactr retention none` keeps all. With no setting, the server deletes nothing. |

## The login of servr

The pages need a login: the user `admin` and a key. The first `servr start` makes the key and writes it into the password system of the computer: the Keychain on macOS, else Bitwarden with an unlocked session, else Vault with `VAULT_ADDR` and a working token. With no usable store, `start` exits with code 6, names the fix and starts no server.

- **Choose the store** before the first start: `servr setup --key-store keychain|bitwarden|vault|file`. `file` is a file of mode 0600 for a computer with no password system.
- **Find the key**: `servr login status` names the store and the item, never the key.
- **Make a new key**, which ends each browser session: `servr login rotate`, or `/servr rotate` in an agent session.

A session lasts 7 days after its last request; the cookie name holds the port. For the files of the login and the routes outside it, see [the login](../../packages/servr/docs/login-reference.md).

## The pages of servr

- **The band.** Each page shows the same band with the links of the sections in two groups (Live with Artifactr and Walkr, then Preview with Configuratr, Travelr and Memory) and the theme choice.
- **The index `/artifactr`** is a table of pages outside the archive with the type, the repo, and the date and time of the upload. Search and sorting cover the whole list. The index and the viewer show a new or changed artifact without a reload.
- **App pages.** Without the key `appPages` in its configuration file, servr shows the classic pages. `servr status` names them and the reason. See [turn on the app pages](../../packages/servr/docs/app-pages.md).
- **Pictures.** With Bubblewrap and system PyQt6 on Fedora, the index shows a picture of each version, else the file type; see [pictures of the pages](../../packages/servr/docs/pictures.md).
- **Themes.** The pages have the eleven themes of Walkr, with Torch Light by default. One choice holds for each section, also for Walkr. A stored HTML artifact keeps its own colors. See [themes](../../packages/servr/docs/web-app.md#themes).
- **Configuratr** reads the kit of this server and the profile that `~/.local/bin/pi` starts, which is the last profile that `install.sh` set up. Without that launcher, it reads the profile of `PI_CODING_AGENT_DIR` of the server, else `~/.pi/profiles/tenant-pi`. The key `configuratr.profile` of the servr config `~/.config/tenant-servr/config.json` sets another profile: `{"configuratr": {"profile": "<absolute path>"}}`.

The operations footer of Pi shows the state of the server in one row below the OpenKnowledge row. See [servr row](../../packages/tenantext/docs/ops-footer.md#servr-row).

## The Walkr page on servr

With Walkr installed, the server also passes the Walkr Compare page to the live Walkr server, so the page works on port 6790 and through a port forward.

- **In the browser**, use the link `Walkr` of the root page: `/walkr` redirects to the page and starts the live Walkr server first when none runs.
- **In a shell**, `servr walkr-url [SESSION-ID]` prints the private address of the page on the port of servr (6790 by default). The command starts the live Walkr server when none runs; it does not start servr.

The address is valid for one run of the live Walkr server, which ends after 45 minutes with no use. Then open `/walkr` again, or run `servr walkr-url`.

`/walkr` refuses a request that it cannot tie to you and to your Walkr server. See [the checks of /walkr](../../packages/servr/docs/walkr-page.md#the-checks-of-walkr) for each check, and [the Walkr page in servr](../../packages/servr/docs/walkr-page.md) for the routes and for the exit codes of `walkr-url`.

## Files and channels of servr

- The server answers `GET` and `HEAD`, archive and restore writes, which change the archive status in the store, and the requests it passes to Walkr and Memory. `/d/<slug>` downloads the stored file of an artifact.
- It writes its state file `server.json` and its log `server.log` in `~/.local/state/tenant-servr`.
- **The live channel** is for a desktop app such as the Herdr app: `GET /events/v2`, an event stream with a token of the file `~/.local/state/tenant-servr/events-token` (mode 0600). No page in a browser can open it. For its messages, see [the contract](../../packages/servr/docs/events.md).

## What is not verified

- Not verified: `/servr` in a live agent session, and the present pages in the web view of Sheprd. The kit no longer tests Sheprd; a Chromium browser showed the present pages.
- On macOS, a [local trial](macos-maintenance.md#trial-with-a-temporary-home-directory) checked uploads, viewing, archive and restore, with a file for the login key and no browser.
- The manifest status of the module is `unverified`; the manifest gaps name the open facts.
