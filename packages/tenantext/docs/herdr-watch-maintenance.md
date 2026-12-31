# How the waits of herdr-watch work

This page is for a person who changes `herdr-watch` or the herdr skill. [Wait for another agent in Pi](herdr-watch.md) is the page for users, and [the tools of herdr-watch](herdr-watch-reference.md) lists parameters, errors and limits.

## Why the watch is the default

The blocking `ask.py` of the herdr skill holds the turn of the coordinator for the whole run of the other agent. So in Pi, the prompt guidelines tell the model to use `herdr_spawn` for each task session and `herdr_watch_start` for a pane that exists. `ask.py` stays for a user who says to wait for the reply or not to use the watch, and for a session without these tools. The herdr skill ([`SKILL.md`](../skills/herdr/SKILL.md), section B, and [`SPAWN.md`](../skills/herdr/SPAWN.md), sections 3 to 5) and the role prompt of the coordinator say the same.

## The way of a wait

1. The model calls `herdr_spawn` or `herdr_watch_start`.
2. For `herdr_spawn`, the extension waits for `spawn.py`, which starts the agent in a new pane and prints the pane ID and the name. A failed start ends the call with an error.
3. The extension writes the prompt to a file and starts `ask.py`, or the watcher of [a ledger task](#the-task-ledger), as a child process. The tool returns with a task ID.
4. The session goes on, and the user can send other prompts.
5. `ask.py` sends the prompt, waits for the reply and exits. After a `BLOCKED:` line, the watch ends with exit 4.
6. The extension sends a custom message of the type `herdr-watch` into the session.

The extension starts no agent and sends no prompt when it loads. Only a tool does. At the start of a session it runs the scripts of [the session start](#at-the-session-start) and checks the ledger.

## The task ledger

In a terminal of the Herdr app (`HC_TERMINAL_ID` is set) with `watch.py` beside `ask.py`, each watch is also a task in the ledger of the space. The ledger is one private file for each space in the state folder of the herdr skill, with mode 600, a lock and an atomic replace. `delegate.py` writes the same ledger.

1. **Record.** Before the send, `watch.py --register` records the task: the pane with its creation time (the generation), parent, role, space and turn, the coordinator terminal that owns it, the result file and the deadline. A pane has one open or final task for each turn. A second registration for the same turn names the first task and records nothing. A registration for a pane that another coordinator started needs [the authority of a collect](#who-may-collect).
2. **Send and wait.** A watcher process of its own, `watch.py --task <key>`, sends the task one time and waits. Before the send and before it takes the reply, it compares the live terminal with the record: generation, parent, space, role and role label, turn, and the session where the core gives one. On a mismatch it reads nothing and records the cause. It writes the outcome with an outcome ID to the folder of the task, then to the ledger: ready, or blocked with the cause. The end of the session or of Pi does not stop it. A reboot does.
3. **Notify.** In a live session the notification arrives. It holds the reply only when the watcher ended with exit 0 and its outcome file names it. After an error exit it has the cause and no reply text.
4. **Collect.** `herdr_collect` (`watch.py --collect`) checks each task against its live terminal and the outcome turn. It returns one page: the ledger and the finished replies that fit into the output limit of the extension ("Task ledger" in [`SKILL.md`](../skills/herdr/SKILL.md) names the parts). The page says how many ready replies wait for the next call.
5. **Acknowledge.** The extension then acknowledges the shown outcomes (`watch.py --ack KEY:OUTCOME,...`). Only then is a task collected. A shown reply without this step comes again at the next collect, marked as shown before. A proof file that cannot be read gives a blocked row and no acknowledgment.

A collected or stopped task leaves the ledger 7 days after its end, with its folder (prompt, outputs and outcome). When the ledger cannot record a task, the watch runs without it, and its start line says that a restart loses the reply.

When `watch.py --register` refuses because it cannot check the identity of the caller or of the pane, the tool fails and starts no ordinary wait.

The core names no session and no transcript for a Pi pane, so the generation, the role and the turn count stand for the session.

### Who may collect

Only these may read or change a task:

- its owner terminal,
- the accepted successor of the owner in the handoff journal, `handoffs.jsonl` beside the handoff file that the coordinator record of the successor names,
- when the owner terminal has ended: a coordinator pane whose record of `init.py` or `spawn.py` names the same space.

A terminal with a task role label or a task role name has no authority of a coordinator. A record with the `created_ms` of its terminal counts only for that terminal.

### Turns

herdr-core counts a turn when it ends: the status leaves working. A pane in any status but working and blocked has ended its turn. The wait of a task ends at the count after its send.

- A card in the turn of the task keeps the task. A wait without a prompt after the approval reads the end of the same work, also when that work ended before the wait.
- A second card in that work keeps the task only when the wait starts while the pane shows that card. After more turns, the count cannot tell one more approval from a later turn. A wait on a pane whose newest task is a file task is then refused and names the result file: read the file, then stop the task.
- A wait without a prompt on a pane that works on a new turn gets a new task. A task whose send has no turn count gets no wait.
- After a refused send (`NOT SENT:` in the output), send the prompt again, as a new task. After a handoff, only the coordinator that owns the work does so. That send retires the unsent task of the same pane.
- When the delivery is not known, read the pane with `last-reply.py` before any second send.

### Outcomes and stops

Delivery counts by outcome ID, not by task key: a timeout or a blocked notice never stands for a later reply. When `herdr_collect` took a reply while its notification waited in the queue, the notification names the task and does not repeat the reply.

`herdr_watch_stop` stops the local watch before it signals the watcher. It stays silent also when the ledger cannot confirm the stop, but a new attempt with `wait_only` can still wake Pi. A watch whose ledger task is stopped, also by another session, ends with no notification.

## Waits of an earlier coordinator

After a handoff, a restart after a usage limit, `/reload`, `/new`, `/resume` or `/fork`, an interactive or RPC session follows the open tasks that it may collect. At the session start, a notice about them waits for the next turn.

- **After an update,** run `/reload` in a running Pi coordinator before it accepts a handoff, and check which `watch.py` [the extension selects](herdr-watch-reference.md#where-the-scripts-come-from). Until `/reload`, an old extension with a new `watch.py` can name the wrong output file in its launch message. Use the path of the notification or of the ledger.
- **Collect and take over.** "Task ledger" in [`SKILL.md`](../skills/herdr/SKILL.md) gives the model the steps and the form of a shell wait. The model leaves the listed `--handoff` commands to the extension only when the first line of the collect says `Inherited waits: automatic`. A shell wait cannot wake Pi.
- **Protocol.** The extension checks `follow_protocol` in the JSON of `watch.py --collect` and `watch.py --collect --peek`. Only version `1` supports automatic waits. An older script can collect replies without them.

### When the extension checks the ledger

| Session | Checks |
| --- | --- |
| Coordinator | After each `herdr_collect`, after a refused registration, and every 10 seconds while any task is open. With no open task and no running watch, it first looks whether the file changed. An open task of another coordinator keeps the checks active, because the authority can change without a write to the ledger. |
| Without the coordinator role | Every 10 seconds only while its own terminal has an open task: from the first successful registration until a check shows none. It may collect only these tasks. It wakes for them also after `/reload`, and never for a task of another terminal. |
| Coordinator only after its start | From its first `herdr_collect`. |

If Pi reports an incomplete ledger check, call `herdr_collect` to check the tasks by hand. The extension cannot follow an incomplete page.

### How it follows a task

- For each matching wait of a handoff, the extension starts one `watch.py --task <key> --space <space> --wait-only --handoff`. It follows the original watcher, or resumes an interrupted wait with its original deadline. It sends no prompt and answers no approval.
- After a restart or a manual takeover, a coordinator can have the authority to collect without a matching handoff. The extension then follows the task through ledger checks alone. These checks also cover a lost child.
- At its end, the session stops a child that only observes. A child that took over the wait goes on, to publish its outcome.

### When a task wakes the session

- An outcome that nobody collected starts a turn. The notification asks for `herdr_collect` and contains no reply. A collected or stopped task starts no turn.
- A result file that arrives after the wait of its task ended, for example after a timeout, starts one more turn. The ledger keeps the old outcome until a collect takes the result. A later change of the file starts no turn. No turn starts either for a shared result file, for an uncertain send, or for a live pane whose task a later wait refused as unresolved. An interrupted wait gives this notification only after its deadline, because a handoff can resume it before.
- Pi leaves out a repeated notification only for the same task and outcome on one session branch. Another coordinator or branch can wake too.
- While a coordinator is busy, the notification waits until Pi is idle. If Pi clears a message before `message_end`, a later check can send it again. Each interrupted attempt has its own notification ID. A direct `watch.py --task` wait takes a new attempt number. Only the child of a registration claims the reserved number.

## At the session start

At the start of a session in the terminal interface, in a pane of the Herdr app, the extension runs `init.py --session-start` of the kit copy of the herdr skill. A session in the first tab becomes the coordinator of its space. The start of Pi does not wait. See "Session start" in [`LAYOUT.md`](../skills/herdr/LAYOUT.md).

In a coordinator pane, the extension also gives each text that the owner types, and each answer of `ask_user_question`, to `duty.py word`. That script writes one note for each into the duty book. The texts are the `input` events with the source `interactive`, in the terminal interface. A dialog that the owner cancels gives nothing. The extension changes no input and does not wait for the script. A text that is not written gives a warning. See [Notes of typed texts](../skills/herdr/SPAWN.md#notes-of-typed-texts).

`duty.py notes off` stops these notes for each agent program, without switching off `herdr-watch`. After `notes on`, they begin with a coordinator in a terminal that is created later, not in a terminal that is there. See [Switch the notes off](../../../docs/guides/privacy-herdr.md#switch-the-notes-off).

## The watch records

Each wait writes one record file, and [the watch row](herdr-watch.md#the-watch-row) reads these files:

| Part | Value |
| --- | --- |
| Path | `<state>/watches/<HC_TERMINAL_ID>+<HERDR_PANE_ID>/<pid>.json`. `<state>` is `HERDR_SKILL_STATE_DIR`, else `<XDG_STATE_HOME or ~/.local/state>/herdr-skill`. An unset variable is empty in the key, and each character other than `A-Z`, `a-z`, `0-9`, `_` and `-` becomes `_`. New folders have mode `0700`, the file has mode `0600` |
| Fields | `watcher` (the pane variable of the writer), `target` (the watched pane), `name` (the `say` name of the target, else its name or ID), `started` (seconds since 1970), `pid`, `timeout` (seconds). No text of a prompt or a reply |

`HC_TERMINAL_ID` names a terminal of the Herdr app, and `HERDR_PANE_ID` a pane of Herdr 1. The key keeps both, to tell a nested pane from its outer terminal.

**Writers:**

- `ask.py` writes a record before the send, or at the start of `--wait-only`.
- For a ledger task, `watch.py --task` writes it instead, in a background thread, and keeps it while it waits for a result file, even after Pi exits. A new session in the same pane sees the wait. An accepted successor sees it in its own pane when `--wait-only --handoff` follows or resumes the wait. If the thread fails, the wait goes on without a row.
- `watch.py --pane <id> --file <path> [--timeout <seconds>]` writes the same record, waits until the file is a regular file and not empty, and exits 0, or 124 after the timeout (3600 seconds by default).
- `delegate.py` runs `spawn.py`, `ask.py` and `watch.py --blocked` as child processes, so its send and its wait write records too.

**Removal:** each process removes its record at its normal exit. For `watch.py --task`, the main thread does it after it tried to publish the outcome, so a slow removal can delay the end of the watcher and the notification. After a signal, or an exit during a write, the next process that writes a record in that pane removes the leftover records and temporary files. A refresh of the row removes only records. A killed follower can stand beside its replacement until its parent collects the exit status or the record expires.

**Readers:** Pi reads its own folder at the session start and every 10 seconds, with the rules in `shared/watch-row.ts`. It removes a record only when the process is gone, which it checks with signal zero, or when the age is more than 10 minutes over the timeout. Outside a Herdr pane, it reads no folder. The ledger check on the same timer can start a turn; drawing the row cannot.

## Handoffs use the same exit codes

The private handoff uses the exit codes of `ask.py`, but writes its own reason to the journal. For exit 5, `draft hold or send timeout` means that no input appeared after a draft hold or a send timeout.
Before an adoption, recover the waits with `handoff.py --reconcile --attempt <id>`. See [Coordinator handoff](../skills/herdr/SPAWN.md#coordinator-handoff).

## Tests

`npm test` runs `test/herdr-watch.test.ts` with a folder of fake scripts (`kitScripts`). No test starts the real `ask.py`, the real `spawn.py` or a `herdr` command.

- The fake `ask.py` exits with 0, 1 to 6 or 124. With a grandchild in its process group, it shows that a stop, the exit hook and an external signal end that one too.
- The fake `spawn.py` prints a JSON line, or exits with 1, 2 or 4. In one case it ignores `SIGTERM`, so that the `SIGKILL` step runs.
- The ledger tests use a fake `watch.py` and a fake `auto_approve.py` with `HC_TERMINAL_ID`. They check permission cards, a collect during delivery, stops, the lifetime of the original watcher and inherited waits.
- `skills/herdr/tests/test_task_ledger.py` runs the real `watch.py` against a fake `hc` and a fake `ask.py` that count turns as herdr-core does.

Not verified: the task ledger in a live space, a real restart of Pi, a real handoff, and a live Pi session that starts a pane or a watch, takes a second prompt during the wait, reads the notification and closes the pane.
