# Run servr as a user service

On Linux with systemd, a user service starts servr when you log in and again after a crash. With `loginctl enable-linger`, it starts at boot before you log in. On macOS, the kit has no service: run `servr start` by hand after you log in.

## Install the service

1. Run `servr start` once by hand. The first start makes the login key in a password system, and a service cannot unlock one. After that, the server needs only the hash of the key, so each store works with the service. When the start fails, see [the login](login.md#choose-where-the-key-is-stored).
2. Stop that server: `servr off --keep-walkr`. The option leaves a live Walkr server running.
3. Go to the folder of the kit clone, because the first command below reads a file of it.
4. Install and start the unit. The first command replaces an earlier unit file and your own lines in it:

   ```sh
   install -D -m 644 packages/servr/systemd/tenant-servr.service ~/.config/systemd/user/tenant-servr.service
   systemctl --user daemon-reload
   systemctl --user enable --now tenant-servr
   ```

5. For a start at boot before you log in, run `loginctl enable-linger $USER`.
6. Run `servr status`. It prints `running` and the addresses of the pages.

The unit runs `~/.local/bin/servr start --foreground`.

## Stop and restart the service

Each stop or restart also ends a live Walkr server that the service itself started, because systemd ends each process of the service.

| Goal | Command |
| --- | --- |
| Stop servr, and also the live Walkr server | `servr off` |
| Stop servr, and Walkr only when the service started it | `servr off --keep-walkr`, or `systemctl --user stop tenant-servr` |
| Start it again | `systemctl --user start tenant-servr` |

After a stop, the service stays off until you start it or until its next start at login or boot. After a crash or another exit code, systemd starts servr again after 5 seconds.

When another page tells you to run `servr off` and `servr start`, use `systemctl --user start tenant-servr` in place of `servr start`. A plain `servr start` runs a server outside the service, and the service then starts no second one.

## Give the service variables and programs

Warning: when you install the unit again, the first command of the install replaces the file and your lines in it. Keep a copy of them.

The service does not read your shell, so an `export` in a shell or in a shell startup file does not reach it.

- **Programs.** The unit sets `PATH` to `~/.local/bin`, `/usr/local/bin`, `/usr/bin`, and `/bin`. A program in another folder, for example a Node of nvm, is not found: add the full path of its folder to the line `Environment=PATH=` of the unit. systemd does not expand `~` there.
- **Variables.** Write another variable, for example `XDG_STATE_HOME`, as a line `Environment=NAME=value` in the section `[Service]` of `~/.config/systemd/user/tenant-servr.service`. Export the same `XDG_` variables in your shells, because the commands `servr` and `artifactr` use them to find the folders.
- **A memory limit.** For [the browser that makes the pictures](pictures.md#limits), set `MemoryMax=` together with `OOMPolicy=continue`. Without the second line, systemd stops servr when the kernel ends the browser at the limit.

After each change of the unit, run `systemctl --user daemon-reload`, then `systemctl --user restart tenant-servr`.

## Read the logs

- `~/.local/state/tenant-servr/server.log` is the log of the server, as without a service.
- `journalctl --user -u tenant-servr` shows the lines of the command before the server starts.

## Go back to a start by hand

```sh
systemctl --user disable --now tenant-servr
servr start
```
