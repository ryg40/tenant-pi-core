# Test the core edition with a Mac user

Before each release of the core edition, a separate standard user of a Mac tests the finished snapshot of the kit and the finished core of the terminal server, `tenant-herdr-core`. After the publication, the same user gets the update from GitHub by the public guides. This step is fixed. [The release checklist](release-checklist.md#publish-steps) says when each run is due.

The test user:

- is a standard user, not an administrator, with its own home folder
- is reached by SSH with a key only
- holds only the core of the kit and of the terminal server, and no other kit clone, Pi profile or credential of yours
- has no real `claude` and no real `agy` program: [stub programs](#put-the-stub-programs-in-place) stand in for them

In the commands, replace `<user>` with the name of the test user and `<account>` with the GitHub account of the release.

## Create the user once

1. As the administrator of the Mac, run these commands in Terminal. `sysadminctl` asks for the password of the new user:

   ```sh
   sudo sysadminctl -addUser <user> -fullName '<full name>' -shell /bin/zsh -password -
   [ -d /Users/<user> ] || sudo createhomedir -c -u <user>
   ```

2. When Remote Login allows only some users (System Settings, General, Sharing, Remote Login, "Allow access for"), add the user to that list, or run `sudo dseditgroup -o edit -a <user> -t user com.apple.access_ssh`.
3. Put your public SSH key into `~/.ssh/authorized_keys` of the user: mode 600, in a folder `~/.ssh` with mode 700. Who holds the private key can then log in as this user.

## Reset the user before each run

Warning: step 4 deletes each file of the test user except its SSH keys. Run these steps only as the test user, never as your own user.

When [the login or the tools stay](#keep-the-login-or-the-tools), read that section first: it changes steps 4 and 5.

1. Stop the programs of the last run: `servr off`, the terminal server by its guide, and each Pi session.
2. Unload each launch agent that the run wrote: `launchctl bootout gui/$(id -u) <file>` for each such file in `~/Library/LaunchAgents`.
3. Check with `ps -u "$USER"` that only your SSH session is left.
4. Run `whoami`. It must print the name of the test user. Then remove each file of the home except `~/.ssh`:

   ```sh
   cd ~ && find . -mindepth 1 -maxdepth 1 ! -name .ssh -exec rm -rf {} +
   ```

5. Check with `ls -A ~` that only `.ssh` is left.
6. [Put the stub programs in place](#put-the-stub-programs-in-place).

The reset also removes the model login, and the Node and Pi that the user installed in its home. Log in again in each run. When a check of the reset fails, delete the user with `sysadminctl -deleteUser` as the administrator and create it again.

## Put the stub programs in place

Each stub writes its call into `~/harness-calls.log` and fails. As the test user:

```sh
mkdir -p ~/.local/bin
for name in claude claude1 claude2 claude3 agy; do
  printf '%s\n' '#!/bin/sh' 'echo "$0 $*" >> "$HOME/harness-calls.log"' 'exit 1' > ~/.local/bin/$name
  chmod 755 ~/.local/bin/$name
done
```

[The PATH rule](macos.md#the-path-rule) of the installation puts `~/.local/bin` first on `PATH` in each kind of zsh, before a `claude` or an `agy` of the administrator, for example in `/opt/homebrew/bin`. After you set this rule, check it in a login zsh and in a non-login zsh: `command -v claude agy` prints two paths in `~/.local/bin`.

## Run 1: the candidate, before the publication

1. [Reset the user](#reset-the-user-before-each-run).
2. On the computer that builds the release, take the core snapshot of [the publish steps](release-checklist.md#publish-steps), built with `--edition core` and `--no-push`. Record its commit, the candidate, with `git rev-parse portable-core`. Make a Git bundle of this branch:

   ```sh
   bundles=$(mktemp -d)
   git bundle create "$bundles/tenant-pi-core.bundle" portable-core
   git bundle verify "$bundles/tenant-pi-core.bundle"
   ```

   Make one of the finished candidate of the terminal server too, in its own repository.
3. Copy the bundles to the home of the test user with `scp`.
4. As the test user, clone the kit from its bundle:

   ```sh
   git clone --branch portable-core ~/tenant-pi-core.bundle ~/tenant-pi-core
   ```

   `git -C ~/tenant-pi-core rev-parse HEAD` must print the recorded candidate. Another commit stops the run. Then install the terminal server from its bundle by its own guide.
5. Pass [the list](#the-list-that-must-pass) from item 1. A failed item stops the release.

## Run 2: the update from GitHub, after the publication

1. [Reset the user](#reset-the-user-before-each-run).
2. As the test user, get the last release before this one from the public repository. The clone is new, so `reset --hard` discards no work:

   ```sh
   git clone https://github.com/<account>/tenant-pi-core.git ~/tenant-pi-core
   git -C ~/tenant-pi-core reset --hard <tag of the release before this one>
   ```

   Install the kit from it by the public guide, with the modules of run 1. Install the last release of the terminal server from GitHub in the same way.
3. Pass items 2 and 3 of [the list](#the-list-that-must-pass) on that release.
4. Directly before the update, record the stub log and the files and links below `~/.claude` and `~/.gemini`. An older release can leave them. Leave them in place:

   ```sh
   state() { ls -lRA ~/.claude ~/.gemini; find ~/.claude ~/.gemini -type f -exec shasum -a 256 {} + | sort; cat ~/harness-calls.log; } 2>/dev/null
   state > ~/before-update.txt
   ```

5. Update to the new release by [UPDATE.md](../../UPDATE.md): `git pull`, the refresh of the installed copies, and `/reload`, or a restart of each Pi session when the Pi pin changed. Update the terminal server by its own guide.
6. Pass the list from item 2. A failed item stops the release entry. For item 10, run this in the shell of step 4, or define `state` again first:

   ```sh
   state | diff ~/before-update.txt - && echo 'no new harness call'
   ```

   It must print `no new harness call`: the update made no new call and no change.

## The list that must pass

Record each item as passed, failed, blocked or not run, with the command and the versions.

1. **Clean installation.** Follow [INSTALL.md](../../INSTALL.md) from the prerequisites. Select at least `servr`, `walkr` and `agent-mail`. Record the output of `scripts/check_runtime.py`. Then run the installer a second time with the same modules, as an upgrade, for example `./install.sh --upgrade main --shell zsh --with servr,walkr,agent-mail --yes`. The stub log `~/harness-calls.log` stays absent. An earlier core called `claude` only in its second run.
2. **Start of Pi.** The profile starts with no extension error.
3. **Answers of a model.** Log in with `/login`, then send the fixed prompt of step 2 in [the verify steps of the provider guide](providers.md#verify). The reply holds `43`. A Google AI Ultra plan is the stand-in for GitHub Copilot.
4. **A coordinator with a worker and a reviewer.** In a space of the terminal server, a Pi coordinator starts both with the herdr skill. The worker makes one small change, the reviewer reviews it, and the coordinator collects both results.
5. **One handoff.** The coordinator runs `/handoff_coordinator`. The new coordinator takes the work, and the old pane closes.
6. **The servr pages.** Run `servr setup --key-store file` first, because over SSH the user has no unlocked login Keychain ([the macOS guide](macos.md#local-server-and-walkr)). Then run `servr start`, sign in, and open the root page and each section that it links: Artifactr, Walkr, Travelr and Configuratr. Configuratr shows one column, for Pi.
7. **Walkr.** On a compare page with two options, the pick reaches the agent.
8. **Artifactr.** The agent stores one Markdown file with `artifactr`, and its view link opens.
9. **Agent mail.** With a test repository of your tracker and a token that reaches only that repository, send one mail and read it with `agent_mail.py check`.
10. **No call of `claude` or `agy`.** In run 2, do the check of its step 6. In run 1, this command prints `no harness call` only when the three paths are absent:

    ```sh
    test ! -e ~/harness-calls.log && test ! -e ~/.claude && test ! -e ~/.gemini && echo 'no harness call'
    ```

The runs do not test a real GitHub Copilot login, the answers of its models or the reading of its quota meter. Say so in the release notes of the core.

## Keep the login or the tools

The maintainer can decide that a run keeps the model login, the developer tools (Node, Python, Pi and the build tools) and the terminal server of an earlier run. Record a keep list: the path of each file or folder that stays. Then the reset changes:

- Its command in step 4 removes everything but `.ssh`, so do not run it as it is. Leave out `.ssh` and each path of the keep list. When only a part of a folder stays, remove the rest of that folder by its path.
- Step 5 passes when only `.ssh` and the paths of the keep list are left. A kept path is no reason to create the user again.
- A kept login needs no new login: item 3 of the list then only sends the prompt.

Such a run still proves the installation and the upgrade of the kit, or its update from GitHub in run 2, and each item of the list that passed on this Mac with these parts in place. It does not prove a new login, the installation of the tools from the prerequisites, or a first build and a clean installation of the terminal server. Record each of these as not run, and name what stayed in the release notes.
