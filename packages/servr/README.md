# servr

servr is a small web server on your own computer that shows HTML and Markdown pages behind a login. An agent or you store a page with the command `artifactr`, which prints a link to it. The command `servr` starts and stops the server. Both come with the optional module `servr` of the tenant-pi kit.

The server also shows the other local pages of the kit at the same address: comparisons (Walkr), memories, the progress of your work (Travelr), and the kit itself (Configuratr).

## What you need

- Python 3. The server uses only its standard library and no database.
- The module `servr` in your kit. [Add servr](../../docs/guides/servr.md#add-servr) has the steps. It links the commands `servr` and `artifactr` into `~/.local/bin`.
- The program Betterleaks for the secret scan of each upload. See [install Betterleaks](../../docs/secret-handling.md#install-betterleaks).
- Node 24 only for the optional [app pages](docs/app-pages.md) and the memory viewer.

## Start servr and store the first page

1. Choose where servr keeps the login key. With the macOS Keychain, or with a Bitwarden or Vault that is open in this shell, do nothing. For a locked Bitwarden, first [unlock it](docs/login.md#choose-where-the-key-is-stored). With none of them, or on a Mac over SSH, keep the key in a plain text file: run `servr setup --key-store file`.
2. Run `servr start`. The last line of the output is the address of your pages, for example `http://127.0.0.1:6790/artifactr`.
3. Open that address and log in as `admin` with the key. `servr login status` says where the key is.
4. Store a page with `artifactr upload FILE`, where FILE is an HTML or Markdown file. The command first scans the file for secrets. Exit code 5 means that [the scan stopped it](docs/pages.md#when-the-secret-scan-stops-an-upload).
5. Open the link after `view:` in the output.

The link works only on this computer and only after the login. To give one page to another person, send that person the file.

servr has only one login, the admin login. With the key and [a way to this server](#open-the-pages-from-another-computer), a person can read and delete all pages, and on the local address change settings of your agent programs. Give them only to a person whom you trust with this whole computer.

A stored page stays until you delete it. servr deletes old pages only after you [set an age](docs/pages.md#delete-old-pages-by-age).

## Stop servr

Run `servr off`. It also stops the live Walkr server, and a `walkr-compare wait` that runs then ends with an error. `servr off --keep-walkr` leaves Walkr running, unless [the user service](docs/user-service.md#stop-and-restart-the-service) started it. Your pages stay in the store. `servr status` says whether the server runs.

In an agent session, `/servr start`, `/servr off`, and `/servr status` do the same.

## Open the pages from another computer

servr answers only on `127.0.0.1` of its own computer. These are the ways to reach it from another one:

- **A port forward, for yourself.** It needs an SSH login as the user that runs servr, and that login can run every command of this user. Run `ssh -L 6790:127.0.0.1:6790 <user>@<server-computer>` on the other computer. Then open `http://127.0.0.1:6790/artifactr` there. When servr has another port, change the second `6790`.
- **[A remote store](docs/remote-store.md).** The agents run on one computer, and each page goes to the computer where you read it. The link then works on that computer.
- **[A reverse proxy](docs/proxy.md).** All of servr has one `https` address on your private network.

## Run as a user service

On Linux, a systemd user service starts servr when you log in, or at each boot after one more step, and again after a crash. See [run servr as a user service](docs/user-service.md).

## A public origin for the server

A proxy on your private network can show all of servr at one address. See [show servr through a reverse proxy](docs/proxy.md) for the rules that keep it safe.

Warning: a proxy that filters cookies by the old name blocks each login over HTTPS after the first `servr login rotate`. See [change the cookie name after a new key](docs/proxy.md#change-the-cookie-name-after-a-new-key).

## A remote store over SSH

`artifactr setup --remote HOST` sends each page to the computer HOST. See [store pages on another computer](docs/remote-store.md).

## Skills that stay off after an install

On the Configuratr page, you can turn a skill off for one agent program, and an install keeps that choice. See [turn a skill off or on](docs/configuratr.md#turn-a-skill-off-or-on).

## All pages

| To do | Page |
| --- | --- |
| <a id="retention"></a><a id="the-migration"></a><a id="the-secret-scan"></a>Store, replace, archive, restore, and delete pages | [Store and manage pages](docs/pages.md) |
| Choose the store of the login key, or make a new key | [Log in and change the login key](docs/login.md) |
| Start servr at each boot | [Run servr as a user service](docs/user-service.md) |
| Keep the pages on another computer | [Store pages on another computer over SSH](docs/remote-store.md) |
| Give servr one address on your private network | [Show servr through a reverse proxy](docs/proxy.md) |
| <a id="the-app-front-end"></a>Switch a section to its app form | [Turn on the app pages](docs/app-pages.md) |
| Link the kits of two computers | [Show the kit of another computer](docs/configuratr-snapshot.md) |

| To look up | Page |
| --- | --- |
| <a id="the-server"></a><a id="exit-codes"></a><a id="sheprd"></a>A command, its output, or an exit code | [The commands](docs/commands.md) |
| <a id="configuration"></a>A key of the configuration file | [The settings](docs/settings.md) |
| <a id="the-sections-of-the-web-app"></a><a id="the-memory-section"></a><a id="the-look"></a>The band, the badges, the themes, the page list, and the Memory section | [The sections of the web app](docs/web-app.md) |
| <a id="the-walkr-pass"></a><a id="the-page-walkr"></a>The Walkr page in servr, and why it refuses you | [The Walkr page](docs/walkr-page.md) |
| <a id="the-travelr-page"></a>The progress page | [Travelr](docs/travelr.md) and [its records](docs/travelr-records.md) |
| <a id="the-configuratr-page"></a>The page of the kit | [Configuratr](docs/configuratr.md) |
| <a id="the-store"></a>The files of the store and the title rule | [The store](docs/store.md) |
| Where the pictures come from | [Pictures of the pages](docs/pictures.md) |
| <a id="the-login"></a>The password systems, the session, and what needs a login | [The login reference](docs/login-reference.md) |
| The routes, the write rules, and the caching | [The routes](docs/routes.md) |
| The routes and checks of the public origin | [The public origin reference](docs/proxy-reference.md) |
| <a id="the-event-channel"></a>The messages for a desktop app | [The event channel](docs/events.md) |
| The files, the reload rules, and the tests, for a developer | [Maintain servr](docs/development.md) and [performance](docs/performance.md) |
| What servr reads, sends, and writes | [The privacy guide](../../docs/guides/privacy-services.md#servr) |
