# What servr and the other services read, send and keep

The parts on this page are optional, except the skills `loop-on-ci` and `fix-ci`, and Travelr, which every install starts when `servr` is on `PATH`. [The privacy guide](privacy.md) has the other components.

`<profile>` is the folder of your Pi profile.

## servr

servr is the local server that stores your pages.

- **Reads:** its settings, its store and the hash of its admin key. [Its page `/configuratr`](../../packages/servr/docs/configuratr.md) reads the settings of the Pi profile and the role table of the `herdr` skill, and runs `pi --list-models`.
  servr listens on `127.0.0.1` and answers only requests from this computer, also those of [a proxy that you set up](../../packages/servr/docs/proxy.md). The pages need a login with the admin key.
- **Sends:** nothing to another computer, unless you save [a remote store](#a-remote-store) or use [Travelr](#travelr). A program of [your password store](#the-admin-key) can also contact its server.
- **Keeps:**
  - `~/.local/share/tenant-artifactr/store/`: your pages, and beside each a private picture of it.
  - `~/.local/state/tenant-servr/`: the state, two local tokens, hashes of the login sessions, the list of pages that you opened, and Travelr.
  - `~/.config/tenant-servr/`: `config.json` and `admin-login.json` with the hash of the admin key.
  - `server.log` in that state folder (mode `0600`): the method, the path and the status of each request. The part after the `?` of the address, for example a search text, is not in it. Each start of the server empties it.
  - A change on the page `/configuratr` writes the settings file or the role table, and first a copy `<name>.bak-<time>` beside it, which stays. A snapshot of that page is a page in your store.
- **Switch off:** `servr off`. It does not stop [Travelr](#travelr). A page stays until you run `artifactr delete`. With a [retention](../../packages/servr/docs/pages.md#delete-old-pages-by-age), the server deletes the older pages.

Before an upload, the secret scanner reads a copy of the file in the temporary folder. Without a remote store, the commands talk only to the server on this computer, and `artifactr open` to Sheprd.

### The admin key

Only `servr start`, when no key exists, and `servr login rotate` use a password store. They write the new key there and read it back.

- **The macOS Keychain**, through `security`.
- **Bitwarden**, through `bw` with `BW_SESSION`. When that is empty, servr only reads the [session cache](../../packages/servr/docs/login-reference.md#bitwarden), while it is younger than 12 hours. `bw` can contact its server.
- **Vault**, through `vault` with `VAULT_ADDR` and its token. `vault` can contact that server.
- **A file, when you choose it:** `~/.config/tenant-servr/admin-key`, mode `0600`, in clear text.

These programs get the key only on standard input, and [only their own variables](../../packages/servr/docs/login-reference.md#the-environment-of-each-program).

### A remote store

After `artifactr setup --remote HOST`:

- An upload sends the file, its title and name, the name of the repository and your picture to HOST over SSH, only after the scan. This computer then keeps only the scan copy. [Each other command](../../packages/servr/docs/remote-store.md#what-goes-to-host) sends itself and the slugs, and `thumb` a picture.
- Travelr jobs, the sessions of Walkr and the snapshots of `/configuratr` go to HOST too.
- `ssh` uses your SSH configuration and keys. `artifactr setup --local` ends all of it.

### Pictures of the pages

servr makes the pictures with a Chromium of this computer, in a sandbox [without network and without your files](../../packages/servr/docs/pictures.md#what-a-page-can-reach). `"artifactrBrowser": false` in `config.json` turns Chromium off.

## Travelr

Travelr shows the progress of your work. When `servr` is on `PATH`, the start of each agent session runs `servr travelr job` in the background.

- **Reads:** each session of the last 3 days with at least two messages of yours and one reply, also when it started no other agent. It leaves out only the sessions that it recognizes as started by the kit for a task, and those that changed in the last 5 minutes. The same agent program must have started the session in this Git repository: its main checkout, a worktree or a folder inside one, but not another repository inside it. Without Git, only the start folder counts.
- **Sends:**
  - A job for each such session: up to 300 characters of each of your messages, the reports, the commands of failed checks and the Git events, after a scan for secrets, with the names of the repository and of this computer. It goes to the model provider of the key `travelr.model`, by default `openai-codex`, with the Pi login.
  - With each job, also without a tracker, a list of your other work: title, purpose, stage and initiative of all known work of this repository, and of work in other repositories from the last 14 days, sometimes older. It also names all initiatives. The limit to one repository holds only for the sessions.
  - With a remote store, the job goes to HOST over SSH, and HOST calls the model, with its own list of work.
  - Only when you name trackers under `travelr` and store a token file: GET requests with that token to these trackers. Titles and the start of the text of issues then go to the same model, with notes on their work.
- **Keeps:** jobs, records and issues in `~/.local/state/tenant-servr/travelr/` (mode `0600`).
- **Switch off:** run `export SERVR_TRAVELR_NO_JOB=1` in the shell in which you then start the agent, or put the line into the startup file of your shell. A job that waits stays, and goes to the model with the next run.

## walkr

- **Reads:** what an agent puts into a comparison or a feedback request.
- **Sends:** your picks and comments to your agent. With [a remote store](#a-remote-store), the sessions go to HOST over SSH.
- **Keeps:** the sessions with your picks and comments in `~/.local/.walkr/`.
- **Limits:** the server listens on `127.0.0.1`. Its secret link opens all sessions without a login of servr. Read [the warnings](walkr.md) before you change `HUMAN_REVIEW_BIND` or give the link to a person.

## heliumpublic

- **Reads:** `~/.config/heliumpublic/config.json`, or the variables `HELIUMPUBLIC_*`, which win.
- **Sends:** commands over SSH to the seat, the remote computer with a browser that you set up. It uses only a key, and [checks the host key](../../packages/heliumpublic/README.md) against your own file. There it runs `agent-browser`, or for `screen-task` your Pi launcher. That Pi sends the prompt, and what it reads there, to its own model provider, with its own login. The text of the browser, screenshots and replies come into the conversation here, and so go to yours.
- **Keeps:** here, a copied screenshot, at the path that the caller names or in the current folder (mode `0600`). On the seat, the session of that Pi, unless your launcher changes that. The command removes its temporary screenshot there.

Warning: a screenshot replaces an existing file at the output path.

## agent-mail

- **Reads:** `GITEA_TOKEN`, the tracker address from `TRACKER_API` or `git config tracker.api` of the working folder, `AGENT_MAIL_TRUSTED_HOSTS`, and the role from `AGENT_MAIL_ROLE`, `HERDR_ROLE` or the Herdr record of the pane.
- **Sends:**
  - Before each run of the agent in Pi, a hook checks for mail: GET requests with `GITEA_TOKEN` to the tracker, at most once in 5 minutes.
  - An address from `git config` gets no request and no token, unless its host is in `AGENT_MAIL_TRUSTED_HOSTS`. Each port of a listed host counts.
  - `send --post`, `claim`, `reply --post`, `close` and `init` write issues, comments and labels on the tracker. The skill runs them only after your word.
- **Keeps:** `check-<key>.json` and `hook-failed-<key>` in `AGENT_MAIL_CACHE_DIR`, else in `agent-mail` below `XDG_CACHE_HOME` or `~/.cache`.
- **Switch off:** [remove the module](agent-mail.md#remove-agent-mail), or start the agent without `GITEA_TOKEN`.
- **Limits:** it refuses plain HTTP to another computer, a public mirror and a redirect.

## loop-on-ci and fix-ci

- **Reads:** `ci.py` reads the checks and job logs of one commit: from GitHub with the login of `gh`, or from Forgejo with `GITEA_TOKEN`. The agent reads the logs, so they go to its model provider.
- **Sends:** the token only to the server of `TRACKER_API` or `tracker.api`. Without such a setting, it sends none. It stops when that address names another server than the remote.
- **Keeps:** `logs` writes the job logs in clear text into a new temporary folder that only you can read. Nothing removes it.
- **Limits:** the script changes nothing on the server. When you ask for a repair, the agent may commit and push to the branch that you named.

## Computer use

Warning: these modules can send screenshots, the text of windows, what is typed and browser results to your model provider, without a question for each action.

- **[`computer-use`](computer-use.md#limits-of-the-tools), for Linux:** reads windows, takes screenshots, and sends clicks, keys and text. It [gets its program from GitHub](privacy-installer.md#requests-during-the-install).
- **[`computer-use-macos`](computer-use-macos.md#helper-and-grants):** installs a helper app outside the profile, which all profiles share. In the terminal interface and in RPC mode, Pi can ask for Accessibility and Screen Recording when it starts. The browser tools use local HTTP and WebSockets and can open remote pages. They can run JavaScript in the managed browser, also with `browser_use: false`. The source has no sender of usage data. Not verified on a Mac: the network traffic, the grants, input or screenshots.

Warning: the setup on a Mac can replace the whole `pi-computer-use.app` at the selected path.

## mcp-codemode

[This module](mcp-codemode.md) turns on the MCP client of Pi. At the start of a session, Pi connects to each server that is on in `<profile>/mcp.json`, and scripts of the model can call its tools. What a server reads and sends depends on that server. Pi keeps MCP logins in `<profile>/mcp-auth.json`.

## AWS rows

- **`aws-core`** adds the server `aws-mcp`, which runs only in a session. It downloads its proxy with `uvx` and sends tool calls to the MCP endpoint of AWS, without an AWS login, unless `AWS_MCP_PROXY_PROFILES` names a profile. [Your own server](aws-agent-toolkit.md#use-the-server-aws-mcp-in-pi) can sign without it. See [signing](aws-agent-toolkit.md#signing).
- **The other rows** add only skills. [The installer](privacy-installer.md#requests-during-the-install) gets all rows from GitHub.
