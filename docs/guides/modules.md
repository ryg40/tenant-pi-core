# Module guide

A module is one part of the kit that you can add to a Pi profile. This page helps you choose a module, add it and remove it.

- **Choose**: go through the groups on this page. Each entry says what the module gives, what it needs and where its page is.
- **Add or remove**: do [add a module](#add-a-module) or [remove a module](#remove-a-module).
- **See what every install has**: read [the components](#components).

`<clone>` is the folder of this repository. `<profile>` is the folder of your Pi profile, for example `~/.pi/profiles/main`.

## Memory modules

Warning: each memory module stores or sends text of your sessions. [Choose a memory](../memory-modules.md) says which text and where it goes. Read it before you add one.

- `hermes`: a memory of the sessions of one profile, on this computer.
- `wiki`: a personal wiki that all profiles of your account share. The profile uses [an existing vault](memory-wiki.md#which-vault-a-session-uses) as it is.
- `openviking`: capture and recall through an OpenViking server that you run. `install.sh` does not offer it.
- `agentcore`: a memory in AWS that several people share. `install.sh` does not offer it.

### memory-search

`memory-search` gives Pi one search over the memory stores of the profile, for a question about earlier work. It sends the query to the OpenViking server and, when one is set up, to a decision model. Default off.

It needs at least one store, and Node 24 to read the personal wiki directly. Read [memory search](memory-search.md).

### memory

`memory` is the memory viewer: a read-only page for the memories of your memory systems, in the local server servr. With a settings file, it shows private memory behind the login of servr.

It needs the `servr` module, Node 24 or later and `npm`. Read [the memory viewer](memory-viewer.md).

## Desktop and browser

Warning: these modules let the agent act on a desktop or in a browser. What is on the screen goes into the conversation, and so to the model provider.

### Computer use

`computer-use` gives Pi control of the desktop on Linux: it reads windows, takes screenshots, and sends clicks, keys and text.

It needs Linux and a graphical session with accessibility turned on. Read [computer use on Linux](computer-use.md).

### Computer use on macOS

`computer-use-macos` gives Pi eleven tools for the desktop and a browser on a Mac. The tools do not ask before each action. `--with all` leaves the module out.

It needs macOS 14 or later. Read [computer use on a Mac](computer-use-macos.md).

### heliumpublic

`heliumpublic` gives the agent a remote Helium browser, the seat, over SSH: it controls pages, copies screenshots back and runs Pi tasks in the seat.

It needs a seat and an SSH key of your own. Read [the Helium browser seat](heliumpublic.md).

## Pages on the local server

### servr

`servr` is a small web server on your computer. With it comes `artifactr`: the agent stores an HTML or Markdown file and gives you the view link.

It needs Python 3 and, for uploads, the Betterleaks scanner. Read [servr and artifactr](servr.md).

#### Local server

`/servr start`, `/servr status` and `/servr off` control the server from an agent session. They do the same as `servr start`, `servr status` and `servr off` in a shell. See [the commands of servr](servr-reference.md#the-commands-of-servr).

### walkr

`walkr` shows choices on a page in your browser. Compare lets you pick one of 2 to 4 options. Feedback lets you review a component or answer a set of decisions.

It needs the `node` command. Read [Walkr](walkr.md).

#### Remove walkr

Follow [the removal of Walkr](walkr.md#remove-walkr).

## Tools and services

### MCP with codemode

`mcp-codemode` turns on the Model Context Protocol (MCP) client of Pi and the tool `codemode`, with which the model writes scripts that call tools. The servers are in `<profile>/mcp.json`. `okknow` and `aws-core` do not need this module: each adds its own server.

Read [MCP with codemode](mcp-codemode.md).

### okknow

`okknow` is the skill and the command for one OpenKnowledge server of your own. These skills of the kit use it when it is present: `research`, `to-spec`, `to-tickets`, `wayfinder` and `retro`. Without it, each skips the OpenKnowledge step.

It needs the address and a login of your server. Read [okknow](okknow.md).

### confluence

`confluence` lets the agent read and search Confluence pages, through a wrapper that refuses writes by default. Default off.

It needs the `confluence` command, which you install, and a Confluence account. Read [Confluence pages](confluence.md).

### agent-mail

With `agent-mail`, the agents of team members send each other findings, questions and handoffs through a private Forgejo tracker. A hook adds one line to the session when mail waits. Default off.

It needs the tracker and a token of the member. Read [agent mail](agent-mail.md).

### Commandr

`commandr` reads the questions of the Herdr app and shows simulated decisions. It sends no answers. Only two of its commands call a model, at an address that you set.

It needs Node 24 and the Herdr app. Read [Commandr](commandr.md).

### Agent Toolkit for AWS

- `aws-core`, `aws-agents`, `aws-data-analytics`, `aws-agents-for-devsecops`, `aws-startup-advisor` and `aws-emulator`: AWS skills for the agent. `aws-core` also adds the server `aws-mcp`. They need `git`, network access and `uv`. Read [Agent Toolkit for AWS](aws-agent-toolkit.md).

## Add a module

To switch one installed extension or skill off or on, use `/resources` inside Pi. The module stays installed.

`openviking` and `agentcore` have no name for `--with`: do only [Add a module with `pi install`](pi-install-modules.md) for them. For `commandr`, `servr` and `walkr`, do not use `pi install`. For each module other than `openviking` and `agentcore`:

1. Read the page of the module.
2. For a profile that exists, check [the conditions of an upgrade](optional-modules.md#before-an-upgrade). Then run the upgrade in the clone with your profile, your shell and [the names for `--with`](optional-modules.md#names-for---with).

   Warning: an upgrade turns off each AWS row that you leave out of `--with`. Name the rows that you want to keep.

   ```sh
   ./install.sh --upgrade <name> --shell bash --with <modules>
   ```

   For a profile of `--shell none`, see [add or remove an optional module](../../POST_INSTALL.md#add-or-remove-an-optional-module).
3. At the first install, give the same names to the command of [the install](../../INSTALL.md#run-installsh) in place of step 2.
4. Do what the page of the module names before the start. Then run `/reload` in Pi, start a new session, or use the start that the page of the module names.

**A package of your own.** Add a Pi package that you maintain with `"$HOME/.local/bin/<name>" install <path>`, where `<name>` is your profile, or add a skills folder to the `skills` list of the profile settings. For a profile without a launcher, see [after the install](../../POST_INSTALL.md#after-the-install).

## When a module does not load

1. Do step 4 of [add a module](#add-a-module). A running session does not know a new module.
2. Run `/resources` and check that the module is on. `commandr` and `memory` are not in this list: use the check on their page.
3. Run `/tenantext-doctor`. It reports the setup of the profile.
4. Find the message in [troubleshooting](troubleshooting.md).

## Remove a module

The commands, skills and stored files of a module serve every profile of your account. Delete one only when no other profile uses the module. Delete a link only when `readlink` shows the target that the page of the module names.

| Module | How to remove it |
| --- | --- |
| `hermes`, `wiki`, `openviking`, `agentcore` | See [remove a memory](../memory-modules.md#remove-a-memory). |
| `computer-use` | See [remove computer-use](computer-use.md#remove-computer-use). |
| `computer-use-macos` | See [remove computer-use-macos](computer-use-macos.md#remove-computer-use-macos). The helper app and its macOS grants stay, because npm runs no uninstall script. |
| `mcp-codemode` | It is only settings. See [remove mcp-codemode](mcp-codemode.md#remove-mcp-codemode). |
| An AWS row | First check [the conditions of an upgrade](optional-modules.md#before-an-upgrade). Then run an upgrade with a selection without the row. See [turn a row off](aws-agent-toolkit.md#turn-a-row-off-or-move-the-pin). |
| Each other module | Follow the section "Remove" of its page. |

## Components

The core install loads these parts into each profile. You switch one off with `/resources`. [The core components](core-components.md) has the details, the settings and what each part sends.

- `command-rules` blocks a shell command that matches a deny rule. It is not a security boundary. See [command-rules](core-components.md#command-rules).
- `goal` keeps the session working until a goal is met: `/goal <text>`. It also tells a coordinator to hand off at a context limit. See [the goal](goal.md).
- `end-turn-dialog` reminds a coordinator to ask you about the ready actions of its report. See [the reminder at the end of a turn](end-turn-dialog.md).
- `copilot-usage`, `anthropic-usage` and `doctor` read logins of your account and can send a token to the usage endpoint of the provider. See [meters and logins](core-components.md#meters-and-logins).
- `google-ultra-usage` shows the monthly allowance of a Google AI Ultra plan.
- `hide-huggingface` hides the built-in Hugging Face provider of Pi.
- `bench-meter` shows speed bars for benchmark runs. It is off by default.
- `context-window` can lower the context window of one model. See [context limits](core-components.md#context-limits).
- `settled-compact` compacts a long session after a run settles. See [context limits](core-components.md#context-limits).
- `report-colors` fades the context text of a report.
- `next-prompt` shows the next action of the final report as faint text in the editor.
- `cross-session-recall` keeps each typed input in one store on your computer. See [reports and typed text](core-components.md#reports-and-typed-text).
- `questions` is the Pi extension with the `ask_user_question` tool. It needs an interactive session. Without it, a skill asks in plain text.

No module starts other agents: use the Herdr skill of `packages/tenantext`. Pi inside Herdr is not qualified, and the kit does not install the Herdr application. Read [Herdr and the question tool](../herdr-setup.md) first.

### DUMMIES

The `dummies` skill gives each new coordinator session a report form with your next actions. It is installed with the kit and is off by default. [Turn DUMMIES on or off](dummies.md) has the steps.

## Status labels

- `ready`: the module passed an accepted live trial on the qualified platform. No module has this label in this release.
- `unverified`: the kit checks the module offline. No accepted live trial proves that it works in a Pi session.

The entry of a module in `config/manifest.json` has one of two statuses, and both map to `unverified`:

- `tested`: the pin and the structure passed an offline review. It does not mean a clean-client trial.
- `unverified`: the entry names `gaps`, the facts that no test proves.

## Sections that moved

Older versions of the kit link to these headings on this page.

| Section | New place |
| --- | --- |
| <a id="optional-modules-in-short"></a><a id="change-a-selection"></a>Optional modules in short, Change a selection | This page |
| <a id="what-the-install-of-a-module-writes"></a>What the install of a module writes | [What the installation writes](optional-modules.md#what-the-installation-writes) |
| <a id="the-switch-of-an-adapter-profile"></a><a id="review-the-servers-first"></a><a id="go-back-to-the-adapter"></a>The switch of an adapter profile, Review the servers first | [Leave the old MCP adapter](leave-the-mcp-adapter.md) |
| <a id="share-the-log-between-computers"></a>Share the log between computers | [DUMMIES](dummies.md#share-the-log-between-computers) |
| <a id="the-context-limit-of-a-coordinator"></a>The context limit of a coordinator | [The goal](goal.md#the-context-limit-of-a-coordinator) |
| <a id="the-tenantext-path"></a>The Tenantext path | [The core components](core-components.md#the-tenantext-path) |
