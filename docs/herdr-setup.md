# Herdr and the question tool

[Herdr](https://herdr.dev) is a terminal program that holds the agents of your work side by side in panes. With the kit, one agent can start others in Herdr, wait for them, and get their reply. This page says how to set that up, and what to do when a reply does not arrive. The last part is about the tool with which an agent [asks you questions](#the-question-extension).

The kit does not install, update, or start Herdr. Herdr is optional: without it, the rest of the kit works. Pi inside Herdr was not tested as a running setup.

## Set up Herdr with the kit

1. See whether you have Herdr. With only the Herdr app, another program with the command `hc`, go to step 2, and leave out the integration and its row in step 3. The kit then [looks for the session file of a Pi pane by your prompt](../packages/tenantext/docs/herdr-watch.md#status-words).

   The command prints the path and version of Herdr, or nothing:

   ```sh
   command -v herdr && herdr --version
   ```

   Without an answer, install Herdr first, as [its website](https://herdr.dev) says. With one, do not install a second copy, and do not run `herdr update` for this setup. The kit needs no special version.
2. [Install the kit](../INSTALL.md#run-installsh), if you do not have it. The core install has all parts of the kit for Herdr. With `herdr` on `PATH`, each new install and each upgrade also puts [the Herdr Pi integration](#the-herdr-pi-integration) into the profile. When you got Herdr after the profile, do [its steps](#the-herdr-pi-integration) now.
3. The doctor can send the tokens of your Copilot and Anthropic logins to [their usage addresses](guides/privacy-meters.md#doctor), unless these meters are in [the mode `off`](guides/privacy-meters.md#switch-the-meters-off). Start Pi in a pane of Herdr or a terminal of the app, and run [`/tenantext-doctor`](../packages/tenantext/docs/doctor.md). Two rows show the setup:
   - `herdr-pi-integration` says `current`.
   - `herdr-skill` names the folder of the scripts.
4. The next request opens a real session at a model provider, with your access, and can cost money. Ask the agent in plain words, for example "start a reviewer with the model `<model>` for my last commit". Leave the model out only when [the settings](../packages/tenantext/docs/herdr-skill.md#settings) name one. [The herdr skill](../packages/tenantext/docs/herdr-skill.md) says what it can do, and [`herdr-watch`](../packages/tenantext/docs/herdr-watch.md) how it waits.

## The Herdr Pi integration

Herdr learns from this Pi extension, `herdr-agent-state.ts`, what an agent does and where its transcript is. The scripts of the kit read the reply from that transcript. So without the integration, a wait can end without the reply.

Do these steps when it is missing, and after each update of Herdr. They need `herdr`: `hc` is not enough. Replace `<name>` with your profile, and keep `PI_CODING_AGENT_DIR` in front. Without it, Herdr writes into `~/.pi/agent/extensions`, which a profile of the kit does not load.

1. Install the integration. Herdr writes the file of its own version, and replaces an older one:

   ```sh
   PI_CODING_AGENT_DIR="$HOME/.pi/profiles/<name>" herdr integration install pi
   ```

2. Check it. The line must say `current`:

   ```sh
   PI_CODING_AGENT_DIR="$HOME/.pi/profiles/<name>" herdr integration status | grep '^pi:'
   ```

3. Start the Pi sessions of this profile again: Pi loads extensions at the start.
4. Check one of them. `herdr agent get <pane>` must show an `agent_session` that is not null. `<pane>` is the ID of its pane in Herdr.

The next upgrade of the profile does step 1 too. Without `herdr` on `PATH`, `install.sh` skips it with one `herdr:` line. When it fails, `install.sh` prints a `herdr:` warning and goes on.

### When the transcript path is missing

You see `NO TRANSCRIPT PATH from Herdr for this pane` and the end of the screen, or the status `no transcript path, read the screen`. The other agent does not stop because of this. Read its answer on the screen, and do not send the prompt again. Then look for the cause:

- The integration is missing in the profile of that pane. Do the steps above.
- The pane runs without `HERDR_SOCKET_PATH`, the variable that names the Herdr server. Start the agent in a pane of Herdr.
- The transcript does not exist yet. Read it later: ask your agent for the last reply of the pane.

[The status words](../packages/tenantext/docs/herdr-watch.md#status-words) cover each other end of a wait.

### When the doctor finds a problem

For these rows, the doctor only runs `--version` and `herdr integration status`, at most 3 seconds each, and installs nothing. The rows `copilot` and `anthropic` [can send login tokens](guides/privacy-meters.md#doctor).

| Row | What it says | What to do |
| --- | --- | --- |
| `herdr` | The versions of `herdr` and of `hc`, the command of the Herdr app. With neither, `info`, and no other Herdr row | Step 1 of the setup |
| `herdr-pi-integration` | A warning for `outdated`, with the command. `info` for `not installed` and `unknown` | The steps above |
| `herdr-skill` | A warning when a script is missing, with the folders that it searched | Get the clone complete again, for example with a new pull |

The doctor and `herdr-watch` take the scripts from the copy of the kit.

## The commands of the herdr skill

| Command | What it does |
| --- | --- |
| `/spawn_agent` | Starts a new agent in a pane |
| `/handoff_coordinator` | Hands the work of a coordinator, the agent that directs the others, to a new one |
| `/free-review` | Turns [the free reviewer](../packages/tenantext/skills/herdr/SPAWN.md#free-review) beside the main reviewer on or off for a coordinator session |

In Pi, each command has a second name, for example `/tenantext:spawn_agent`. `install.sh` links both names into `<profile>/prompts`.

### The Pi links

- `install.sh` replaces a link into the clone. It keeps each other file or link, and prints a `skipped:` line for it.
  The core edition also replaces a link to the same file of another kit, because that one can start other agent programs.
- When `<profile>/prompts` is not a folder inside the profile, it makes no link, and prints one `skipped:` line.
- Pi loads a new link at the start of a session or after `/reload`. It skips a link whose target is gone.

After you move the clone, the links point to the old place, and an upgrade keeps them. To repair them:

1. Move the old links out of `<profile>/prompts`.
2. Do [the check before an upgrade](guides/optional-modules.md#before-an-upgrade). An upgrade turns off each AWS row that you do not name.
3. Run the upgrade of the profile.

### A handoff in the Herdr app

On Linux and macOS, a new coordinator can collect task replies after a handoff. On macOS, the handoff waits for possible jobs. When it stops because it cannot check for jobs, read [the instructions](../packages/tenantext/skills/herdr/SPAWN.md#coordinator-handoff) before you try again.

### The chat files of the start command

With a nonempty `HC_TERMINAL_ID`, as in a terminal of the Herdr app, the start command of your profile also loads two Pi extensions, when it can read them. Each one tells a chat page about the session:

- For the chat page of the Herdr app: `mods/chat-pane/pi-session.js` from `$HERDR_APP_HOME`, else `~/.config/herdr-app`.
- For the chat of Pi Roam, which does not need the Herdr app: `tenant.hc-start/pi-chat.ts` from `$XDG_DATA_HOME`, else `~/.local/share`. The plugin `tenant.hc-start` of Pi Roam writes this file. A relative `$XDG_DATA_HOME` does not count.

One Pi can load both. The start command does not add a file that you already name with `-e` or `--extension`. It adds no Pi Roam extension when the file is missing or not readable, or when neither `$XDG_DATA_HOME` nor `$HOME` is an absolute path.

A start with `--agent-dir <folder>` as the first argument gets neither file. Name the file yourself with `-e <file>`, after the folder.

## The question extension

The package `@juicesharp/rpiv-ask-user-question` gives Pi the tool `ask_user_question`: the agent shows you a question with choices. The core install adds it under `<profile>/npm/`. When it is missing, Pi installs it at the next start, which needs the network. Without the tool, for example in a session without a terminal, the agent asks in plain text.

- The dialog needs an interactive session. Nobody has tested it live with this version.
- The extension reads its guidance from a file in the configuration folder of your user, outside the profile. The kit does not write or check that file.
- Another extension in the same Pi process can answer an open question, through the event `rpiv:ask-user:answer`.

[The maintenance page](herdr-setup-maintenance.md) has the version, its review, and the live checks that are still open.
