# Memory chain

This package searches your memories of earlier work: OpenViking, your personal LLM Wiki and Hermes, in one search. It is the kit module `memory-search`, which is off by default. This page is for a user who installs the search and looks for an old session or a note.

## Install

You need Node 24 and at least one of these memories. [What you need](../../docs/guides/memory-search.md#what-you-need) has the details.

Warning: an upgrade turns off each AWS row that you leave out of `--with`. Read [the conditions of an upgrade](../../docs/guides/optional-modules.md#before-an-upgrade) first.

Run this from the root of the clone. Replace `<name>` with your profile, `bash` with your shell, and `<your other modules>` with the modules and AWS rows that you use now:

```sh
./install.sh --upgrade <name> --shell bash --with memory-search,<your other modules>
```

Then run `/reload` in Pi, or start a new session. Keep the clone in its place: Pi loads the package from there. To try the tool in one session, without an install and without its skill, start `pi -e <clone>/packages/memory-chain/index.ts`.

## The on-demand search

**In Pi**, ask a question about your earlier work, for example "What did I decide about log retention?". The model calls the tool `memory_find` and answers from what it finds. When it does not, write "search the memory first" into your question. You cannot start the tool yourself.

**In a shell**, start the search yourself. First read [what leaves the computer](#what-leaves-the-computer). Replace the path with that of your clone, and `<name>` with your profile:

```sh
node /abs/path/of/the/clone/packages/memory-chain/scripts/search.mjs --pi-agent-dir ~/.pi/profiles/<name> -- 'what did I decide about log retention'
```

`--pi-agent-dir` names the profile with your Hermes memory. Without it, the command looks into the folder in `PI_CODING_AGENT_DIR`, then [the key `agentDir`](#the-switch), then `~/.pi/agent`. The question stands between single quotes. Write each single quote in it as `'\''`.

The result has up to 4 excerpts and up to 6 pointers. A pointer names a hit without its text. A line `Not available` names the memories that did not answer: then a missing hit does not mean that nothing is known. The search finds what these memories kept of a session, not the whole conversation. To find a prompt that you typed in Pi, use [`/recall`](../tenantext/docs/cross-session-recall.md).

[Search reference](docs/search-reference.md) has the memories that it reads, the options, the result and the limits.

## What leaves the computer

- **Your question goes to an OpenViking server**, which can be another computer. In Pi, this needs the OpenViking module. The shell command always asks the server of [your OpenViking settings](docs/search-reference.md#the-memories), with its key, else `http://127.0.0.1:1933`.
- **Your question and up to 200 characters of each hit, which can be a whole short note, go to a decision model**, only when [a key for it](docs/search-reference.md#the-key) exists. The search itself connects only to an address of this computer. If you set up a forward from that address to another computer, the text goes there, in plain HTTP. The hits have no field for their address, but a title or an excerpt can name one.
- **The result goes to the model of your session**, as each tool result. A search that you start in a shell of your own prints it only there.
- **In Pi, your question can go to the embedding server of the wiki**, but only when your personal wiki cannot be read and the search uses `wiki_recall` in its place.
- **[The measuring mode](#the-switch) sends your prompts.** It is off until you turn it on.

Files of the wiki and of Hermes are read on this computer. The search changes no memory text and keeps no copy of your question. The measuring mode keeps a line of numbers for each prompt. In Pi, Hermes counts its hits.

## The decider ranker

A decision model (the decider) is a small model that puts the hits in order. It is optional: without it, the result has the first 3 hits and says so. [The decision model](docs/search-reference.md#the-decision-model) has its address, its key and its limits.

## The switch

The package can also measure an automatic search before each prompt. It adds nothing to the prompt. This measuring mode, the shadow run, is off until you write `{ "mode": "shadow" }` into `~/.config/tenant-pi/memory-chain/settings.json`.

Warning: with the mode on, your prompts go to your OpenViking server. With a key, the last 2,000 characters of each one go to the decision model too. [The shadow run](docs/shadow-run.md) says what it reads, sends and keeps.

The same file can hold the key `agentDir`, the profile for the shell command. It works with the mode `off` too:

```json
{ "mode": "off", "agentDir": "~/.pi/profiles/<profile>" }
```

## More commands

These commands of the package are separate from the search. None of them runs by itself.

### The usage ledger

[The usage ledger](docs/usage-ledger.md) shows how many tokens each memory system and agent program used on a day.

### The extraction alarm

[The extraction alarm](docs/extraction-alarm.md) checks each hour that OpenViking still makes memories from your sessions. That page has the setup of its timer, the causes of an alarm, and how to stop it.

### The gate trial

[The gate trial](docs/shadow-run.md#the-gate-trial) measures whether the decision model can tell which prompts need a search. [Its report](docs/shadow-commands.md#the-report-of-the-gate-trial) shows the numbers.

### The replay

[The replay](docs/shadow-commands.md#the-replay) shows for sample prompts what the automatic search would give.

## Remove it

See [remove memory-search](../../docs/guides/memory-search.md#remove-memory-search). Your memories stay. [Maintain the memory chain](docs/maintenance.md) is for a person who changes the code.
