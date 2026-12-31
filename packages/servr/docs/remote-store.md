# Store pages on another computer over SSH

Use a remote store when the agents run on one computer and you read the pages on another, for example your desktop computer. `artifactr` then sends each page over SSH and stores it only there.

HOST is the computer that keeps the pages. It is an SSH destination: a host alias of your SSH configuration, a host name, or `user@host`. It has only letters, digits, `.`, `_`, and `-`.

## Set it up

This setup also moves the Compare sessions of Walkr to HOST. See [the remote mode of Walkr](../../walkr/docs/remote.md#remote-mode).

1. On HOST, install the kit module `servr` and [what it needs](../README.md#what-you-need). The commands `artifactr` and `servr` must be on the `PATH` of HOST or in `~/.local/bin` there. Then [start servr there and log in once](../README.md#start-servr-and-store-the-first-page).
2. This step lets the agents run commands on HOST as your user there. On the computer of the agents, set up an SSH key login to HOST that asks for nothing. `artifactr` calls `ssh` with `BatchMode=yes`, so a password question fails.
3. On the computer of the agents, run `artifactr setup --remote HOST`.
4. Run `artifactr doctor`. It prints `remote: HOST`, and the line `remote store:` must say `answers (server running, ...)`. With `server stopped`, run `servr start` on HOST, or the link of the next step does not open. The output also names the browser of HOST that makes the pictures.
5. Upload a page. The output has the line `on: HOST`. Open the `view:` link on HOST, not on this computer.

`artifactr setup --remote` and `--local` print one more line when Travelr jobs wait for another or an unknown computer. See [jobs for another computer](travelr-records.md#jobs-for-another-computer).

To use the store of this computer again, run `artifactr setup --local`. For one call only, put `--here` first, for example `artifactr --here list`.

## What works on HOST

- `upload`, `thumb`, `list`, `archive`, `restore`, `delete`, and `open` work on HOST. Each one makes one `ssh` call and gives the output and the exit code of HOST.
- The other commands work on this computer. `retention` therefore sets the store of this computer. `retitle` refuses, because it has no remote form.
- `open` starts no browser for a remote store. Its address is valid on HOST.

## What goes to HOST

- An upload scans the file on this computer first. Then the file, its name, the title, and the repository name go to HOST. A picture of `--thumb` goes with them. HOST scans the file again and stores it. This computer stores nothing. On each side, a CLI outside a kit tree prints a warning and goes on [without a scan](pages.md#when-the-secret-scan-stops-an-upload).
- `thumb` sends the slug and the picture. HOST makes the stored picture.
- `list`, `archive`, `restore`, `delete`, and `open` send only the command and the slugs.

HOST checks the size and the SHA-256 of what it receives. A connection that ends in the middle of the file stores nothing.

## When HOST does not answer

The command exits with code 3 in these cases:

- `ssh` gets or keeps no connection (its exit code is 255).
- HOST has no command `artifactr`.
- HOST does not answer in time.
- `artifactr --json list` gets no JSON array, for example from an older CLI on HOST. It then prints nothing on standard output.

The message names HOST, says that the file is not stored, and names `artifactr setup --local` and `artifactr --here`.

One case stays open: the connection ended after HOST finished the command. The message says so. Run `artifactr list` to see whether the page is stored, before you upload it again.
