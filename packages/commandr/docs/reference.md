# Commandr reference

This page has the settings, exit codes, files and exact rules of Commandr. [The evaluation guide](../EVALUATION.md) has the settings of the judge, the head start model and the recorder.

## Variables

| Variable | Effect |
| --- | --- |
| `COMMANDR_NODE` | Selects the Node 24 executable when `node` on `PATH` is not Node 24. Without it, Commandr uses the newest Node 24 that it finds in nvm, fnm, Volta, asdf and Homebrew. |
| `COMMANDR_REQUESTS_ROOT` | Changes the local input folder. The default is `~/.local/state/herdr-app/chat-requests/`. |
| `COMMANDR_STATE_ROOT` | Changes the store folder. The default is `~/.local/state/commandr/`. It must be an absolute path apart from the input folder, and no link. Use a separate folder for each machine that runs the core. |
| `COMMANDR_MACHINE` | Names this machine. The default is the first part of its system name. |
| `COMMANDR_MACHINES` | Lists other machine names, separated by commas. It replaces `machines` in `settings.json`. |
| `COMMANDR_DRY_SPACES` | `joined` simulates a decision. `off` clears the simulated decision on each open question during the next pass. Neither setting enables answers. |
| `COMMANDR_CODE_LINE` | `veto` uses the standard rules. `local` also requires a local action verb in the recommended label. |

Set a variable with `export <name>=<value>` in the shell in which you then run `commandr`, or put it in front of one command. `export` counts only for this shell and what it starts. To keep the value, put the line into the start file of your shell, and check that the shells of your agents get it too. Without the value, a command uses the default name or store. A user service does not read your shell: run `systemctl --user edit <service>` and write it there, for example:

```ini
[Service]
Environment=COMMANDR_MACHINE=host1
```

A `PATH` there replaces that of the service file: write the folder of each missing program (`node`, `python3`), then the value in the service file.

Each command that uses the store refuses a folder that breaks the rule above; `queue` and `status` show the damage. `heavy` and `fleet` only read the store, but they too refuse one that is there and that they cannot write. `--state` and `COMMANDR_RECORD_ROOT` name a place that does not depend on it; `watch --state` still uses the `watch` settings of the store.

## settings.json

You write the optional file `settings.json` in the store, by default `~/.local/state/commandr/settings.json`. Commandr only reads it. If the folder is not there yet, make it with mode `0700`. The file is one JSON object with one key for each part:

```json
{"machines": ["host1"], "tell": {"space": "space-key-1", "machine": "local"}, "heavy": {"limit": 900}}
```

