# The memory viewer

The memory viewer is a web page that shows the memories of several agent memory systems in one place. It is the kit module `memory`. This page is for a user who installs it and connects a memory system. The viewer only reads, with [one exception](#read-only).

servr, the local server of the kit, shows the viewer at `/memory/`.

## Install

You need Node 24 or later, and `npm` when a dependency is missing.

Warning: an upgrade turns off each AWS row that you leave out of `--with`. Read [the conditions of an upgrade](../../docs/guides/optional-modules.md#before-an-upgrade) first.

Run this from the root of the clone. Replace `<name>` with your profile, `bash` with your shell, and `<your other modules>` with the modules and AWS rows that you use now:

```sh
./install.sh --upgrade <name> --shell bash --with servr,memory,<your other modules>
```

Then follow [the guide of the memory viewer](../../docs/guides/memory-viewer.md#use-the-memory-viewer) to the first start of servr. Without a settings file, the page shows invented sample data and says so. It then asks no memory system.

## Connect a memory system

Do [Add a source](docs/add-a-source.md). A source is one connection to one memory system.

| System | Type in the settings file | One entry of the page is |
| --- | --- | --- |
| [OpenViking](docs/sources/openviking.md) | `openviking` | One memory file |
| [okknow (OpenKnowledge)](docs/sources/okknow.md) | `okknow` | One page of the knowledge base |
| [LLM Wiki](docs/sources/llm-wiki.md) | `llmwiki` | One page of the wiki |
| [Hermes](docs/sources/hermes-memory.md) | `hermes` | One row of the database, or one entry of a memory file |
| [AgentCore Memory](docs/sources/agentcore.md) | `agentcore` | One memory record |

[When a source shows an error](docs/add-a-source.md#when-a-source-shows-an-error) explains the messages.

## What leaves the computer

- **Your search text** goes to the server of each source that you search. That can be another computer, or AWS. A source of local files gets it only on this computer.
- **The login of a source** goes only to the server of that source.
- **Your memories** go only to the browser in which you open the page. An approved or rejected record moves inside AWS.
- **The log of servr** has the path of each request, [without your search text](../../docs/guides/privacy-memory.md#memory).

## Read-only

The viewer sends no call that writes, changes or deletes a memory, and it opens files and databases for reading only. The unit tests check the code for this rule.

The owner approved one exception: in an AgentCore source with the setting `review`, you can approve or reject a proposed record. That moves the record. See [the review](docs/sources/agentcore.md#review).

## How the module runs

`servr start` starts the viewer as a child process, and `servr off` stops it.

- The viewer listens only on `127.0.0.1`, on a free port. It has no login of its own: it answers only servr, by [a secret that no browser gets](../servr/docs/web-app.md#the-memory-section).

Warning: with a settings file, the page shows private memory. It is behind [the login of servr](../../docs/guides/servr-reference.md#the-login-of-servr) or its local token for commands. On Linux, servr also accepts only a connection of your own user. Keep servr on `127.0.0.1`.

[The Memory section of servr](../servr/docs/web-app.md#the-memory-section) says which requests servr passes on. [Maintain the memory viewer](docs/maintenance.md) is for a person who changes the code.
