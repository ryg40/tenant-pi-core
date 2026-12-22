# Accounts on this host

`tenant-pi account` shows the saved logins and the active accounts for new sessions and [Herdr Role models](role-set.md#active-accounts). It does not start Pi or sync hosts. Replace `tenant-pi` with your profile name.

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

| Exit | Result |
| --- | --- |
| `0` | The command finished. |
| `2` | The command refused the change. |
| `3` | The command could not finish the change. Correct the reported problem before you retry. |
