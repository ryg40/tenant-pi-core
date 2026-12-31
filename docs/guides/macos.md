# Install the kit on a Mac

This page is for a Mac with Apple silicon (arm64). It says what differs from [INSTALL.md](../../INSTALL.md). macOS is **Not qualified**: an install and a model reply worked on a Mac, but no accepted trial covers the whole kit.

Follow INSTALL.md in order, and do these parts at the named step:

1. [Install Git, Node and Python](#install-git-node-and-python), in place of the Debian steps of [the prerequisites](../../INSTALL.md#prerequisites).
2. [Clone the kit and install Pi](#clone-the-kit-and-install-pi).
3. [Run install.sh](#run-installsh).
4. Add [optional modules](#optional-modules) when you want them.
5. [Start Pi](#first-start).

To update later, start at [Before the pull](../../UPDATE.md#before-the-pull), and run the commands in zsh. An update needs nothing special on a Mac.

The examples keep the kit at `~/tenant-pi` and the profile at `~/.pi/profiles/main`. Use a native terminal, not one under Rosetta. In JSON, write the full path, not `~` or `$HOME`.

## Install Git, Node and Python

Choose one route. Route 1 needs Homebrew. Route 2 is for one user without administrator rights, also over SSH only. Both routes end with [the PATH lines and the checks](#the-path-lines-and-the-checks).

Warning: installation commands change the machine. Review each command before you run it.

### Route 1: Homebrew

If `brew` is missing, first [install Homebrew](https://docs.brew.sh/Installation). Its prefix on Apple silicon is `/opt/homebrew`. Check each formula for your macOS version first. On 16 December 2026, Homebrew had prebuilt packages of all three for macOS 15, 26 and 27, and none for macOS 14.

Install Git, Python and Node 24, and add their PATH line to `~/.zshenv`:

```sh
brew install git python@3.12 node@24
echo 'export PATH="/opt/homebrew/opt/node@24/bin:/opt/homebrew/opt/python@3.12/libexec/bin:/opt/homebrew/bin:$PATH"' >> "$HOME/.zshenv"
```

The line makes `python3` the Python of Homebrew, not the one of the system. Homebrew does not put `node@24` on the `PATH` itself.

### Route 2: one user without Homebrew

Each tool goes into your home folder. Each download has a pinned checksum or a checksum of its publisher.

1. Check Git. The Git of the Apple developer tools, `/usr/bin/git`, must print a version:

   ```sh
   git --version
   ```

   If it prints no version, install the Command Line Tools of Apple with `xcode-select --install`, or ask the administrator of the Mac.

2. Make the folder of your commands, and go into a new empty folder for the downloads:

   ```sh
   mkdir -p "$HOME/.local/bin"
   cd "$(mktemp -d)"
   ```

3. Install uv 0.14.0 of Astral from its GitHub release. The pinned line is the line of the archive in the file `sha256.sum` of the release. Route 2 uses its own uv, also when another user has one.

   Run the lines one at a time. The second line must print `uv-aarch64-apple-darwin.tar.gz: OK`. Stop at any other output.

   ```sh
   curl -fsSLO https://github.com/astral-sh/uv/releases/download/0.14.0/uv-aarch64-apple-darwin.tar.gz
   echo '9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1  uv-aarch64-apple-darwin.tar.gz' | shasum -a 256 -c
   tar -xzf uv-aarch64-apple-darwin.tar.gz
   install -m 755 uv-aarch64-apple-darwin/uv uv-aarch64-apple-darwin/uvx "$HOME/.local/bin/"
   ```

4. Install Python 3.12 with uv:

   ```sh
   "$HOME/.local/bin/uv" python install 3.12 --default
   ```

   uv downloads CPython of the `python-build-standalone` project of Astral. It checks each archive against the SHA-256 of its own download list. It puts `python3.12`, `python3` and `python` into `~/.local/bin`. uv 0.14.0 warns that `--default` is experimental, and that `~/.local/bin` is not on your PATH yet; the PATH lines come in a later step.

5. Install nvm 0.40.8 of the `nvm-sh` project from its GitHub tag. The pinned line is the SHA-256 of `install.sh` at the tag `v0.40.8`.

   Run the lines one at a time. The second line must print `install.sh: OK`. Stop at any other output.

   ```sh
   curl -fsSLO https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.8/install.sh
   echo '48a0eee9a60e07422dce0eb5774754c83889570ca1ee2566c516acbe8af03a9e  install.sh' | shasum -a 256 -c
   PROFILE=/dev/null bash install.sh
   ```

   The script installs nvm into `~/.nvm` from the same tag. With `PROFILE=/dev/null`, it edits no startup file; step 7 writes the lines.

6. Install Node 24 with nvm:

   ```sh
   . "$HOME/.nvm/nvm.sh"
   nvm install 24
   ```

   nvm downloads Node from nodejs.org and checks it against the `SHASUMS256.txt` of that release: the output has `Checksums matched!`. The first Node that nvm installs becomes its default.

7. Add the nvm lines to `~/.zshenv`:

   ```sh
   printf '%s\n' 'export NVM_DIR="$HOME/.nvm"' '[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"' >> "$HOME/.zshenv"
   ```

   Each zsh then loads nvm and its default Node, also `zsh -c` and `ssh <host> <command>`. Observed on Apple silicon: each zsh start then takes about 0.3 seconds longer.

### The PATH lines and the checks

1. Add the last lines of [the PATH rule](#the-path-rule):

   ```sh
   echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.zshenv"
   echo '. "$HOME/.zshenv"' >> "$HOME/.zprofile"
   ```

2. Open a new Terminal window, or run `exec zsh -l`. The new shell reads the files.

3. Check the tools:

   ```sh
   git --version
   python3 --version
   node --version
   file "$(command -v node)"
   node -p 'process.arch'
   ```

   Python must report a 3.12 version, and Node a 24.x version. The `file` output should show `arm64`; `process.arch` must print `arm64`.
   If `file` reports a symbolic link, inspect its target with `file -L "$(command -v node)"`.
   Stop on `x86_64` or `x64`; correct the terminal and tool paths rather than adding Rosetta.

## Clone the kit and install Pi

1. [Clone the kit](../../INSTALL.md#clone). The install command of Pi reads the version from the clone.
2. Choose where Pi goes.

   Warning: a global install can replace the `pi` command that other profiles use.

   For a separate install, put `--prefix "$HOME/.npm-tenant-pi"` before the `--` of the npm command. The folder must not hold a Pi yet, because the install replaces it; else choose another name.
3. Run the npm command of [Install Pi](../../INSTALL.md#install-pi) from `"$HOME/tenant-pi"`. Do not run npm with `sudo`.
4. If you use a prefix, put the line `export PATH="$HOME/.npm-tenant-pi/bin:$PATH"`, with your prefix, into `~/.zshenv` above its `~/.local/bin` line. Then open a new shell.
5. Run `cd "$HOME/tenant-pi"`, then `python3 scripts/check_runtime.py`.

## Run install.sh

1. Follow [the installer instructions](../../INSTALL.md#run-installsh). Run `./install.sh` from zsh. With `--shell zsh`, the kit manages [aliases](../../INSTALL.md#default-commands) for `pi`, `pi-core` and the profile name. With `--shell none`, it leaves the startup file, all launchers and aliases alone.
2. Open a new shell to load the aliases.
3. With `--shell zsh`, check the order of [the PATH rule](#the-path-rule). Each command must print the path `~/.local/bin/pi` of your home:

   ```sh
   whence -p pi
   zsh -c 'whence -p pi'
   zsh -lc 'whence -p pi'
   ```

   From another computer, `ssh <host> 'whence -p pi'` must print the same path.

## First start

Start Pi from a terminal. An app that you open from Finder or the Dock does not read the zsh startup files.
If you use the [Tenantext gateway](../../INSTALL.md#first-start), export its URL and key in the zsh that starts Pi.

For the default profile, run `pi`. For another profile, run its named launcher. In the shell that is already open, use the full launcher path, for example `"$HOME/.local/bin/main"`. After `--shell none`, [start without a launcher](../../INSTALL.md#start-without-a-launcher).

Then follow the check of [the first start](../../INSTALL.md#first-start), including the choice of a model.

## Optional modules

Choose a module in [the module guide](modules.md). [Add a module](modules.md#add-a-module) works on a Mac too, in zsh and with `--shell zsh`. Before an upgrade, check [its conditions](optional-modules.md#before-an-upgrade). These modules differ on a Mac:

- **Desktop control**: use `computer-use-macos` in place of `computer-use`. `install.sh --with computer-use` stops before its first write. Read [computer use on a Mac](computer-use-macos.md) first: it has the warnings and the grants.
- **`aws-core`**: run `brew install uv` first, or use the uv of route 2. The [AWS MCP server](aws-agent-toolkit.md) starts with `uvx`, which `uv` provides.
- **`okknow`**: export `OKKNOW_ORIGIN`, `OPENKNOWLEDGE_USERNAME` and `OPENKNOWLEDGE_PASSWORD` in `~/.zshenv` ([the PATH rule](#the-path-rule)), then start a new shell. After the install, run `okknow doctor`; its last line must be `doctor: PASS`. See [okknow](okknow.md). Not verified on macOS: the interactive wizard and the command with credentials.
- **`hermes` and `wiki`**: they use the native module `better-sqlite3`, which has a prebuilt binary for Apple silicon. Only when no binary fits, a build from source needs the Apple tools: `xcode-select --install`. Do not run `npm audit fix` in the profile.
- **`servr` and `walkr`**: see [the local server and Walkr](#local-server-and-walkr).

### Local server and Walkr

Warning: Do not set a public origin on a shared Mac. Other local users could read Walkr sessions, submit answers and delete archived sessions without signing in.

Before the first `servr start` over SSH, or for a user who never logged in at the screen of the Mac, choose the file key store:

```sh
servr setup --key-store file
```

The default store on macOS is the login Keychain. Without an unlocked login Keychain, `servr start` exits with code 6 and starts no server. The file store keeps the key in `~/.config/tenant-servr/admin-key` with mode 0600. See [the login](servr-reference.md#the-login-of-servr).

`artifactr upload` scans each file with Betterleaks 1.9.0 first. Install it by [the scanner section](#scanner-the-betterleaks-binary) before the first upload. Without it, the upload exits with code 5 and stores nothing.

Run `servr start` by hand after each login.
`servr off` also stops the live Walkr server of the same clone. When it cannot prove that the process is that server, it sends no signal and prints the process ID and the next command. By default, the Walkr server also stops by itself after 45 minutes without use.

## Scanner: the Betterleaks binary

`artifactr upload` and the scan hook of the kit run [Betterleaks](../secret-handling.md#install-betterleaks) at the version that the kit pins, 1.9.0. Choose one of two routes, and run each step in zsh. Route 1 checks a pinned checksum. The cask of route 2 has no pinned checksum in this kit.

### Route 1: the release archive

Follow [Install Betterleaks](../secret-handling.md#install-betterleaks) with its macOS differences: the `darwin_arm64` archive, `shasum -a 256 -c` and no check of the extracted binary. Then use these differences in zsh:

- Install the binary into a directory of your own: `mkdir -p "$HOME/.local/bin"`, then `install -m 755 betterleaks "$HOME/.local/bin/betterleaks"`.
- [The PATH rule](#the-path-rule) puts `~/.local/bin` on `PATH`. In a new shell, `command -v betterleaks` must print the path of the binary.

Check the version with `betterleaks version`. Not verified: macOS Gatekeeper accepts the binary without a prompt.

### Route 2: the Homebrew cask

1. Install the cask.

   ```sh
   brew install --cask betterleaks/tap/betterleaks@1
   ```

   The cask installs the command `betterleaks-v1`, not `betterleaks`.

2. Name the command for the scan. Add this line to `~/.zshenv` ([the PATH rule](#the-path-rule)):

   ```sh
   export BETTERLEAKS_BIN=betterleaks-v1
   ```

   Run `exec zsh`. Then `echo "$BETTERLEAKS_BIN"` must print `betterleaks-v1`.

3. Check the version.

   ```sh
   betterleaks-v1 version
   ```

   The command must print `1.9.0`. Another version stops the scan. Then use route 1.

Not verified: the version that the cask installs, and the output of `betterleaks-v1 version`.

### Check the scan

Run the scan in the kit:

```sh
cd "$HOME/tenant-pi"
scripts/scan.sh --level fail tree
```

The command must end with exit code 0. Exit code 2 shows a missing binary or another version.
Keep `PATH` or `BETTERLEAKS_BIN` in the zsh that runs Git hooks: [the PATH rule](#the-path-rule) gives them to each zsh.
A failure leaves the scan `blocked`; do not skip the hook. Not verified: a complete scan-hook run on macOS.

## Herdr

In a terminal of the Herdr app, the Herdr skill supports [coordinator handoff](../../packages/tenantext/skills/herdr/SPAWN.md#coordinator-handoff) and the task ledger, with which the new coordinator collects replies to earlier tasks. A running job in the terminal of the coordinator blocks the handoff until the job ends.

Warning: to hand off sooner, name the job and agree to let it stop when the terminal closes.

Without the app, start the coordinator in a terminal of hc with the labels of a space: see [section 3a of the Herdr skill](../../packages/tenantext/skills/herdr/SPAWN.md#3a-in-a-pane-of-the-herdr-app).

## The PATH rule

zsh reads these startup files:

| File | Read by |
| --- | --- |
| `~/.zshenv` | Each zsh, also `zsh -c`, `ssh <host> <command>` and a terminal of hc |
| `/etc/zprofile`, then `~/.zprofile` | A login shell, for example a new Terminal window or `ssh <host>` with no command |
| `~/.zshrc` | An interactive shell |

`/etc/zprofile` of macOS runs `path_helper`. It puts the folders of `/etc/paths` and `/etc/paths.d` before the folders that `~/.zshenv` added. There, `/usr/bin/python3` is Python 3.9, too old for the kit. A file in `/etc/paths.d` can also put `/opt/homebrew/bin`, with a `node` of another version, on the PATH of each user.

The rule has three parts:

1. `~/.zshenv` holds each PATH and variable line of this guide. The lines that select Node and Python come first. The last PATH line is:

   ```sh
   export PATH="$HOME/.local/bin:$PATH"
   ```

2. The last line of `~/.zprofile` reads `~/.zshenv` again, after `/etc/zprofile`:

   ```sh
   . "$HOME/.zshenv"
   ```

3. `~/.zshrc` holds no PATH line and no nvm line. Move such lines to `~/.zshenv`. The installer of the kit writes only its alias blocks into `~/.zshrc`.

Then `~/.local/bin` comes first in each kind of shell. It holds the kit launcher `pi` and the commands of the kit modules, and on route 2 also `uv` and `python3`. So the kit launcher starts for a typed `pi`, for a program that starts `pi` by `PATH`, and for `ssh <host> pi`. [The PATH lines and the checks](#the-path-lines-and-the-checks) write the lines, and [Run install.sh](#run-installsh) checks the order.
