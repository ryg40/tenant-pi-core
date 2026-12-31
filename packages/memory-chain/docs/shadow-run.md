# The shadow run

The shadow run is a memory search before each prompt that only measures. It shows what an automatic search would find, and writes one line of numbers. It adds nothing to the prompt, and the prompt does not wait for it. The normal recall of your memory modules stays as it is. For a search of your own, use [the on-demand search](../README.md#the-on-demand-search).

## Turn it on or off

Warning: with the shadow run on, each prompt that counts goes to your OpenViking server, by default `http://127.0.0.1:1933`, also when the OpenViking module is off. With [a key](search-reference.md#the-key), its last 2,000 characters also go to the decision model, which can be on another computer when its address forwards there.

Write this into `~/.config/tenant-pi/memory-chain/settings.json`. When `XDG_CONFIG_HOME` is set, it replaces `~/.config`:

```json
{ "mode": "shadow" }
```

`off`, no file, a file with a mistake or another value turns it off. It then reads no memory and writes nothing. Pi reads the file at each prompt, so you need no new start.

## Which prompts count

- A prompt that you type, not a message of a program.
- Not in a session that another agent started for a task (`OPENVIKING_RECALL_COMPRESS=off`).
- Not a prompt that the OpenViking settings leave out: `bypassSession`, `bypassSessionPatterns`, `recallQueryFilters` or `minQueryLength`. In Pi, `bypassSessionPatterns` looks only at the folder, not at the session ID.

## The memories and their scope

The result has only memories of the current project, and the global facts that you approve.

| Memory | What can appear in the result |
| --- | --- |
| OpenViking | The memories of the peer of this project, from its Git remote or its root folder, and of the older peer of the same folder. A memory of another peer never counts. When a peer is set for the whole account (`OPENVIKING_PEER_ID`, `actor_peer_id` or `peerId`), the run asks nothing. When the server refuses the limit to one peer, the run does not ask without it |
| Hermes, project | `projects-memory/<project>/MEMORY.md` of the profile. `<project>` is the name of the root folder of the repository. Two repositories with the same folder name share this file, so give them different names to keep them apart |
| Project wiki | `.llm-wiki/`, else `.wiki/`, in the root folder of the project. Never `~/.llm-wiki`, and no symbolic link |
| Hermes, global | Only the facts that you approve |
| OpenKnowledge | Nothing. The run does not ask it, because it has no limit to the project |

With one approved Hermes fact, the run reads the whole global `MEMORY.md`. Hits of OpenViking that are not allowed arrive and count in `steps`, then the run drops them.

A file over 128 KB is left out. For the wiki, the result says so only when no other page gives a hit.

**Approve a global fact.** Write its ID into `approved-facts.json` in the folder of the settings file. No file means no fact. The ID of an OpenViking fact outside a peer is its address. The ID of a Hermes fact is `hermes-global:` and the first 16 characters of the SHA-256 of its text without spaces at the ends:

```json
{ "facts": ["viking://user/<user>/memories/<path>.md", "hermes-global:<16 hex>"] }
```

## Time and result

The run has 2 seconds from the arrival of the prompt. It drops a later answer.

| Result (`kind`) | Meaning |
| --- | --- |
| `full` | Up to 4 excerpts, and each memory answered. OpenKnowledge does not count here |
| `partial` | Up to 4 excerpts, but a memory was late, failed or was left out by a rule. Or no hit is allowed, one memory answered, and another was late or failed: the text only names those left out |
| `links` | Hits without an order, so only their addresses |
| `timeout` | No memory answered, and at least one was late or failed. The text is only `memory search timed out` |
| `empty` | Each memory answered or was left out by a rule, and no hit is allowed. There is no text |

The text that a prompt would get has at most 3,000 characters, with its sources and a line that names the memories that were left out. The run throws it away.

## What it keeps

The run adds one JSON line for each prompt to `~/.local/state/tenant-pi/memory-chain/shadow-<UTC date>.jsonl`, or below `XDG_STATE_HOME`. The folder has mode 0700 and the files 0600. Nothing deletes these files.

A line never holds a prompt, a memory, a source address, a hash or a key. It holds:

| Field | Content |
| --- | --- |
| `at`, `harness`, `kind` | The time, the agent program, the result |
| `session` | The ID of the session, when it has at most 128 letters, digits, `.`, `_` and `-` |
| `totalMs`, `storeDeadlineMs`, `steps` | The times, and the state and number of hits of each memory |
| `omitted` | The memories that were left out, with the reason |
| `chars`, `selected` | The length of the text, and the number, score and length of each hit |
| `gate` | The answer of [the gate trial](#the-gate-trial) |

## The gate trial

The gate trial measures whether the decision model can tell from the prompt alone that a memory search is useful. It starts and stops no search. It runs with each prompt that gets a line.

It asks: "Must an agent search the owner's memory of earlier work, decisions, preferences, hosts, projects and tools before it answers this prompt? Say no when general knowledge, a calculation, new code or the files of the working folder answer it."

- **What goes out.** The prompt without the privacy placeholders of OpenViking, cut to its last 2,000 characters, this question, and the key. They go to [the address of the decision model](search-reference.md#the-decision-model). Without a key, nothing goes out.
- **What comes back.** `gate` holds `p`, the probability of yes, and `ms`, the time. Without an answer, it holds `fallback` with [the reason](search-reference.md#the-decision-model). `no query` stands for a prompt with no text after the placeholders are gone.
- **Time.** At most 0.7 seconds, beside the search.
- **One question at a time.** In Pi, a search of `memory_find` at the same moment gets the reason `busy` and has no order, and the other way round.

[The report of the gate trial](shadow-commands.md#the-report-of-the-gate-trial) counts the answers.
