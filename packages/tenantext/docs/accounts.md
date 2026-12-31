# Accounts on this host

With `tenant-pi account` you sign in to more than one Codex account and choose the one for new sessions.

Run it in a shell, not in Pi. It does not start Pi. Only you run the commands that change something, not an agent. Replace `tenant-pi` with the name of your profile. `tenant-pi account status` shows the saved logins and the accounts for new sessions and for [the role models of the Herdr app](role-set.md#active-accounts). Each command changes this computer only, unless you add [`--sync`](#run-the-command-on-each-connected-machine).

## Sign in to an account

Codex has the slots `1` to `3`. Its logins belong to this Pi profile.

1. See what you have:

   ```sh
   tenant-pi account status
   ```

   It reads local files, and does not test a login or a quota. A slot is `signed in` or has `no login`. `meter off` shows when the footer does not read that slot.

2. Sign in to one slot, and finish it before you start the next. Codex 1 comes before the other Codex slots. `--no-browser` is for a computer without a browser:

   ```sh
   tenant-pi account login codex 1
   tenant-pi account login codex 2 --no-browser
   ```

3. [Select the slot](#select-an-account) for new sessions. `login` does not do that.

The command refuses an account that another slot already has. In that case, choose the other account in the browser, or use a private window.

- **Codex.** Pi keeps each login in `auth.json`. Codex 2 and 3 need the extension `codex-accounts` for model requests.

## Select an account

`use` changes the account of new sessions, within these limits:

- **Codex.** The default of new Pi sessions, only when it is a direct Codex account now. It then adds the model to `enabledModels` when that list needs it. A [gateway](codex-routing.md) or another provider stays the default: to use the slot, [select its model](../../../docs/guides/providers.md#select-a-model) in Pi.

1. Run `use` with the slot. The command checks the login and the model table before it changes them:

   ```sh
   tenant-pi account use codex 2
   ```

2. Start a new Pi session. Running Pi sessions keep their account.
3. Run `tenant-pi account` to check the result. When the two choices differ, it prints the command that makes them equal.
4. With the Herdr app, open **Role models** again. It shows the same account. Without a model table, nothing is to do there.

- `use` also turns the meter of the slot on.
- **Model table.** `use` changes only the active account, not a fixed model ID or an account that you named. The old file stays as `model-table.json.prev`.

## When an account is at its limit

The footer shows a red chip with `✗` at 10% or less, and `↺` with the time until the limit renews. It does not show the 5-hour limit: for that one, run `/codex-accounts limits` in Pi. It leaves out slots with `meter off`. It measures a configured [`tokenFile`](codex-accounts.md#read-the-logins-of-a-gateway), not the Pi login.

You can wait, or change the account.

1. Run `tenant-pi account status` and look for another slot that is `signed in`. It tests no quota, so look at that too. If there is no other slot, [sign in](#sign-in-to-an-account).
2. [Select it](#select-an-account) and start a new session. To go on in a running Pi session, use `/model` to choose a model of the other Codex slot. Codex 2 is the provider `openai-codex-2`, Codex 3 is `openai-codex-3`. If you signed in to that slot after the session started, run `/reload` first.

No command changes the account by itself. A gateway can [choose between Codex accounts](codex-routing.md#route-choices) for you.

## Run the command on each connected machine

Put `--sync` at the end of `login` or `use`. After this computer, the command runs on each machine that `hc machine ls` shows as connected, one after the other.

Warning: a slot number is not an account. Slot 2 can hold another account on another machine, and `use --sync` selects by number. Run `tenant-pi account status` on each machine first.

```sh
tenant-pi account use codex 2 --sync
tenant-pi account login codex 2 --sync
```

- `login --sync` asks for one approval in the browser for each machine. Open the link that each one prints. No login, token or login file goes from one machine to another. The sign-in there runs with `--no-browser`.
- The command uses `ssh` in your terminal and the start command with the same profile name there. The kit there can be older and not know `--sync`. A machine without the start command is skipped.
- When this computer refuses or fails, the command runs on no other one. A failure or Ctrl-C on another machine does not stop the next one. Each machine makes its own checks.
- It does not reach a machine that you added with `hc machine add --via`, because it has no `ssh` target. Two sessions of herdr-core on one machine count as one, and the result names the one that counts.
- It starts no herdr-core. Without a running one here, it reaches no other machine. With `HC_SOCKET` set, it uses the machine list of that herdr-core, as `hc` does.

The last lines give one result for each machine, and the command to run there later when it did not finish or is not connected:

| Result | Meaning |
| --- | --- |
| `done` | The command there ended with exit code 0 |
| `result unclear` | No answer came back, for example after a lost connection. The change can be there or not. Run `tenant-pi account status` on that machine first |

A lost connection ends after about one minute. A long wait for your browser does not end a working one.

## Exit codes

| Exit | Result |
| --- | --- |
| `0` | The command finished. With `--sync`: also on each connected machine that has the start command. |
| `2` | The command refused the change. |
| `3` | The command could not finish the change. Correct the reported problem before you retry. With `--sync`: this machine can be done. Read the result lines. |

## Special cases

- **Model table and settings.** `login` and `use` check an existing `codex-accounts/settings.json` before they add a missing Codex entry. Both add a missing slot to the matching rows of an existing model table and remove its mark `"login": false`. Look at each row that the command names: a row needs an entry to copy and a valid `active` before it can hold more than one account.
- **A start command that you wrote yourself.** `install.sh --shell none` writes none. In yours, add this line after the export of `PI_CODING_AGENT_DIR` and before the start of Pi. Replace `<kit>` with the kit folder, `<name>` with the profile name, and `<Pi program>` with the program of the Pi package. A wrapper script does not work there, because the command reads the modules beside the program.

  ```sh
  if [ "${1-}" = account ]; then shift; exec node "<kit>/packages/tenantext/scripts/account.mjs" "<Pi program>" "<name>" "$@"; fi
  ```