`commandr doctor` checks it. `machines` names the other machines that a pass reads. `tell` is in [requests to Commandr](requests.md#set-the-space-of-commandr).

### Settings of watch and fleet

All are optional. These are the defaults, except for the first three and the names:

```json
{"watch": {
  "machines": ["host1", "laptop1"], "mayBeOff": ["laptop1"], "accounts": ["claude1", "openai-codex"],
  "names": {"claude1": "first account", "host1": "server"},
  "quotaFolder": "~/.cache/claude-pi-footer",
  "size": 290000, "sizeStep": 40000, "unreadable": 3, "noCoordinator": 3, "question": 10, "still": 25,
  "noSize": 15, "noDisk": 20, "quotaAge": 60, "paceOver": 60, "diskGB": 20
}}
```

- `machines` are the names of the other machines in `hc machine ls`. It is not the `machines` list of a pass, because a pass copies the question text of its machines into the store. A machine in `mayBeOff` gives no event when it does not answer.
- `accounts` must have a reading: `fleet` shows one without a file as unknown. It also shows other accounts with a file.
- `names` gives a display name to an account, a machine or a space key.
- `quotaAge` and `paceOver` are minutes, for [the quota readings](#quota-readings-and-their-pace). [The events of watch](watch.md#the-events-of-watch) explain the other numbers.

### Settings of heavy

All are optional. These are the defaults, in seconds:

```json
{"heavy": {"lock": "~/.cache/heavy-jobs/heavy.lock", "limit": 600, "maxLimit": 3600}}
```

The lock file must not be a symbolic link or lie in the store. With a setting that it cannot use, the command starts nothing. `scripts/worktree_check.py` always takes the default lock file: when you change `lock`, the check and `commandr heavy` can run at the same time.

### Settings of copy

[Make the first copy](copy.md#make-the-first-copy) has an example. `machine`, `folders` and `to` have no default. The others have `keep` 7, `freeGB` 20 and no `exclude`.

- `machine` is the SSH name of the other machine.
- `folders` gives each folder a short name. The copy has it under `data/<name>/`. `~/` is the home folder on the other machine.
- `to` must be new, empty or a target of this command, and the folder above it must exist. The command refuses a link, a repository, the root, your home folder, a folder above it, and any other folder with something in it. A target that became one of these later is refused too. Do not name a folder that a repository would commit. Use a disk of this computer, because a network disk may not support the lock.
- `exclude` holds `rsync` patterns, for each folder.
- `freeGB` is the free space that must stay on the disk of the target. The command stops below this limit. It looks before the copy, each second while `rsync` runs, after each folder and before the copy gets its name. Between two looks more can be used, so the space is not reserved.

A target belongs to one `machine` and one `folders`, with the names and the paths. When you change one of them, `run` changes nothing, `status` is not `good`, and both ask for a new target. The copies in the old target stay, and `restore` still reads them by their path. You can change `keep`, `exclude` and `freeGB` at any time.

## Exit codes

Each command gives 0 for success, 1 for an error and 2 for bad input. An error is also a failed check of `doctor`, a pass that wrote nothing, and a machine that did not confirm an order. These commands have more:

| Command | Codes |
| --- | --- |
| `tell`, `order-space` | 1 for not sent, 2 also for missing settings, 3 for "not sure" |
| `watch` | 0 for an event, 124 when the time is over |
| `fleet wait-size`, `fleet wait-quota` | 0 when the limit was reached, 124 when the time is over, 3 when no such pane or space exists, 4 without a reading, 5 when a new quota window began |
| `heavy run` | The code of the command, 124 at the limit, 126 or 127 when the command cannot start, 128 plus the signal number after a signal |
| `copy run` | 1 also when only a step after the copy failed, such as the removal of an old one, 2 also for a setting or a target that it refuses |
| `copy status` | 0 only for the state `good` |
| `export run` | 2 also when [something stops it](export.md#when-an-export-stops) |

## What a pass reads

The input folder holds files `req_<32 hex digits>.json`. Commandr reads those with `v: 1` and `type: "request.open"` and never changes them. A dialog can contain several questions, a permission card one.

By default a pass reads only this machine. For each configured remote machine it runs the read-only Node reader through `hc exec`. A failed read leaves the last known questions in the store. The space names come from `hc get`; if that fails, the space stays unknown.

The simulation treats spaces as joined for classification only. `pass` has no judge, so a question that needs one stays with you.

### When a pass refuses the store

In these cases a pass writes nothing and gives exit code 1:

- The store folder, `questions/`, `journal.jsonl`, `staged.json`, `pass.lock` or `pass.lock.takeover` is a symbolic link or has the wrong file type.
- `journal.jsonl` is a hard link at the start of the pass: the file has a second name.
- The store overlaps the input folder.
- A newer Commandr wrote the store, or a file of the store cannot be read or the questions cannot be listed, so [the format](#versions-of-a-store) is not known.

Warning: Do not make hard-link backups of the store during a pass. A link made after the journal check can share the next append and permission change.

A symbolic link at `machines.json` or at a question file does not stop a pass: the pass replaces the link when it writes that file, and the target does not change. Commandr reads through a link at these files and at `settings.json`.

## The store

The store is `~/.local/state/commandr/` by default. Commandr creates directories with mode `0700` and files with mode `0600`. It does not change permissions on existing directories.

| Path in the store | Contents | Version and time |
| --- | --- | --- |
| `questions/<id>.json` | One question, identified by machine, session, call, question index and record ID, with text, options, state, `unread` and `wouldAnswer`. | `v: 2`, `askedAt`, `firstSeen`, `lastSeen`. A decision has `wouldAnswer.at`. |
| `machines.json` | A map of machine names to read results, file counts and errors. | `lastTry` and, after a successful read, `lastSeen`. No version field. |
| `journal.jsonl` | One JSON object per line: new questions, state and decision changes, errors, and the begin (`pass-start`) and the end (`pass`) of each pass. | `at` per event. No version field. |
| `staged.json` | The writes that a pass has not finished. The next pass finishes them. | `v: 2` |
| `pass.lock`, `pass.lock.takeover` | Temporary locks for a pass and recovery of an old lock. | Process ID only. |
| `watch.json` | The state of [`watch`](watch.md): the last look at each pane (address, space key, name, role, status), the sizes, the quota readings and since when something is so. No question text. | `v: 1`, and a time with its date for each entry |
| `watch.json.lock`, `export.lock` | The lock files of `watch` and `export run`. They are empty and stay. | None |
| `export/` | The six files of [`export run`](export-files.md). | `v: 1`, `run` and `written_at` |
| `deliverables.jsonl`, `digest.jsonl` | The records of [`done` and `digest add`](export.md#records-in-your-words), in the words of their writer. | `v: 1` and `at` per line |
| `requests.json` | The texts of [`tell` and `order-space`](requests.md) with their state, and the answers of Commandr. A row leaves the file at the next write after 30 days. A damaged row stops each command that reads the file. | `v: 1`, `written_at`, and `at`, `state_at` and `ended` for each row. `ended` is null when the send has no known end. |
| `requests.json.lock`, `requests.json.send` | Temporary locks for a change of `requests.json` and for one send, also with `.takeover`. | Process ID only. |
| `headstart.jsonl` | The answers of the head start model, with no question text. Only `headstart` writes it. | `at` per line. No version field. |
| `dryrun/` | The store of `dryrun`: the files of this table, so also question text, and [its own](../EVALUATION.md#files-of-the-dry-run). | As in this table |
| `record/` | The store of [the recorder](../EVALUATION.md#recorder), with question text and your answers. | Times per row. No version field. |
| `goals/` | The goal records of the module `goal` and the `herdr` skill, here when `XDG_STATE_HOME` is not set. No Commandr command reads or changes them. | Not part of this contract. |

A question can be `open`, `closed` or `lost`. When a record disappears after a successful read, its open questions become `lost`. A damaged input record keeps the stored question open but prevents a simulated choice. Damaged store records can get the suffix `.bad`, also with a number, and temporary files `.tmp.<pid>` or `.new.<pid>`.

### Versions of a store

A new version reads the stores of an older one. A record with no field `v` has the format 1. The highest format is 2 for a question and `staged.json`, and 1 for each other kind of file.

When a command that writes finds a larger `v`, also in a part of `staged.json`, it stops with exit code 1 before it writes, and names the file. `queue` and `status` show it as store damage. Update Commandr on this machine, then run the command again.

A failed read of the format or a failed listing of the questions also stops the write; a recorder loop skips that pass and tries again. A running `dryrun` or `record loop` checks again before each pass and before it stores the result, `dryrun` also before it marks its end. Both exit with code 1 on a newer format.

### The file of the orders

The standing orders are not in the store. Their file is `~/.config/herdr-skill/orders.jsonl` (or under `XDG_CONFIG_HOME`), with mode `0600`. Each line holds one full state of an order:

- `id`, `at` (UTC), `text`, `scope` (`"all"` or a list of names) and `state` (`open`, `replaced` or `ended`), then also `closed_at` and `replaced_by`
- `machines` (the other machines of the order), `replaces` (the earlier orders that it replaces) and `from` (the machine that sent it)

The last line of an ID counts. An order in the `replaces` of another one with the same `from` is closed. The command only adds lines, one command at a time (`orders.jsonl.lock`). A line that it cannot read hides no other order; `list` gives its number.

## How watch and fleet count

- **No coordinator.** The time of `noCoordinator` stands still while a pane or a machine that cannot be read could hold the coordinator. A machine in `mayBeOff` counts for this only when a pane of the space was last seen there. The same holds before the output says that a `--moving` space does not exist.
- **The clock of this computer.** When it is set during a watch, the times move with it. A change between two runs is not noticed.
- **The state file** is `watch.json` in [the store](#the-store), or the file of `--state`. That file must lie outside the folders of Commandr, of its questions and of the `herdr` settings, because its lock would stop their commands. Only one watch can use it. `watch` stops, and leaves the file alone, when it holds something else or when another program changed it. `fleet` reads only `watch.json` in the store and writes nothing.

### Quota readings and their pace

The quota readings are the files that the status line of this kit writes on this machine. For Codex, that is the file of the profile that the status line shows (`PI_FOOTER_PROFILE`, else the default one). A file of another profile, or one without a profile name, is unknown. So is a reading that is older than `quotaAge` minutes or whose window has ended; its last value is shown with its age.

`USE/H` and `LASTS/H` need a present reading and the end of the window. `USE/H` also needs earlier readings, at least 3 minutes before, and covers at least `paceOver` minutes when there are enough. The count starts again with a new window, a reading that shows more left than the one before, or an end that moved by more than an hour. A wait reports a new window only when the former end has passed.

## The holder and the numbers of heavy status

Beside the lock file, a file with the suffix `.holder` names the present holder: the folder, the command with its arguments, the process ID, the start and the limit. It goes away at the end of the run. The next run replaces an empty regular file or an old record of that name. It leaves anything else there alone and starts nothing. `scripts/worktree_check.py` follows the same rule, but in that case it goes on without a record.

- The number that waits counts the other programs that `status` can see with the lock file open. A program and the one that started it count as one.
- The CPU use counts the processes of the holder that still live at the end of a sample of one second.
- On Linux, the limit and the time are "unknown" when the process started more than one second after its record: the record is then from an earlier one with the same number.
- On macOS, `status` knows only a holder that wrote its record. The CPU use and the number that waits are "unknown".

## What a copy is

- **A new copy** grows as `partial-<date>`. It gets its dated name (UTC) only when `rsync` ended without an error for each folder, the list is complete and the files are on the disk. When a run fails before that, nothing older changes. When a later step fails, the new copy is complete, and some of the oldest copies above `keep` can be gone already. The next run removes what a killed one left.
- **The list** `list.json` names each folder, file and link with its size, link target and SHA-256. A file that cannot be read makes the run fail. The counts of files and bytes come from this list: when `copy.json` tells others, the copy is unusable. The next run compares its size with the newest copy that has a usable list.
- **Files that change during the copy.** A file that its program replaces as a whole is there in its old or its new state. A log that only grows can end with a cut line. A file that is changed in place, such as a database, can be a mix of old and new. Different files can come from different moments of the run. When files go away, the folder is copied again, up to 3 times, and then the run fails.
- **Unchanged files** are hard links to the same file in the copy before, so they need almost no space. They are compared by content each time.
- **Left out or changed.** Links are copied as links. Owners, hard links, extended attributes, sockets, pipes and devices are not copied. Each folder has the mode `0700`, also after a restore. Files keep their mode, except that you can always read them and that the set-user-ID and set-group-ID bits are removed.
- **Renamed or removed** by the command are only folders whose mark has their name and the ID of this target, and never the copy that it just made. Everything else in the target stays, also an empty `partial-<date>` folder of a run that was killed at its start. You can remove that one yourself.

### The states of copy status

The states are `good`, `old` (more than 36 hours), `none` and `unknown`, with a cause. A failure after the newest copy is shown beside a state that is still `good`.

`status` compares the paths, kinds, sizes and link targets of the newest copy with its list, and whether you can read each file. Only `restore` reads the content and notices a file with other content of the same size.

A copy that is not as its list tells, or that has a time in the future, counts as unusable, and `status` looks at the one before it. It stops at the first good copy, so an older one can be damaged without a sign, and `unusable` is a lower bound.

## Tests

In `packages/commandr`, run:

- `npm test` with Node 24, also for `export`, `done` and `digest`
- `python3 -B -m unittest discover -s heavy/tests`, and the same with `watch/tests` (also for `fleet`) and `copy/tests`
