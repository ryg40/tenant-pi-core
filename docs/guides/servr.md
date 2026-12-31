# servr and artifactr

The `servr` module is two tools:

- **servr**: a small web server on `127.0.0.1` with a root page, the page `/artifactr` of the stored pages and the Walkr page `/walkr`.
- **artifactr**: the store. An agent stores an HTML or Markdown file with `artifactr upload <file>` and gives you the view link.

This page has the steps. [The servr reference](servr-reference.md) has each command, the pages and the files. `<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- Python 3 with `hashlib.scrypt`.
- [Betterleaks 1.9.0](../secret-handling.md#install-betterleaks) for `artifactr upload`, which scans each file for secrets.
- A password system for the login key, or the file store; see [start the server](#start-the-server).
- Node 24 and `npm` only for the optional app pages.

A computer with an install of an earlier kit version runs `servr migrate` one time after the update. Read [the servr rename](one-time-update-steps.md#2026-11-28-the-servr-rename) before that update, because its first step comes before the pull.

## Add servr

Do [add a module](modules.md#add-a-module) with `servr` in the `--with` list. The installer asks nothing, writes no configuration and starts no server:

1. It adds the package and links `~/.local/bin/servr` and `~/.local/bin/artifactr` as in [What the installation writes](optional-modules.md#what-the-installation-writes). Pi then loads the skills `servr` and `artifactr` and the prompt `/servr`.
2. When Node 24 and `npm` are available, it runs `servr build --if-needed` to build the optional app front end into `~/.local/share/tenant-servr/app/`. Without them, it prints one line and keeps the classic pages.

## Start the server

1. Before the first start, choose the store of the login key when the computer has no Keychain, Bitwarden or Vault that is open to you, or on a Mac over SSH: `servr setup --key-store file`. See [the login](servr-reference.md#the-login-of-servr).
2. Run `servr start`, or `/servr start` in an agent session. The last line of the output is the URL of the index page `/artifactr`.
3. Open that URL and log in as `admin` with the key. `servr login status` names the place of the key.

To stop the server, run `servr off`. It also stops the live Walkr server of this clone. `servr off --keep-walkr` leaves that one running, unless [the user service](../../packages/servr/docs/user-service.md#stop-and-restart-the-service) started it.

## Store and show a page

An upload needs no running server. The browser needs a servr admin session to show the page. Keep the view link private.

Warning: `artifactr delete` and `upload --replace` have no undo. With a saved remote store, `upload`, `thumb`, `list`, `archive`, `restore`, `delete` and `open` work on that computer, HOST, and an upload sends the file there. `artifactr doctor` then prints `remote: HOST`. To use the store of this computer, put `--here` first, for example `artifactr --here delete <slug>`.

1. Store the file with `artifactr upload <file>`. A finding of the secret scanner stops the upload; see [what to do then](../../packages/servr/docs/pages.md#when-the-secret-scan-stops-an-upload). To keep the link of an older page, add `--replace <slug>`: the new file takes its place, and the old file is gone.
2. Open the view link that the command prints, `/v/<slug>`. A bar shows the facts of the artifact and links to the index. A sandboxed frame below it shows the artifact.
3. When you no longer need the page, use `artifactr archive`, which keeps it, or `artifactr delete`.

## Open the pages from another computer

Use a port forward that you authorized, for example `ssh -L 6790:127.0.0.1:6790 <user>@<server-computer>`, then open `http://127.0.0.1:6790/artifactr`. The kit sets up no proxy and opens no port.

## Use a store on another computer

`artifactr setup --remote HOST` saves a remote store that `artifactr` reaches over SSH, for example on the computer where you view the pages. From a kit clone, an upload scans the file on this computer first, then stores it only on HOST, and the view link is valid there. The Compare sessions of Walkr go to HOST too. `artifactr setup --local` removes the setting. See [store pages on another computer over SSH](../../packages/servr/docs/remote-store.md).

## Remove servr

1. Delete the `packages/servr` entry from the `packages` list of `<profile>/settings.json`.
2. Only when no other profile uses servr: run `servr off`, which also stops the live Walkr server. Then delete the links `~/.local/bin/servr` and `~/.local/bin/artifactr`, each one when `readlink` shows a target in the clone.

The folders `tenant-servr` of the configuration and state homes and `tenant-artifactr` of the data home stay; they hold the stored pages and the settings.
