# Installed environment architecture

This map shows how a Pi profile of the kit works after the installation: which files it uses, what it shares with other profiles, and which services can get your data. You can also open it as an interactive page. It does not scan your computer, so it does not show what you installed.

[The privacy guide](guides/privacy.md) says for each component what it sends, to whom, and how to stop it. This page shows how the parts connect.

## What a profile holds and what it shares

You work with Pi in a terminal, which can be in a Herdr workspace. The start command of your profile sets `PI_CODING_AGENT_DIR` and runs `pi`. Pi then reads the settings of this profile and loads its extensions and skills. It needs no optional module.

| Place | What is there | Other profiles |
| --- | --- | --- |
| The folder of your profile | Settings, the login in `auth.json`, sessions, installed npm modules, caches, and the memory of the optional module Hermes | Each profile has its own. A new profile starts without a login, sessions, and memory |
| The clone of the kit | The code of the modules of the kit. The settings name its absolute path, so keep the clone in its place | All profiles from this clone use it |
| Your user account | The personal vault of LLM Wiki, the state of the OpenViking client, and the keyring of the system | Shared. When you change the profile, this data stays as it is |
| Your project | Your files, and `.pi/`. A wiki vault of the project is beside it, in `.llm-wiki/` or the older `.wiki/`. When you trust the project, its settings win over the settings of the profile | Shared |

A profile is not a sandbox: the tools of Pi can read, write, and run whatever your account can. A new profile can still get provider keys from the shell that starts it. [What separate profiles stop](guides/privacy.md#configuration-separation-is-not-isolation) has the rest.

## Where your data can go

- **Your model**, always. It gets the prompt, the files and tool results in the conversation, and recalled memory, also when the memory store is on your computer. A request takes one of three routes: straight to the provider of your login, to an inference server that you name, or through an optional gateway to the provider behind it.
- **The services that the core install asks by itself.** The usage meters in the footer send the tokens of your logins to [the usage addresses that are set](guides/privacy-meters.md). Pi asks `pi.dev` and your npm registry for updates, and downloads two search tools from GitHub when they are missing. [The table in the privacy guide](guides/privacy.md#what-leaves-your-computer) has these requests, a few more, and the way to switch them off.
- **A model, for [Travelr](guides/privacy-services.md#travelr).** With `servr` on `PATH`, every install sends parts of your messages and a list of your other work to it.
- **The services of a module that you install and set up.** Some send data only when the agent calls their tool. Others also send it by themselves:
  - OpenViking can send each turn of your session to its server.
  - AgentCore sends each prompt that you type to AWS, as a search for memories. It sends no turns. Its propose tool sends a text only after a person confirms it.
  - LLM Wiki sends page text and searches to an embedding service only when you name one in its settings.
  - An MCP server gets the arguments of each tool call.

## Open the interactive page

Build the page first, because Git does not hold it. In the folder of the clone, run:

```sh
python3 scripts/architecture_build.py
```

Then open the file `docs/architecture.html` in a browser. It needs no server and no network. The page has only the parts of your edition of the kit.

## Read the interactive page

Each tab is one view with a summary. The last one, **Module catalog**, lists all components of the kit, not those that you chose.

| You want to | Do this |
| --- | --- |
| Change the view | Press a tab, or its number key |
| Read about a node | Click it. The details have its summary, conditions, files, and connections, and a link to its document |
| Open a node with its context and files | Double-click it, or press `Enter` on the selected node |
| Search all views | Press `/`, type, choose with the arrow keys, and press `Enter` |
| See how two nodes are related | Press **Path** and choose both. The page marks each step that goes against an arrow |
| Move | Drag to move, scroll to zoom, and press `f` to fit the view |
| Go back | Press `Esc`. It leaves the tour, the path, the opened node, or the selection |

These words have an exact meaning there:

| Word | Meaning |
| --- | --- |
| Core | A Pi session needs it |
| Optional | You can choose it. The page does not say that you have it |
| Configured | Settings and logins are there. That does not prove a connection |
| Verified | A recorded check showed one behavior for one version. The page checks nothing live |
| Manifest status | What the repository says about a component, not its health on your computer |

- An arrow points in the direction of the call, and its label names the call. The details say what comes back. The colors tell apart interaction, loading, model requests, local writes, and calls to an optional memory or service.
- Secondary connections and dependencies have no arrow. The list of connections in the details has them. An opened node shows columns and this list, not the routes of its view.
- Paths such as `$HOME/tenant-pi` and `$HOME/.pi/profiles/main`, and the addresses, are examples, not things found on your computer.
- Links to files work while the page stays in `docs/` of the clone.

To change the page, read [Maintain the architecture page](architecture-maintenance.md).
