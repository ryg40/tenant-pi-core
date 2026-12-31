# The tools of herdr-watch

`herdr-watch` gives these tools to the model of a Pi session. [Wait for another agent in Pi](herdr-watch.md) says what a user sees and does.

## The tools and the command

| Name | What it does |
| --- | --- |
| `herdr_spawn` | Starts a task session in a new pane with `spawn.py` of the herdr skill, sends it the task and starts a watch on it. It starts no coordinator. [Its parameters](#parameters-of-herdr_spawn) |
| `herdr_watch_start` | Sends a prompt to a pane that exists and starts a watch. With `wait_only`, it only waits. [Its parameters](#parameters-of-herdr_watch_start) |
| `herdr_watch_status` | Without `id`: one line for each watch of the session, with the state, the elapsed time and the exit code. With `id`: one watch, its files and the last 2000 characters of its output |
| `herdr_watch_stop` | Stops one watch: `SIGTERM` to the process group of `ask.py` or of the watcher. The pane keeps running, and no notification follows. `id` is the watch ID or the 16-character key of the [ledger task](herdr-watch-maintenance.md#the-task-ledger). A key stops the running attempt of the task, also after a new wait on it, and works for a task of an earlier session. Only a stop that the ledger confirms keeps the task stopped. Otherwise the tool reports an error, and a new wait can still give a notification |
| `herdr_collect` | Only in a terminal of the Herdr app. Gives one page of the ledger with the finished replies that fit, and acknowledges them. A coordinator calls it before each report, until no ready reply remains. `show`, with the key of a collected task, shows its reply again and collects nothing |
| `/herdr-watch [id]` | Shows the user what `herdr_watch_status` shows |

`herdr_spawn` returns when `spawn.py` has started the pane: after about 10 to 60 seconds, at most 180. It gives the pane ID, the name, the model, the thinking level, the placement, the ID of the watch, the process ID and the paths of the files.

`herdr_watch_start` returns at once with the ID of the watch, the pane, the process ID and the paths of the files. When the extension already follows an inherited task of that pane, a new call sends nothing, starts no second wait and keeps the old deadline. It then returns the ID, the pane and the ledger key. Without `ask.py`, it starts nothing and names each searched path.

The watch IDs are `w1`, `w2` and so on, in the order of the start. Pi runs these tools one at a time with the other tool calls of a batch, so a `prompt_file` that an earlier call writes is complete.

## Parameters of `herdr_watch_start`

| Parameter | Value |
| --- | --- |
| `pane` | Required. The pane ID or the agent name |
| `prompt` or `prompt_file` | Exactly one, except with `wait_only`. A relative `prompt_file` starts at the working directory of the session. The extension copies the prompt, so a later change of the file has no effect |
| `wait_only` | `true`: send no prompt, and give the last reply when the pane settles |
| `timeout_seconds` | A whole number of 1 or more. The default is 1500 |
| `label` | Optional short text for the notification |

These parameters need a terminal of the Herdr app. `herdr_spawn` takes them too:

| Parameter | Value |
| --- | --- |
| `result_file` | The result file of the task. The watch waits for this file, and `herdr_collect` shows its verdict line. A file with content is refused, also outside the app |
| `then`, `duty` | The next step after the result, and the name of its row in the duty book; see "Duty book" in [`SKILL.md`](../skills/herdr/SKILL.md) of the herdr skill |
| `reviews` | For a pane with the role `reviewer`: what the task reviews, as one full commit hash, a range `<a>..<b>` of full hashes, a task key or a pane address. A short hash, a branch or a tag becomes the full hash when the repository of the pane has it. `HEAD`, `@` and each other text stay as given |
| `round` | For a pane with the role `reviewer`: the number of the review round, 1 to 99 |

## Parameters of `herdr_spawn`

It also takes `prompt` or `prompt_file`, `timeout_seconds` and `label`, as above, and the parameters of the Herdr app. The others go to `spawn.py`:

| Parameter | Value | Option of `spawn.py` |
| --- | --- | --- |
| `harness` | `pi`. You can leave it out only when `model` is a name of the model table | `--harness` |
| `role` | Required. `researcher`, `scout`, `worker` or `reviewer` | `--role` |
| `cwd` | Required. The absolute working directory of the new agent | `--cwd` |
| `model` | A model ID, or a name of [the model table](../skills/herdr/SPAWN.md#model-table). Optional only when `models.json` of the herdr skill names a model for the role and the harness. Without a model, no Pi pane starts: exit 2 | `--model` |
| `thinking` | Optional. `off`, `minimal`, `low`, `medium`, `high`, `xhigh` or `max` | `--thinking` |
| `account` | Optional. `1`, `2` or `3`, with a name of the model table, which can also come from the role models in force or `models.json`: that account of its row, for one launch. Refused with an exact model ID | `--account` |
| `strict` | Default false. Hard tool limits of the role | `--strict` |
| `owner_word` | Optional. The words of the owner that allow other inputs than the role models in force | `--owner-word` |
| `extra_args` | Optional list of native arguments of the harness | The list after `--` |

The extension runs `python3 spawn.py` with an argument list, in the working directory of the session. No shell runs.

## Errors of `herdr_spawn`

These checks fail before any process starts:

- The role is `coordinator`. For the handoff of a coordinator, use `/handoff_coordinator`, or run `handoff.py --file <handoff.md>` one time in `bash`. Replace `<handoff.md>` with your handoff file.
- `cwd` is not an absolute path.
- `reviews` or `round` has another form, or the role is not `reviewer`.
- Both or neither of `prompt` and `prompt_file` are given, the prompt is empty, or `timeout_seconds` is bad.
- `then` or `duty` is used outside the Herdr app, or the duty book refuses it.
- `spawn.py`, or `ask.py` beside it, is not there. The error names each path that was searched.

After the start of `spawn.py`, a failure gives an error result. No watch starts, and the task was not sent. The result holds the exit code and its meaning, and the last 2000 characters of the error text and of the output. When a pane started, it names the pane and the `close:` command, except after exit 4.

| Case | What is true then |
| --- | --- |
| Exit 1 | The start failed. |
| Exit 2 | An input is not valid. Nothing was started. |
| Exit 4 | The agent asks a question at its start. The pane stays open for your decision. The end of the error text is its screen. When the screen is empty, it names `last-reply.py`. After the decision, send the task with `herdr_watch_start`, or close the pane. |
| Exit 5 | The inputs differ from the role models of the owner in force. Nothing was started. |
| Exit 0 without a JSON line with `name` and `pane_id` | No task was sent. A pane can be open. |
| The pane started, but the watch did not, for example because `result_file` has content | The pane runs without a task. Send the task with `herdr_watch_start`, or close the pane. |
| The time limit passed, or the user stopped the call | `spawn.py` gets `SIGTERM`, and `SIGKILL` after 5 seconds when it still runs. A new pane can stay open without a task. |

The details of an error result hold `spawn` (the facts, or null), `exitCode`, `signal`, `timedOut` and `aborted`.

## Where the scripts come from

The core edition uses only `skills/herdr/scripts/` of this package, also when `HERDR_SKILL_DIR` is set.

`herdr_watch_start` takes the first folder with `ask.py`. `herdr_spawn` takes the first folder with `spawn.py`, and `ask.py` and `close.py` from the same folder.

## The text of a notification

The model gets this text. The label, the name, `close:` and `ledger task:` are there only when the watch has them:

```text
<herdr-task-notification>
task: w2 (fix)
pane: <pane_id> (<project>-worker-1)
status: reply
exit: 0
output file: <file>
reply (first 380 characters):
pane=<pane_id> agent=pi status=idle cwd=<dir> elapsed=240s transcript=<file>
--- reply ---
<the reply of the pane>
close: python3 <scripts>/close.py <pane_id>
ledger task: <key> (herdr_collect marks it collected)
</herdr-task-notification>
```

- Only a pane that `herdr_spawn` started has a name and a `close:` line. The line closes the pane by its ID. Run it after you verified the result, also the result file.
- After a timeout (exit 124) or a blocked status (exit 4) there is no `close:` line. Do not close the pane then: it can still work or wait for the user.
- The notification holds at most 12000 characters of the output. Then one line says how many more are in the output file. `ask.py` runs with `--max-chars 1000000`, so the file holds up to 1000000 characters of the reply.
- When there is error text, a part `stderr` has its last 2000 characters.
- Control characters, line breaks and bidirectional controls in the label, the pane ID and the name become a space. A label has at most 80 characters, a pane ID and a name at most 64. `ask.py` gets the pane as it was given.
- When the session has a user interface, a short notice also tells the user that the pane finished.

The extension reads the exit codes and their meanings from `contract.json` of the herdr skill. [Status words](herdr-watch.md#status-words) lists them.

## No transcript path

The status `no transcript path, read the screen` has these causes: the Herdr integration of the harness is missing in the agent directory of the pane, the pane runs without `HERDR_SOCKET_PATH`, or the transcript file does not exist yet. See [the Herdr Pi integration](../../../docs/herdr-setup.md#the-herdr-pi-integration).

For a Pi pane, `ask.py` first tries the session file on disk:

- **With a prompt of 20 characters or more**, it reads the file when exactly one session file matches the prompt. The status is then `reply`, and a `note:` line names the file. The pane record keeps the path.
- **Without a prompt**, `wait_only` and `last-reply.py` read the file that an earlier prompt in this pane found. The pane ID, the agent name, the harness Pi and the `cwd` in the file must still agree. They refuse the file when its header time is earlier than the pane record, or when another session file of the same folder has a later one: after `/new`, `/resume` or a restart in the pane, or after a later session in the same folder.

The status stays when no file or more than one file matches, after a stall of Herdr, and for a `wait_only` watch with no earlier match.

## Limits

- Without [the task ledger](herdr-watch-maintenance.md#the-task-ledger), a watch lives in the memory of Pi. It ends with the session: at quit, reload, a new session, resume and fork, and at each other exit of Pi. When another process ends `ask.py`, the extension also ends the programs that it started. After `SIGKILL` of Pi, it runs until its timeout, and nobody reads its output.
- With the ledger, the watcher goes on after the end of Pi. A reboot ends it, and the next collect then lists the task as blocked.
- After a stop or the end of Pi, the pane keeps running and can already have the prompt. Read the reply later with `last-reply.py` of the herdr skill.
- After a reload or a new session, the list of watches is empty. With a compatible `watch.py`, the session takes the open tasks that it may collect from the ledger and gives them new watch IDs.
- In print mode and JSON mode, Pi sends `session_shutdown` and exits when the run ends. A notification then does not arrive. `herdr_collect` collects the reply of a ledger task later.
- A pane that works on a turn gets no second prompt: `ask.py` and the registration in the ledger both end with exit 3.
