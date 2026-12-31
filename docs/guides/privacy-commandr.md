# What Commandr reads, sends and keeps

Commandr is an optional module. It reads the questions of your agents in the Herdr app and stores their text. It answers none. Two commands can send questions to a model address that you set. [The privacy guide](privacy.md) has the other components.

These facts hold for all commands:

- **When it runs.** No command starts by itself. Only you turn on the timers of [the daily copy](#daily-copy) and [the export](#export-done-and-digest). To switch Commandr off, turn off the timers and do not run it.
- **Other computers.** On a machine that you configure, Commandr starts a reader through `hc exec`, or uses SSH. The text of that machine then comes here.
- **What it keeps.** `<store>` is `COMMANDR_STATE_ROOT`, else `~/.local/state/commandr`. The files have mode `0600`; [the list of them](../../packages/commandr/docs/reference.md#the-store) is in the package. The text of questions and answers has no time limit: it stays until you [remove it](../../packages/commandr/docs/remove.md).

## Pass, queue, status and doctor

- **Reads:** `pass` reads the question files of the Herdr app in `~/.local/state/herdr-app/chat-requests/`, with the text of questions, options and permissions, also on each other machine that you configured. It runs `hc get` for the space of a pane. It reads no login.
- **Sends:** nothing to a model, and no answer. `queue`, `status` and `doctor` send nothing.
- **Keeps:** only `pass` writes: the text of questions, options, permission details and simulated decisions in `<store>`.

## Dryrun and headstart

Warning: give an address only to a model that may read your questions. The rules keep back a question that holds the form of a key, but they cannot know each secret.

- **Reads:** `dryrun` reads the question files on this machine and on those in `COMMANDR_MACHINES` or in the `settings.json` of its own folder (`--state`).
- **Sends:**
  - `dryrun`, for each question that its rules do not decide: the header, the question, the options with their descriptions and its policy text to the server of `GLIDE_BASE_URL`, with the key of `GLIDE_API_KEY`. Without an address or a key, nothing.
  - `headstart`: the question, the recommended option and its description to the address of `COMMANDR_HEADSTART_URL`, with `GLIDE_API_KEY` when it is set. Without an address, nothing.
- **Keeps:** in `<store>/dryrun/`, or the folder of `--state`: the text of questions, options and permission details, simulated decisions, and one line before each request and one after its reply, without question text and key. `headstart.jsonl` holds scores and question IDs.

## Dryrun report and record

- **Reads:** `dryrun-report`, `record pass` and `record loop` read the session files of Claude Code and Pi, for the dialogs with your answers. `dryrun-report` does this on each machine that the log of the dry run names, `record` on this machine or on those of `--on`. The folders are `~/.claude/projects`, `~/.local/state/claude-accounts/*/projects`, `~/.pi/agent/sessions` and `~/.pi/profiles/*/sessions`.
- **Sends:** nothing to a model.
- **Keeps:** `record` writes the text of questions, options, your answers and notes, and the paths of the session files into `<store>/record/`, or `COMMANDR_RECORD_ROOT` (old name `PICOMMANDR_RECORD_ROOT`). `record compare` reads only this record, and prints the start of a question and of your answer where the rules would have chosen another option.

## Heavy programs

- **Reads:** `commandr heavy status` reads in `/proc` which of your processes have the lock file open, and the folder, command line, pane ID and CPU use of the holder. It prints them and sends nothing.
- **Keeps:** `commandr heavy run` writes one line beside the lock, by default in `~/.cache/heavy-jobs/heavy.holder`, with the folder, the command with its arguments, and IDs. It removes the line at the end.

## Watch and fleet

- **Reads:** `hc ls` and `hc get` for the live agent panes: address, name, folder, labels, status and its time. The answer of `hc get` also holds the text of an open question, which these commands do not use. For Claude Code, they read the session records in `~/.claude/sessions` and `~/.local/state/claude-accounts/*/sessions`, the pane ID and the account folder of these processes in `/proc`, and the token counts at the end of each session file. They also read the quota files in `~/.cache/claude-pi-footer/` and the free disk space, but no login file.
- **Sends:** the reader to each machine in `watch.machines` of `settings.json`. It gives back the pane ID, the account slot and the token count of each session, and `df` the free space. Nothing goes to a model or a provider. The output has no question and no text of a session.
- **Keeps:** only `watch` writes, to `<store>/watch.json` or the file of `--state`: the last look at each pane with its address, name and role, sizes, quota readings, and the address and time of each open question. The address of a pane that ended can stay for a while.

## Tell and order-space

- **Reads:** `hc ls`, `hc get` and `hc read` for the pane that gets the text, to find it and to see that its input is empty. For `order-space`, `duty.py newest` reads the ledger of the space, also on its machine, and gives only times and counts. `tell list` reads the record of each other machine to which a request went.
- **Sends:** `hc send` gives the text to one coordinator, also on another machine. That coordinator sends it to its model provider.
- **Keeps:** in `<store>/requests.json` of the machine that sends, the text of each request and order, its source and times, the space key, the pane address, the state and the answer. An answer for another machine is on the machine of Commandr. A row goes at the next write after 30 days. A write that was killed can leave a copy with the same texts until the next write.

## Standing orders

- **Reads:** the live agent panes, as `tell` does.
- **Sends:** the ID of the order and the path of the file to each coordinator. A coordinator that reads the file sends the text of the open orders to its model provider. With `--machine`, and later with `replace`, `end` and `send`, the order and the name of this machine go over SSH to `commandr` on each named machine, which writes them to the same file there.
- **Keeps:** lines in `~/.config/herdr-skill/orders.jsonl`, written by `add`, `replace` and `end`: the text, the scope, the state and the times. The history stays until you delete the file.

## Daily copy

Warning: the copy holds everything in the folders that you name, also keys, passwords and login files. Leave a file out with `copy.exclude`.

- **Reads:** `commandr copy run` reads the folders in `copy.folders` of `settings.json` on the machine in `copy.machine`, over SSH with `rsync`. It writes nothing there and sends nothing else. `status` and `restore` use only this computer.
- **Keeps:**
  - In the folder of `copy.to`, a private copy of all files, with folders of mode `0700`. A file that you delete on the other machine stays in the older copies until `keep` newer ones exist.
  - Beside them, the name of the machine, the paths of the folders, and for each copy a list with the name, size and SHA-256 of each file.
  - The messages of `rsync` in the terminal or the journal of the service. They can hold file names.
  - `restore` writes the same content into the folder that you name.

## Export, done and digest

- **Reads:** `commandr export run` reads what `watch` and `fleet` read, except the free disk space, also on the other machines. It reads the questions, `watch.json`, the two record files and `settings.json` in `<store>`, and runs `commandr tell list` and `commandr copy status`. `commandr done` runs `hc get` for its own pane, to find the space.
- **Sends:** nothing to a model or a provider.
- **Keeps:**
  - `export run` writes six files to `<store>/export/` (folder `0700`), which only your user and the administrator can read. They hold names, keys, addresses, roles, states, IDs of accounts, sizes, percentages and times. They hold no text of a question, a request, an answer or a session. Each run replaces them.
  - `commandr done` and `commandr digest add` add your text to `deliverables.jsonl` and `digest.jsonl` in `<store>`, with no time limit. The next export copies all these lines, so put no secret into them.
