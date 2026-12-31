# Requests to Commandr and its orders

Here, Commandr is the one session that directs the coordinators of all spaces. `commandr tell` gives it a request, and with `commandr order-space` it gives an order to one space. Neither carries a word of the owner. Both need `hc`; `order-space` also needs `python3`.

| Command | Effect |
| --- | --- |
| `commandr tell --source window "<text>"` | Gives a request to the present Commandr and prints its ID. The source is `window`, `bot` or `terminal`. |
| `commandr tell answer <ID> "<text>"` | Keeps the answer of Commandr to a request. It sends nothing. |
| `commandr tell list` | Shows the requests and the space orders with their state. In `--json`, `answer_unknown` has a cause when nobody could look for the answer. |
| `commandr order-space <space key> --goal "<text>" --until <time> --known <time>` | Commandr gives an order to the coordinator of one space. Each time needs its date and its zone. `--known` is the time up to which you have read the space, not the present time. |

A request, an answer and a goal can each have 4000 characters.

## Two kinds of orders

| | [`commandr order`](orders.md) | `commandr order-space` |
| --- | --- | --- |
| Who gives it | The owner, in a terminal, with a typed `yes` | Commandr |
| For whom | All spaces, or the named projects | The coordinator of one space |
| How long | Until the owner ends it | Until the time of `--until` |
| Where it is | `orders.jsonl` in `~/.config/herdr-skill/` (or under `XDG_CONFIG_HOME`) | `requests.json` in the store |

An order of `order-space` chooses the work and its order in time. It approves no push, deploy, restart, deletion, cost, secret or public step. A word of the owner stops it only when the two conflict.

## Set the space of Commandr

`tell` has no default place. Without this part of [`settings.json`](reference.md#settingsjson), it sends nothing and says what is missing:

```json
{"tell": {"space": "space-key-1", "machine": "local"}}
```

- `space` is the key of the space. Replace `space-key-1` with the one that `commandr fleet` shows.
- `machine` is `local` on the machine where Commandr runs. On another machine it is the name of that machine in `hc machine ls`.

## Send a request and read its answer

1. Run `commandr tell --source window "<text>"`.
2. Read the state that it prints: sent, not sent with the cause, or ["not sure"](#when-a-send-is-not-sure).
3. Read the answer with `commandr tell list` on the machine that sent the request. The record is there.

Commandr answers on its own machine, with the command that the text of the request gives. `tell list` reads the answers through `hc exec` on the machine to which each request went, also after a change of the settings. When it cannot, it says so. If the store there is not at its default place, the core of `hc` on that machine must have `COMMANDR_STATE_ROOT` in its environment.

## When a send is "not sure"

"Not sure" means that the text can have arrived. The command never repeats such a send, and it refuses the same text for the same space.

When the command itself was killed, its text can still be on the way. Then `--looked` works only 5 minutes after the start of that send.

1. Look at the terminal that the output or `commandr tell list` names.
2. If the text is not there, repeat the command with `--looked` and the ID of that send. The text goes out with a new ID.

## When a text is not sent

The command looks for the live coordinator when it sends, so a text also arrives after a handoff. It sends nothing in these cases:

- The space has no live coordinator, or two.
- The pane shows a question, holds text in its input or has an open panel.
- A second look directly before the paste finds a second coordinator, or another pane, role, space, program or terminal at the address, or a new draft, question or panel.
- Another send runs on this machine.
- The address has a name of this machine before it, for example `local/t1`. This machine has no name in a pane address.

A text arrives on one line inside an `<hc from="commandr tell">` or `<hc from="commandr order-space">` mark, so that nobody takes it for typed text. Its brackets `<`, `>`, `[` and `]` arrive as `‹`, `›`, `(` and `)`, so no text can look like a tag.

### During a handoff

The command sends nothing. It sees a handoff by the label `skill.handoff` of the new pane, or by the old pane, which has the role of a retired coordinator until it closes. `commandr order` skips such a pane too, and names it.

When the label or the old pane stays, run `handoff.py --reconcile` of the `herdr` skill with `--file <handoff.md>` or `--attempt <id>`, which shows the state and a safe next step. Close an old pane only when the handoff is over, its jobs have ended and it holds no open question.

## When an order of Commandr is stopped

`--known` can be a little less than 14 days old, because the duty book drops a closed text after that time.

Before the last look at the pane, `order-space` asks the `herdr` skill for the time of the newest text in the duty book of the space (`duty.py newest`). For another machine it asks the skill at `~/.agents/skills/herdr` there. The order is stopped when:

- a text came in after `--known`, also one that is not of the owner, because the book does not tell them apart
- a note of a text that has no row in the book came or went after `--known`
- the [notes of typed texts](../../../docs/guides/privacy-herdr.md#switch-the-notes-off) are off there, or their switch cannot be read. After `duty.py notes on`, orders are possible again only to a coordinator in a terminal that is created later, with a `--known` after its start. A restart of the agent program in the same terminal is not enough. Do not delete `duty-notes.json`: without the file, the check does not see that texts are missing
- the time is not known: the book is missing, empty of texts or of another pane, a row or a note is damaged, one of these files is a link or no regular file of your account, the skill there is missing or too old, or the clock of the other machine differs by more than 5 seconds

The difference of the clocks and the duration of the call count against the order: a text shortly before `--known` can stop it too.

## What the checks do not see

- **The gap before the paste**, for `tell` too. Between the last look at the pane (its state and labels, then its screen) and the paste, a person can start a draft, or a panel can open.
- **The wait of `hc`**, up to 60 seconds for a person who types. It then checks only the program, a question and a draft, so a handoff, a new text or a panel of Claude Code in that time does not stop it. If the pane was at rest and starts to work, `hc` does not send an order.
- **Some handoffs.** No sign shows one before its new pane exists, or when the old pane was closed before the work prompt arrived.
- **Some texts.** The note of a text can come up to 30 seconds after it, and a session whose hook is off or old notes none. So the coordinator checks again when it starts the work.
- **A hostile program.** The source mark and the check of the space prevent mistakes. Each program of your account can run these commands with any source, or type into a terminal.
