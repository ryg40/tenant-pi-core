# What the installer reads, sends and writes

[The privacy guide](privacy.md) says what the installed components do later.

`<profile>` is the folder of your Pi profile.

## What the scripts do after your yes

- **Profile.** `install.sh` writes the missing files of the profile folder. It changes an existing settings file only after you approve the shown change and after a backup.
- **Startup file.** It adds two blocks with the commands of the kit to one file, `~/.bashrc` or `${ZDOTDIR:-$HOME}/.zshrc`, after a backup. With `--shell none`, it edits no startup file and writes no launcher.
- **Commands.** It writes the launcher of the profile, `pi` and `pi-core` into `~/.local/bin`. They change `PATH` only for the programs that they start. When this computer has `credsync`, each start gets [the approved secrets of the project](project-secrets.md) and a record with their names, never a value. `pi-core` keeps the variables of your shell, except the session data.
- **Packages.** It runs Pi, or the program of `--runtime`, as `<runtime> install <spec>`, and as `<runtime> remove` for [the old macOS desktop package](one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package). `scripts/patch_extension_peers.mjs` rewrites only `package.json` files of npm modules of the profile; see [host peer overrides](../host-peer-overrides.md). No script runs `pip` or a package manager of the system. `git` runs only for the AWS rows. With the command `herdr`, each run also starts `herdr integration install pi`, and Herdr writes [`<profile>/extensions/herdr-agent-state.ts`](install-reference.md#what-the-script-writes), which gives Herdr the path of the session file.

## Files outside of the profile

Each run with Bash or Zsh writes the commands above. The links `herdr-role-set`, `herdr-place`, and `model-place` of [the herdr skill](../../packages/tenantext/docs/herdr-skill.md) also go into `~/.local/bin`.

These modules write more outside of the profile settings. [The page of each module](modules.md) names every file.

- **`okknow`, `servr`, `heliumpublic`, `confluence`, `commandr`, `agent-mail`, `walkr`:** links to their commands in `~/.local/bin`.
- **`okknow`:** `~/.config/okknow/config.json` with only the address, and an entry in `<profile>/mcp.json` with a command and no credential.
- **`servr`:** the optional app pages in `~/.local/share/tenant-servr/app/`.
- **`agent-mail`:** a copy of `agent_mail.py` and of the `.gitleaks.toml` of the kit in `~/.local/share/tenant-pi/agent-mail/`.
- **`walkr`:** [its skills](walkr.md) for all your agent programs.
- **AWS rows:** the clone in `~/.local/share/tenant-pi/git`. `aws-core` also writes the entry `aws-mcp` in `<profile>/mcp.json`, with no credential and no profile name, and its record `<profile>/kit-aws.json`.

## Requests during the install

- **npm.** The question module, the npm modules of `--with`, the app pages of `servr` and `walkr`, and the packages of `memory` come through `npm`.
- **AWS rows.** `git clone` and `git fetch` get the Agent Toolkit for AWS from GitHub, when the clone is missing or at another commit.
- **`okknow`.** `okknow setup` checks only the address that you chose, once: a GET of `/` and a POST to `/mcp`, without a login. Your user name and password go there [only after your yes](okknow.md#the-okknow-setup-wizard) to `Send OPENKNOWLEDGE_USERNAME/PASSWORD to <origin>?`. It writes no credential.
- **`computer-use`** gets its program from GitHub, at the install or, when it is missing, at the first tool call.
- **`computer-use-macos`.** [Its setup](privacy-services.md#computer-use) can fetch files from GitHub, when the built files are missing.

## What each place holds

| Place | Holds | In Git |
| --- | --- | --- |
| The clone of the kit | The source. No value of yours | Yes |
| `.local/` in the clone | The deny list of the scanner, which only a release needs, and the session log. It can hold private text | No. The ignore rule of Git is no security control |
| `<profile>` | `settings.json` and `models.json` from the templates. After the first start, Pi adds `auth.json`, `models-store.json`, `sessions/`, `npm/`, the state of modules, and `bin/` only for a tool that it downloads | No |
| `~/.pi/agent`, the live profile | Your own Pi setup. The installer refuses it and never writes it | No |

## Scripts that start other programs

- `scripts/check_runtime.py` runs `pi --version`, or the program of `--pi` or `--launcher`, with an empty temporary `PI_CODING_AGENT_DIR` and all other variables of your shell. Not verified: what another program does then.
- `scripts/installed_versions.py` sends its own text to `python3` on each SSH host that you name, and writes no file there. It runs `git` and `--version` of the installed programs, reads the launcher of Pi and the links of the skills.

## Credentials

- No template of the kit has a field for a secret value. In `models.json`, write a key as a `$NAME` reference, and `export` the name in the shell that starts Pi.
- `TENANTEXT_LITELLM_BASE_URL` is no secret. `TENANTEXT_LITELLM_API_KEY` is one, and never enters a file of the kit.
- `/login` of Pi writes `<profile>/auth.json`.
- [`tenant-pi account`](../../packages/tenantext/docs/accounts.md) reads the logins of Pi on this computer. Only `login` needs the network, and `--sync`, which uses SSH. Pi writes the Codex logins in the profile. The command can change profile settings, the choices of the meters and the Herdr model table.

## What the scanner checks

`scripts/scan.sh` checks the files that Git tracks before they leave the computer: secrets, private names of hosts, and files that hide content from the scan. It sends nothing. It does not check files that Git does not track, a profile folder, a secret that is split over lines or encrypted, or the names of commit authors. See [secret handling](../secret-handling.md).

For a release, `scripts/publish_check.py` also looks for patterns of private keys and tokens, and for [content that a public reader must not get](../publishing.md#public-reader-rules). Neither check is a full audit for secrets.
