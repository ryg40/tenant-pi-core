# Wait for another agent in Pi

With the Pi extension `herdr-watch`, your coordinator waits for other agents in the background. A coordinator is the agent session that talks to you and starts other agents.

The coordinator starts an agent in a Herdr pane, or sends a prompt to one that runs. You can go on typing. When the other agent finishes, its reply comes into the session as a notification, and the coordinator acts on it. You start nothing by hand: ask in plain words, for example "start a reviewer for this change".

- [The tools, their errors and the limits](herdr-watch-reference.md)
- [How the waits work](herdr-watch-maintenance.md), for maintainers

## What it needs

- The `herdr` command. In a terminal of the Herdr app, it uses `herdr-core` instead, or `hc` when `herdr-core` is not on `PATH`.
- Python 3 as `python3` on `PATH`, and the scripts of the herdr skill, which come with the kit.
- A Pi session in a Herdr pane or in a terminal of the Herdr app. In any other place, the start of a wait fails.

The kit does not install or check Herdr and Python.

## The watch row

While a wait runs, one row shows the pane that it waits for and the age of the wait:

```text
watch: tenant-pi/worker1 12m · tenant-pi/reviewer1 3m
```

With more than three waits, the row gives their count and the longest time. With no wait, there is no row.

- In Pi, the row stands directly above the editor, in the terminal interface only. It is renewed every 10 seconds and makes no model request. It also shows the waits that a shell of this pane runs.

To list the waits of the session, type `/herdr-watch` in Pi. `/herdr-watch w1` shows one wait with its files and the end of its output.

## The notification

When a wait ends, Pi shows one headline and the first line of the reply. Expand the message to see all of it. The headline names the wait, the pane, the status, the exit code and the time:

```text
herdr-watch w1 (docs review) · pane t17m · reply · exit 0 · 1m 35s
```

When Pi is idle, the notification starts a turn. Otherwise it waits until the current run ends.

### Status words

The coordinator follows this table by itself. You act where the last column names you.

| Exit | Status | What it means | What to do |
| --- | --- | --- | --- |
| 0 | `reply` | The agent ended its turn, perhaps with the task not complete. With a result file, it can still work: the file is only not empty. | The coordinator first reads the `next:` and `note:` lines: the text can be from an earlier turn. It reads the whole result file, and checks that it is complete, before it closes a pane that it started. |
| 0 | `no new reply, read the screen` | The transcript has no new reply. The output holds the end of the screen. | Read it. Do not send the prompt again before you know why. |
| 0 | `no transcript path, read the screen` | Herdr did not say where the transcript is, so the reply cannot be read. The output holds the end of the screen. | Read it. Do not send the prompt again before you know why. [The causes](herdr-watch-reference.md#no-transcript-path) |
| 0 | `cannot read transcript, read the screen` | The transcript exists, but each read of it failed. The output holds the end of the screen, not a reply. | Read it. Do not send the prompt again before you know why. |
| 1 | `error, read the stderr file` | For example, the pane ended, or the session runs neither in a Herdr pane nor in a terminal of the Herdr app. | Read the error text of the notification. When it says that the prompt can be delivered, do not send it again before you know why. |
| 2 | `usage error or bad target, nothing sent` | For example, the pane does not exist. An unknown send can also end so. | The coordinator reads the error text and, in the Herdr app, the decision in [the ledger](herdr-watch-maintenance.md#the-task-ledger). When a send is possible, it does not send again. |
| 3 | `busy, the pane works on another turn, nothing sent` | The other agent works for somebody else, or on an earlier prompt. | The coordinator sends the prompt one time when the pane is idle. |
| 4 | `blocked on a question, read the screen` | The other agent waits for an answer or an approval. | **You** decide: [what to do when a wait says blocked](#a-wait-says-blocked). |
| 5 | `no turn started, read the screen` | No turn began. The prompt can still be in the input of the pane. | Read the screen. Do not send the prompt again before you know why. |
| 6 | `API error, the transcript holds no other reply` | The model of the other agent failed. | See what the agent committed: its commit can hold the record of its work. Send the task again only in a new pane. |
| 124 | `timeout, the pane still works` | The agent can still work, or be idle without its result file. Perhaps the prompt did not arrive. | Send nothing again: [look at the pane](#a-wait-timed-out). |
| none | `killed by signal <name>` | Another program ended the wait. | Look at the pane before you wait again. Do not send the prompt again: it can be there already. |

In the Herdr app, a notification can also say `call herdr_collect` and give no reply. The coordinator then collects the reply from [the list of tasks](herdr-watch-maintenance.md#the-task-ledger).

### A wait says blocked

1. Read the question. The notification holds the screen of the other agent.
2. Answer in the pane, or tell the coordinator your decision. The coordinator must not decide for you.
3. Find one of these lines above the screen, and tell the coordinator what to do:
   - `NOT SENT:` The task never went out. Send it one time, after your answer. After a handoff, only the coordinator that owns the task sends it.
   - `BLOCKED:` The agent has the task, or the wait had no prompt. Wait again, and send nothing.

Do not close the pane: the agent goes on after your answer.

### A wait timed out

A wait ends after 1500 seconds, unless the coordinator chose another time. The agent can go on.

Tell the coordinator to send nothing again, and to look at the pane, the result file and [the ledger](herdr-watch-maintenance.md#the-task-ledger) of the Herdr app. When the agent still works, the coordinator waits again without a prompt. A second notification comes when the file arrives late, but only for a ledger task with a result file of its own and a sure send.

### The pane is gone

In the Herdr app, a reply is not lost when the wait had saved it, or when the task had written its complete result file. Tell the coordinator to collect. When two tasks share a result file, or nobody knows whether the prompt was delivered, the coordinator asks for your decision.

Without the Herdr app, a reply that came as a notification is in the output file that the notification names.

In each other case, the wait has no reply. Look into the session files of the other agent program.

After a restart of Pi in the Herdr app, a notice names the tasks that are still open, and the coordinator collects them. Outside the app, a wait ends with the session, but the pane keeps running: the coordinator can read its last reply with `last-reply.py` of the herdr skill.

## Stop a wait

Tell the coordinator to stop the wait. Only the wait ends, and no notification follows. When the tool reports that the stop is not confirmed, the coordinator checks the task. The other agent keeps running, and it can already have the prompt.

## Files

The notification names the output file. Each session that starts a wait makes a folder `herdr-watch-<random>` in the temporary directory of the system, with one folder for each wait. The kit does not delete it:

| File | Content |
| --- | --- |
| `<task>/prompt.md` | The prompt |
| `<task>/stdout.txt` | The output of `ask.py`: a status line, then `--- reply ---` and the complete reply |
| `<task>/stderr.txt` | The error output of `ask.py` |

In the Herdr app, the output and the errors are in the folder of the task instead, with a copy of the prompt. [The task ledger](herdr-watch-maintenance.md#the-task-ledger) says how long that folder stays.
