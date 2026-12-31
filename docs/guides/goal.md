# The goal and the context limit of a coordinator

`/goal <text>` keeps the session working until the goal is met. At a turn end of the holder, Pi continues the run with one goal message: a hold. The goal gives no new permission.

This page also has the context limit, at which a coordinator hands its work to a new session. A coordinator is the agent session that talks to you and gives work to other agents. `hc` is the command of herdr-core, the terminal server of the Herdr app.

| Command or line | Effect |
| --- | --- |
| `/goal <text>` | Sets the goal. |
| `/goal` | Shows the goal, its state and the number of holds. |
| `/goal pause` | Stops the holds. |
| `/goal clear` | Stops the holds. The clear of an open goal also gives the model one message that this goal is cleared. |
| `/goal resume` | Makes a paused goal active again. |
| A `GOAL-MET:` line of the agent, with its proof on that line | Stops the holds. |
| A `GOAL-BLOCKED:` line of the agent | Gets one hold in each run. |

The message of a clear starts no turn. The model reads it with the next typed line or notification, or, while it works, after the current step.

## Limits of the holds

- After 5 holds in a row with no tool call, the goal pauses.
- After 25 holds since the last typed line or notification, the turn ends and the goal stays active. A tool call does not reset this count.
- No hold comes while a message waits, or while the herdr skill has a watch record for the pane (`ask.py`, `watch.py`) with a live process, up to its timeout plus 10 minutes. Other waits leave no such record: a shell job in the background, a ledger task that an earlier coordinator started, and the short time before a new watch writes its record. A hold can come during such a wait, and the limits bound it.
- Holds run only in the interactive mode, before `end-turn-dialog`: a hold stops its reminder at that turn end.

## When a goal starts

- A goal typed while the agent works starts at the end of that turn. After an abort, after a manual compaction, or when it comes during the checks of the turn end, it starts with the next typed line or notification.
- A session that never got the text of the goal gets it at its next turn end, also while a watch runs.

## The row above the editor

In the interactive mode, a row at the right above the editor shows the open goal that this session holds and the time since it was set, for example `◎ /goal active (1h)` or `◎ /goal paused (2d)`.

## The record

The record is one file per space or per session below `~/.local/state/commandr/goals/` (or `$XDG_STATE_HOME/commandr/goals/`).

- A coordinator in a terminal of the Herdr app keys the goal by its space. A goal that it set before it got the label `coordinator` moves to the space. When the space has an open goal already, that goal stays, and the other one is cleared with a notice.
- A new coordinator of the space takes the goal when `hc` says that the terminal of the old holder ended, does not exist, or is no coordinator. When `hc` gives no usable answer, `/goal` changes nothing and the turn end gives no hold.
- Each other session keys the goal by its session id.

## At a coordinator handoff

These rules hold for a handoff with the herdr skill (`handoff.py`):

- The new coordinator gets the open goal of the space at the commit, with its first start time. A rollback leaves the goal with the old coordinator.
- The work prompt names the goal. It holds at most 2000 characters of the text, and the path of the record.
- The open goal of another live coordinator of the space stays.
- A goal that cannot be read or does not go over gives one warning line, and the handoff goes on.

## The context limit of a coordinator

`goal` also tells a coordinator in a terminal of the Herdr app to hand off when its context reaches a limit. Herdr 1 has no check.

The limit stands only in the local file `~/.config/herdr-skill/handoff.json` (or under `$XDG_CONFIG_HOME`): `{"coordinator_tokens": <tokens>}`. Without the file, or with a bad value, no check runs.

- **The order.** At a turn end at or above the limit, the model gets one message: finish the current step, write the handoff file and run `handoff.py` one time, with no question. The message comes again only when the context has changed by 10,000 tokens or more.
- **When it never comes.** To a task pane, in the acceptance turn of a handoff, or after a handoff of this terminal started. A handoff that failed and was rolled back does not count.
- **One message for each turn end.** The handoff order comes before the hold of the goal, and the hold before the reminder of `end-turn-dialog`. A reply with a `GOAL-MET:` line first ends the goal.
- **A goal from before the label.** A goal that the session set before it got the label `coordinator` first moves to the space; when that fails, a notice comes in place of the message.
- **Limits of the check.** It runs only at a turn end, so one long turn can pass the limit and reach the compaction. An error of the check ends the turn as without the check.

### The handoff row

The row shows the limit and the context now, with the same limit, role check and token count as the check. In Pi, it is below the goal row, at the right above the editor. It appears only in a coordinator terminal of the Herdr app with a valid limit file, and not in the acceptance turn of a handoff.

| Row | When |
| --- | --- |
| `handoff at 315k` | Before the count is known, for example in a new session or after a compaction |
| `handoff 231k / 315k` | Below the limit. It is dim below 90% of the limit and has the warning color from there. |
| `handoff due 318k / 315k` | At or above the limit |

A limit that is no multiple of 1000 shows exact numbers. Pi updates the count after each reply and reads the limit and the role every 30 seconds and at each turn end.
