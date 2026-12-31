# Search reference

This page has the facts of [the on-demand search](../README.md#the-on-demand-search). The tool is `memory_find` in Pi. The command is `scripts/search.mjs`.

## The memories

The search reads all memories of the user, also those of other projects. [The shadow run](shadow-run.md#the-memories-and-their-scope) shows only those of the current project.

| Memory | The tool in Pi | The command |
| --- | --- | --- |
| OpenViking | The tool `openviking_find`, for up to 8 memories | A request to the server below, for all peers of the user. Resources and skills are left out |
| Personal wiki, `~/.llm-wiki/wiki/` | [Its own reader](#the-reader-of-the-personal-wiki) | The same reader. `--no-personal-wiki` leaves the wiki out |
| Hermes | The tool `memory_search`, for up to 8 memories | `pi-hermes-memory/MEMORY.md` and each `projects-memory/<project>/MEMORY.md` of the profile (`hermes-facts`), and the table `memories` in `pi-hermes-memory/sessions.db` (`hermes-db`) |

- **In Pi**, `openviking_find` and `memory_search` keep their own settings. When one is off or blocked, for example by a permission extension, its memory is `unavailable`. `memory_search` counts its hits.
- **The command** writes no counter and no file beside `sessions.db`. When Hermes left an unusual set of helper files there, the database is `not available`. A missing file or folder is `not available` too, and no error.
- **The profile of the command** is the first of these: `--pi-agent-dir`, `PI_CODING_AGENT_DIR`, the key `agentDir` of [the switch file](../README.md#the-switch), `~/.pi/agent`.
- **The OpenViking server of the command** is the one in [the variables and files of OpenViking](../../../docs/guides/memory-reference.md#openviking), else `http://127.0.0.1:1933`. It gets the key and the headers of these settings, also when the OpenViking module of Pi is off.
  In `tenant-pi-core`, the settings for Pi count.

### The reader of the personal wiki

- It lists up to 10,000 Markdown pages, down to four folder levels below `wiki/`, and gives up to 8 hits. It counts how many of the first 32 different words of the question a page has.
- It leaves out a page over 128 KB, a hidden file and a symbolic link. The folder `~/.llm-wiki/wiki` itself can be a link.
- It leaves out a page with an unusual character in the name of its file or folder, for example a line break, an invisible character or a special space. Pi could then open another file.
- In Pi, it stops with new pages after 3 seconds. The result then names `wiki` in `partial`, as for a page that it cannot read.
- Only when Pi cannot use the folder at all, or runs on an older Node than 24, the tool asks `wiki_recall` for 5 hits. That tool can also search the wiki of the project, and can send the question to the embedding server of the wiki. No hit, a partial read or a page that is left out never starts it.

## The command

```sh
node /abs/path/of/the/clone/packages/memory-chain/scripts/search.mjs [--json] [--no-personal-wiki] [--pi-agent-dir <dir> | --pi-agent-dir=<dir>] -- '<query>'
```

Replace the path with that of your clone. The command works from each folder, but the package must stay in the clone. The options stand before `--`. `<query>` is one word of the shell in single quotes, and a single quote in it is `'\''`.

| Option | Effect |
| --- | --- |
| `--json` | Prints JSON with the same fields, and with times and counts (`stats`) |
| `--no-personal-wiki` | Leaves the personal wiki out |
| `--pi-agent-dir <dir>` | The folder of the Pi profile. For a folder that starts with `--`, use the form with `=` |

The command ends with 0, also when a memory or the decision model does not answer. It ends with 2 for a wrong call. The error text does not repeat what you typed.

## The result

| Part | The tool in Pi | The command |
| --- | --- | --- |
| Size | JSON with at most 3,000 characters | At most 1,600 characters. With `--json`, the frame and `stats` come on top |
| Excerpts, the best hits | At most 4, with up to 300 characters each | The same |
| Pointers, the next hits without text | At most 6 | The same |
| Memories that did not answer | `unavailable` | The line `Not available` |
| Memories with a part of their hits | `partial` | None |
| No order by the decision model | `fallback: true` | The line `Ranking fell back (<reason>)` |
| What the model does next: answer, read a pointer, or search one more time with other words | `next` | None |

- When the result is too long, the tool drops pointers first, then shortens the excerpts. The command does it the other way round. Then the last excerpts go.
- An ID is never cut. A hit with an ID over 300 characters is left out in Pi. The command prints `(id too long)`, or `null` with `--json`. A title has at most 120 characters.
- The IDs of the command are a `viking://` address, a path `~/.llm-wiki/wiki/<page>.md`, `hermes:<file>#<n>` or `hermes-db:memories.id=<n>`. In Pi, a wiki hit of `wiki_recall` has the ID `wiki:<page id>`.
- Two hits with the same text count one time in the command.

## Times

| Limit | The tool in Pi | The command |
| --- | --- | --- |
| Wait for the memories | 15 seconds for each | 6 seconds for all |
| Wait for the decision model | 0.9 seconds | 0.9 seconds |

A search ends as soon as all have answered. The search in Pi stops when you stop the turn.

## The decision model

The search asks one question over all hits, up to 32. The decision model gives each hit a probability. The hits with 0.10 or more stay, at least the best 2 and at most 4. The pointers follow in the same order.

- **Address.** `http://127.0.0.1:9301`. The search accepts only an address of this computer, uses no proxy setting, and follows no redirect.
- **What it gets.** The key, the question and up to 200 characters of each hit: title and text, or for Hermes the text alone. A short hit fits in full. The search removes the privacy placeholders of OpenViking first. It sends no ID field.
- **Time.** Up to two tries of 150 milliseconds to see whether it runs, the second only after a timeout. Then 600 milliseconds for the answer. Each process asks one question at a time.
- **Without an answer**, the result has the first 3 hits, one of each memory in turn. The command gives the reason:

| Reason | Meaning |
| --- | --- |
| `no key` | No key was found |
| `decider down`, `decider slow` | It does not run, or did not answer in time |
| `busy` | The same process asked another question at this time |
| `decider http <status>`, `bad answer`, `decider error` | It answered with an error, or with something else |
| `not loopback` | The address is not on this computer |
| `decider late` | The answer came after the end of the search |

### The key

The search looks for a key in this order, for each question. Without a key, it sends the decision model nothing.

1. The file `~/.config/owner-popup/decider.key`. It wins over an old variable of the session. When `XDG_CONFIG_HOME` is an absolute path, it replaces `~/.config`.
2. The variable `DECISION_API_KEY` of the program that runs the search. For Pi, export it in the shell that starts Pi.

The file holds one line of printable ASCII characters, not empty, at most 4,096 bytes with the line end. Spaces around the key do not count. The file and its folder must belong to your user, and neither can be a symbolic link. The file is a regular file to which no other user has access, for example with mode 0600. No other user can write into the folder.

When a rule is broken, the search writes one short reason to the error output, without the key, and takes the variable. It repeats the reason only after a change. A missing file gives no message. On Linux without a usable `/proc/self/fd`, the file counts as missing, also a good one.

To change the key, write a new file with mode 0600 in the same folder and rename it to `decider.key`. The next question uses it. An edit in place can be read half-written.

On macOS, a program of your own user could exchange the folder and put it back during the check. The rules for the file itself hold in this case too.

## Limits

- The reader of the wiki does not protect against a program of your own user that replaces a file or a folder after its check.
- A program that starts to write into `sessions.db` during a search can give the command wrong rows or an error.
- In Pi, the search reads the first 6,000 characters of the answer of each tool. `partial` names a memory with a longer answer.
- An older Pi whose tools cannot call other tools gives a short text that says so.
