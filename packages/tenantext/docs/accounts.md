# Accounts on this host

`tenant-pi account` shows the saved logins and the active accounts for new sessions and [Herdr Role models](role-set.md#active-accounts). It does not start Pi. It changes this host only, unless `login` or `use` ends with [`--sync`](#run-the-command-on-each-connected-machine). Replace `tenant-pi` with your profile name.

Only the owner runs `login` and `use`.

`install.sh --shell none` writes no launcher. In a hand-written launcher, add this line after exporting `PI_CODING_AGENT_DIR` and before starting Pi. Substitute the kit folder, the Pi package program and the profile name. Do not pass a wrapper script for `<Pi program>`. The command reads the modules beside the program.

```sh
if [ "${1-}" = account ]; then shift; exec node "<kit>/packages/tenantext/scripts/account.mjs" "<Pi program>" "<name>" "$@"; fi
```

## Sign in to an account

A slot is a number from `1` to `3` in one account family. Codex logins belong to this Pi profile.

1. Run `tenant-pi account status`. For Codex, it checks local files, not token validity or quota. It names a meter only when it is off.
3. Run the appropriate `login` command for each new slot. Finish the sign-in before you start another one.

```sh
tenant-pi account login codex 1
tenant-pi account login codex 2 --no-browser
```

- Sign in to Codex 1 first. Pi stores each direct login separately in `auth.json`. `--no-browser` selects device sign-in. The command refuses an account that another slot already uses. Extra slots need the `codex-accounts` extension for model requests.
- Both `login` and `use` check an existing `codex-accounts/settings.json` before they add a missing Codex entry. Both add missing slots to matching rows of an existing Herdr model table and clear the slot's `"login": false` marks. Only `use` selects the slot. Check any rows the command names. A row needs a matching entry to copy and a valid `active` choice before it can have multiple accounts.

## Select an account

1. Run `tenant-pi account use codex 2`. The command checks the login and the model table before it changes either.
2. Reopen Role models. It now shows the same active account. A host without a table needs no Herdr setup.
3. Run `tenant-pi account` to check the result. If the choices differ, the report gives a command to make them agree.

`use` enables the slot's meter. It changes the root `active` choice, not fixed model IDs or explicit account choices. The table writer keeps the previous file as `model-table.json.prev`.

- Codex: `use` changes a direct Codex default and adds the current model to `enabledModels` if that list needs it. It leaves a [gateway](codex-routing.md) or other provider unchanged. Running Pi sessions keep their provider.

## Run the command on each connected machine

Put `--sync` at the end of `login` or `use`. After this machine, the command runs on each machine that `hc machine ls` shows as connected, one after the other.

```sh
tenant-pi account use codex 2 --sync
tenant-pi account login codex 2 --sync
```

Warning: A slot number is not an account. Slot 2 can hold different accounts on two machines, and `use --sync` selects by number. Run `tenant-pi account status` on each machine first.

- `login --sync` asks for one browser approval per machine. Open the link that each machine prints. No login, token or credential file travels between machines.
- When this machine refuses or fails, the command runs on no other machine.
- The command uses `ssh` in your terminal and the launcher with the same profile name there. That machine needs no kit with `--sync`. A login there uses `--no-browser`.
- Each machine makes its own checks. A refusal, a failure or Ctrl-C on one machine does not stop the next one.
- A machine added with `hc machine add --via` has no `ssh` target, so the command does not run there. Two sessions of herdr-core on one machine count as one machine. The result line names the entry that counts.

The last lines give one result per machine. For each machine that did not finish or is not connected, they show the command to run there later. A machine without the launcher is skipped. The command starts no herdr-core: without a running one on this machine, it reaches no other machine. With `HC_SOCKET` set, it uses the machine list of that herdr-core, as `hc` does.

"Done" means that the account command there finished with exit code 0. "Result unclear" means that no answer came back, for example because the connection was lost. The change can be saved or missing there: run `tenant-pi account status` on that machine first. A lost connection ends after about one minute, then the next machine follows. A long wait for your browser does not end a working connection.

## Exit codes

| Exit | Result |
| --- | --- |
| `0` | The command finished. With `--sync`: also on each connected machine that has the launcher. |
| `2` | The command refused the change. |
| `3` | The command could not finish the change. Correct the reported problem before you retry. With `--sync`: this machine can be done. Read the result lines. |
