# The Walkr server

Compare and Feedback use one background server. This page is for the person who runs it.

## Start and stop

A `walkr-compare` or `walkr-feedback` command starts the server when none runs. The server listens on `127.0.0.1` and takes a free port.

It stops by itself after 45 minutes without use, or when its state folder or its file `server-entry.js` is deleted. An open page counts as use, because it reads every 2 seconds. A `/health` check does not.

The server reads its settings at its start. To change one, or to load an update, stop it and start it again:

1. Finish the open reviews and close the Walkr pages. A `wait` that runs can end with an error. The sessions and answers stay on disk, and you can run the `wait` again.
2. Stop the server:
   - With servr, run `servr off`. It also stops servr.
   - Without servr, or when `servr off` says that it did not stop Walkr, read `pid` and `port` in `~/.human-review/server.json` of the user who runs the server. Only without servr, it can be in the folder of `HUMAN_REVIEW_STATE_DIR` instead. Keep the token in this file private. When no process has this pid, the server has stopped already. Otherwise, check that `ps -ww -p <pid> -o command=` shows Walkr's `server-entry.js`, and that `http://127.0.0.1:<port>/health` returns the same `pid`. Only then run `kill -TERM <pid>`, and wait until the process has ended.
3. Change the setting, if you have not done so. Export a variable in the shell of the next step.
4. Run `walkr-compare --here open`. It starts the server and prints the new page address. The old one no longer works.
5. With servr, start servr again with `servr start`, or with `systemctl --user start tenant-servr` for the user service.

