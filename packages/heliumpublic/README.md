# heliumpublic

This optional kit module lets an agent use a remote Helium browser over SSH. The remote computer with your browser is the seat, and you provide it. The module has one skill and one command, `heliumpublic`.

Warning: what the browser of the seat shows, also on a page where you are signed in, goes into the conversation, and so to the model provider.

## Set it up

You need Python 3.11 or later and `ssh` here. In the seat, you need Helium with an open CDP port (the Chrome DevTools Protocol) and `agent-browser`, and Pi for the screen tasks.

1. Get the SSH key of the seat, and a known-hosts file that holds the host key of the seat. The command accepts no other host key, and it cannot ask for a password.
2. Write `~/.config/heliumpublic/config.json`. These values are examples. Replace each one with the value of your seat:

   ```json
   {
     "host": "127.0.0.1",
     "port": 2222,
     "user": "seat",
     "keyFile": "~/.ssh/seat_ed25519",
     "knownHostsFile": "~/.config/heliumpublic/known_hosts",
     "cdpPort": 9222,
     "piLauncher": "/home/seat/.local/bin/main"
   }
   ```

   `127.0.0.1` is this computer, unless a port forward leads to the seat. The file holds no secret, only the path of the key.
3. Do [Add heliumpublic](../../docs/guides/heliumpublic.md#add-heliumpublic) for your profile. The install makes no SSH connection and does not write the config file.
4. Test the connection. The command lists the tabs of the seat:

   ```sh
   heliumpublic tab list
   ```

When the command refuses to start, its message names what is missing, and [the exit code](#exit-codes) says which kind of fault it is.

## Forms

**Browser control** runs `agent-browser` in the seat and returns its output and its exit code. Use `--` before the arguments when the first one could be read as `screen-task`:

```sh
heliumpublic <agent-browser arguments>
heliumpublic -- <agent-browser arguments>
```

The command in the seat is `agent-browser --cdp <cdpPort> --idle-timeout 2h <arguments>`. After 2 hours without a command, its helper process ends. Helium and its tabs stay, and the next command starts a new one. Your own `--idle-timeout` wins.

**A screenshot** comes back to this computer.

Warning: a screenshot replaces an existing file at the output path.

```sh
heliumpublic screenshot [options] [selector] [local-path]
```

- The file goes only to `local-path`, or to a new name in the current folder when you leave it out. The command prints the path, with `--json` on standard error.
- One argument alone is the path only when it contains `/` or ends with `.png`, `.jpg`, `.jpeg` or `.webp`. Else it is the selector.
- The folder must exist. The command refuses a symbolic link, and an image of more than 64 MiB. It removes its temporary file in the seat.

**A screen task** gives a prompt to the Pi of the seat, waits, and prints the reply. It runs `<piLauncher> -p "<prompt>"`, so the prompt also goes to the model provider of that Pi:

```sh
heliumpublic screen-task "<prompt>"
```

## Configuration

The file is `~/.config/heliumpublic/config.json`, or `$XDG_CONFIG_HOME/heliumpublic/config.json`, or the file in `HELIUMPUBLIC_CONFIG`. The two variables count only with an absolute path. The command refuses a relative path in `HELIUMPUBLIC_CONFIG`, and an unknown key in the file. A variable that is not empty wins over its key:

| Key | Variable | Needed for |
| --- | --- | --- |
| `host` | `HELIUMPUBLIC_HOST` | Every form |
| `port` | `HELIUMPUBLIC_PORT` | Every form |
| `user` | `HELIUMPUBLIC_USER` | Every form |
| `keyFile` | `HELIUMPUBLIC_KEY_FILE` | Every form |
| `knownHostsFile` | `HELIUMPUBLIC_KNOWN_HOSTS_FILE` | Every form |
| `cdpPort` | `HELIUMPUBLIC_CDP_PORT` | Browser control and screenshots |
| `piLauncher` | `HELIUMPUBLIC_PI_LAUNCHER` | Screen tasks. An absolute path in the seat |

Each form makes one SSH call. The call does not read your SSH config: it uses `-F /dev/null`, `-o IdentitiesOnly=yes`, `-o BatchMode=yes`, `-o StrictHostKeyChecking=yes`, `-o GlobalKnownHostsFile=/dev/null` and `-o UserKnownHostsFile=<knownHostsFile>`. Each argument is quoted, so the shell of the seat runs none of your text as a command.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | The screenshot did not arrive or is broken, or the remote command ended with 1 |
| `2` | A wrong argument, a fault in the config (also a missing or unknown key, or a `keyFile` or `knownHostsFile` that does not exist), a refused output path, or no `ssh` here. No SSH call was made |
| `4` | There is no config file, and the variables do not give each needed value. The message names the path. No SSH call was made |
| Another code | The exit code of `ssh` or of the remote command |

## For the maintainer

This package is separate from `packages/tenantext`, because Pi loads every skill of a package. So a profile without `heliumpublic` does not get the skill. The command is `skills/heliumpublic/scripts/heliumpublic`, with the standard library of Python only. `--idle-timeout` is in the command because agent-browser 0.37.0 has no idle end of its own for a `--cdp` browser.

[The guide](../../docs/guides/heliumpublic.md) says what the install links, and how to remove the module.
