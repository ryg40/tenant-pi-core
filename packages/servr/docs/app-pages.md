# Turn on the app pages

servr can draw a section in two forms: a classic page from the server, and an app page that runs in the browser. Without a setting you get the classic pages.

You need Node 24 and `npm` only for the build. The installer of the kit builds the app when both are there.

## Turn on a section

Warning: before you turn on `artifactr`, stop each older server that uses the same store. An older version does not know the checks that keep a change of the app from meeting another change of the same page.

1. Run `servr build --if-needed`. It does nothing when the build fits.
2. Add the key `appPages` by hand to `~/.config/tenant-servr/config.json`, and keep the other keys. For example:

   ```json
   {"appPages": ["travelr", "artifactr", "configuratr"]}
   ```

3. Restart servr: run `servr off` and `servr start`. With the [user service](user-service.md), use `systemctl --user start tenant-servr` in place of `servr start`.
4. Run `servr status`. A line `classic page:` names each section that still has the classic form, with the reason.

| Name | Pages |
| --- | --- |
| `travelr` | `/travelr` and the pages below it: `/travelr/repos`, `/travelr/repos/<name>`, `/travelr/initiatives/<id>` |
| `artifactr` | `/artifactr` and `/artifactr/archive` |
| `configuratr` | `/configuratr` |
| `walkr` | The Compare page of the Walkr server. It needs a build of its own, `walkr build`, and the Walkr server reads the key at its start. See [the app page of Walkr](../../walkr/docs/server.md#turn-the-app-page-on-or-off). servr itself serves no page for this name. |

## Why a page is classic

| Reason in `servr status` | Cause | What to do |
| --- | --- | --- |
| `no_app_pages` | The key `appPages` is missing or does not name the section | Add the name, then restart servr |
| `app_pages_invalid` | The value of `appPages` does not fit | Correct it, then restart servr |
| `restart` | The server started before the key named the section | Restart servr |
| `no_build` | There is no build | Run `servr build` |
| `build_mismatch` | The build is from another version of the source | Run `servr build` |

`servr status` looks for the build in the data folder of your own shell. It can differ from the folder of the server when `XDG_DATA_HOME` differs.

## Build the app

`servr build` writes the build outside the kit, into `~/.local/share/tenant-servr/app/<source hash>/` (or below `$XDG_DATA_HOME/tenant-servr/app/`), and then switches the link `current` to it in one step. A running server takes the new build without a restart.

- `--if-needed` skips the build when `current` fits the source.
- `--no-install` uses the present `node_modules`. `--ci` always runs `npm ci --ignore-scripts` first. Without an option, that command runs when `node_modules` is missing or out of date.
- The command needs a Node from version 24 up to, but not including, 25. It looks in `SERVR_NODE`, on the `PATH`, and in the folders of nvm, Homebrew, fnm, volta, and asdf. To name one, write the variable in front: `SERVR_NODE=<path of node> servr build`.

## Go back to the classic page

1. Remove the name of the section from `appPages`, or remove the key.
2. Restart servr as in step 3 of [turn on a section](#turn-on-a-section).