**After an update.** `walkr-compare` replaces a running server of an older protocol version, but only when the `/health` answer has the pid of `server.json`. When it cannot stop that server, it says so: stop the server by hand, then run the command again. It never stops a server of a newer version. It fails, and you use that newer version or a [separate server](#settings). An update can also need a restart within one protocol version. The [changelog](../CHANGELOG.md) then says so.

## Settings

Any Walkr command can start the server. So `export` a variable with the same value in each shell that runs one. In [remote mode](remote.md#remote-mode), your shell does not set it for HOST.

**The folders.** The server reads all three variables, a command only the state folder and its mode's root. Do not use them with servr: it always uses the default folders. With different values, a command stops with an error or starts a second server.

| Variable | Effect |
| --- | --- |
| `HUMAN_REVIEW_COMPARE_ROOT` | The root of the Compare sessions. The default is `~/.local/.walkr/compare`. |
| `HUMAN_REVIEW_FEEDBACK_ROOT` | The root of the Feedback sessions. The default is `~/.local/.walkr/feedback`. |
| `HUMAN_REVIEW_STATE_DIR` | The state folder. The default is `~/.human-review`. It holds the server record `server.json` and the private error log `errors.log`. |

One server process owns a root. Do not run two servers on the same root: the record check refuses outside changes, but it is not a lock. A separate server needs its own value for all three variables.

**The other settings.** The server reads them at its start. servr passes none of them on. With servr, run `walkr-compare --here open` in your shell before anyone opens `/walkr`, and again after each stop, also the idle one.

| Variable | Effect |
| --- | --- |
| `HUMAN_REVIEW_PORT` | A fixed port. The default is a free port. |
| `HUMAN_REVIEW_BIND` | The address that the server listens on. The default is `127.0.0.1`. `0.0.0.0` listens on every interface: read the warning in [Open the page from your network](remote.md#open-the-page-from-your-network) first. |
| `HUMAN_REVIEW_ALLOWED_HOSTS` | Extra `Host` values that the server accepts: exact `name:port` values with commas between them. The default is none. The commands use it for the address that they print. |
| `HUMAN_REVIEW_IDLE_MS` | The idle time before the server stops. The default is 45 minutes. |
| `HUMAN_REVIEW_SWEEP_MS` | How often the server checks the idle time and its files. The default is 60 seconds. Tests use a short value. |
| `HUMAN_REVIEW_APP` | `1` turns the [app page](#turn-the-app-page-on-or-off) on, `0` turns it off. Without it, the key `appPages` decides. |

The page reads the rows of all sessions at each check, so the answer grows with the list. Archived sessions are not in it.

## Turn the app page on or off

The app page is a build of the SvelteKit app in `app/` of this package. It is off by default.

1. Build it with Node.js 24. The installer has done this step already when it found Node.js 24 and npm.

   ```sh
   walkr build
   ```

2. Turn it on:
   - With servr, add `walkr` to the key `appPages` of the servr config file, for example `"appPages": ["walkr"]`. Keep the names that are in the list already.
   - On a computer without servr, run `export HUMAN_REVIEW_APP=1` in each shell that runs a Walkr command. The variable overrides the key.
3. [Restart the server](#start-and-stop). With the variable, use the same shell.

To go back to the classic page, remove `walkr` from `appPages`, or set the variable to `0`. Then restart the server.

The server also sends the classic page when there is no build, when it cannot read the build, or when the build does not match the source. It checks the source at most each 2 seconds. So after a `git pull` that changes the source, the classic page comes back until you run `walkr build` again. The `install.sh` of the kit and of this package run `walkr build --if-needed`.

| Command | Effect |
| --- | --- |
| `walkr build` | Builds. It runs `npm ci --ignore-scripts --include=dev` in `app/` only when `app/node_modules` does not match `app/package-lock.json`. |
| `walkr build --if-needed` | Does nothing when the current build matches the source |
| `walkr build --no-install` | Never runs npm |

Exit codes: 0 done, 2 a wrong argument, 3 a failed build (the current build stays), 4 no Node.js 24 or no npm.

The build needs Node.js 24. The server runs on Node.js 20.19.0 or newer. `walkr build` takes the first Node.js 24 of this list: the executable that `WALKR_NODE` names, the Node.js that runs the command, `node` on `PATH`, the folders of nvm, fnm, Volta and asdf, and `node@24` of Homebrew.
Only one build runs at a time. A second `walkr build` stops at once and changes nothing. [Development](development.md#the-build-of-the-app-page) describes the build folder and the load order.

## When the server refuses a request

| You see | Cause | What to do |
| --- | --- | --- |
| "This private Compare URL is unavailable" | The address is from an earlier run of the server. | Run `walkr-compare open`, or open `/walkr` through servr or the public origin. |
| `Forbidden` as the whole page | The server does not accept the name or the port in the address. | Use the address that `walkr-compare open` prints. For another computer, see [Open Walkr from another computer](remote.md). |
| "This request comes from a page of another origin" or "A page write of the public origin needs its Origin header" | A page of another address sent the request, or a proxy changed the headers `Host` or `Origin`. | Open the page at its own address. Check the proxy against [the Host and Origin rules](remote.md#host-and-origin-rules). |
| `ACTION_CONFLICT` | The `actionId` belongs to another request. | Repeat the first request unchanged, or use a new `actionId` for a new request. |
| `INVALID_REQUEST`, `INVALID_ID` | A field is missing, unknown or outside its limit. Nothing was saved. | Correct what the message names. The limits are in the formats of [Compare](compare-reference.md#create-request) and [Feedback](feedback-reference.md#create-request). |
| `INVALID_TRANSITION` | The session or item is not in a state for this step, for example it has an answer already. | Read it with `view`. |
| `STALE_ROUND` | The agent added a new round while you answered. Nothing was saved. | The page loads the new round. Answer again. |
| `COMMIT_UNCERTAIN`, or a lost connection | The save is not confirmed. | Use the retry on the page, or repeat the command with the same file and `actionId`. |
| `HOSTED_UNSUPPORTED` | The variable `HUMAN_REVIEW_HOSTED=1` is set. Hosted mode is retired: the Compare and Feedback routes answer 403, and the commands that work with sessions refuse. | Remove the variable from your shells and restart the server. |
| `Request failed. Reference: WR-<code>` | An error of the server | Find the code in `errors.log` in the state folder. |

## Sheprd link (optional)

The kit no longer tests Sheprd. The code can still ask Sheprd to show the page. The link is off by default: leave `WALKR_SHEPRD_CONNECT` unset and open the address in a browser. No `sheprd` process then starts.

For an old setup, put `export WALKR_SHEPRD_CONNECT=1` in the shell or the profile that starts the agent. The link works only when all three conditions hold:

1. `WALKR_SHEPRD_CONNECT` is exactly `1`.
2. The agent runs in a Herdr pane, so `HERDR_ENV` is exactly `1`.
3. A `sheprd` file is on the `PATH`. Walkr skips a relative or empty `PATH` entry, because it depends on the current folder, which can be a checkout under review.

- `create` and `open` then run `sheprd walkr connect - --show`. The address goes to `sheprd` on standard input, never as an argument, because it holds the page secret.
- `create` adds `"sheprd": "connected"` when that command exits with code 0, else `"sheprd": "failed"`. `open` prints only the address. Walkr does not check what Sheprd does with the page.
- A `sheprd` that fails or does not end within 5 seconds never fails the Walkr command.
- `walkr-compare close` runs `sheprd walkr disconnect` and nothing else. It starts no server. It prints `sheprd` as `"disconnected"`, `"failed"`, or `null` when the link is off.
- A page that Sheprd still shows keeps the Walkr server alive past the idle time.

Not verified:

- Sheprd shows the page in its Walkr section beside the pane of the agent, and must run on the same computer.
- Its SSH shim answers `walkr connect` with exit 8.
- It accepts only loopback addresses and refuses those of `HUMAN_REVIEW_ALLOWED_HOSTS`.
- It keeps the page open after a disconnect, and closes it when the owner selects Close or after 2 hours idle.
