# The reminder at the end of a turn

`end-turn-dialog` can add one model request before a reply ends. The request reminds the agent to ask you, the owner, about the ready actions of its report with the question tool. This page has its setting and its rules.

It needs [DUMMIES](dummies.md) on and a coordinator role from Herdr. Pi also needs an active `ask_user_question` tool and a user interface.

## The setting

Run `export TENANTEXT_END_TURN_DIALOG=<value>` in the shell in which you then start the agent program:

| Value | Effect |
| --- | --- |
| Not set | A reminder when a row of the report is ready now |
| `strict` | A reminder at each report with rows, also for rows that wait and while a Pi goal waits for a pane |
| `off` | No reminder. The agent still asks about ready actions. |

## Which rows get a reminder

- A row is ready now when it has no condition, a condition of spaces only or a condition that starts with "Before". It gets the reminder.
- No question reminder comes when each row has another condition. A reminder that comes still lists the rows that wait.
- An Owner row without context bullets gets a rewrite request. So does a `Do` row without a bullet that starts with `Only you: `, and a `Do` row that is only a command, a push or a message to a pane and names nothing that only a person can do. No rewrite request comes when a goal stops the reminder.

## Which turns it skips

- Unknown roles, task sessions and turns that already called the question tool, even on cancel. A malformed report is the exception: its exact cause goes back once, also after the question tool and while a goal waits.
- While a handoff at the context limit is due or runs, neither the reminder nor the cause comes.

## With a goal in Pi

- `goal` runs before `end-turn-dialog`, in the order of `pi.extensions`. A turn end that the goal continues (a hold) gets no reminder, with each value of the setting.
- Each other turn end gets the reminder. This includes the turn end that meets or pauses the goal, a second `GOAL-BLOCKED:` line, the limit of 25 holds, a goal of another terminal and an error of the goal. A question or a reminder earlier in the run does not stop the reminder of a later turn end.
- The exception is a watch of the herdr skill that runs for the pane: its notification starts the next turn, so an active goal stops the reminder then.
- A damaged goal record and an unusable `hc` answer count as no goal.
- A package entry with `autoload: false` loads its extensions in the order of its list. When that list names `end-turn-dialog` before `goal`, the reminder comes at that turn end and the hold comes at a later one.
