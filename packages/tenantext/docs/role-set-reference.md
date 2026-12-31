# Role set reference

This page has the checks, the output and the limits of `herdr-role-set`, the program behind **Start** in the Herdr app. For the steps, read [Start agents with your own models](role-set.md). The full rules for agents and for the maintainer are in [`SPAWN.md`](../skills/herdr/SPAWN.md#role-set-launch-herdr-role-set).

## Commands

| Command | Effect |
| --- | --- |
| `herdr-role-set --set '<json>'` | What **Start** runs. The JSON has the space and the model and level of each role. Slots 2 to 4 of the reviewer are the roles `reviewer2` to `reviewer4` |
| The same with `--dry-run` | Prints the plan as JSON and changes nothing. Its field `preview` is the line under the row |
| `herdr-role-set --models` | Prints the Copilot models and the model table of this computer, and starts nothing |
| `herdr-role-set --active <family> <account>` | Changes the active account in the model table and prints the table. It takes no other option. Never run by an agent |
| `herdr-role-set --coordinator <space> <tab>` | What **Set coordinator** runs. It sets the label `skill.role=coordinator` and the coordinator record. A second run changes nothing |

Exit code 0 means done or nothing to do, 1 a failed action, and 2 a refused input.

## Which agent is the coordinator

1. A live agent with the coordinator label or a valid coordinator record. Of two, the newest.
2. Without one, the agent of the first tab, when it is the only candidate. It must run a known program in front (`pi`), and have no role, no record and no place in a role tab. It runs `init.py` before a handoff, and `/handoff_coordinator` tells it so.

With two or more candidates in the first tab, **Start** prepares no handoff and sends no line. The newest one still gives the token count.

In the core edition, a newest coordinator that runs another program than Pi also counts. Then the space has no coordinator for **Start**, and no older one takes its place: no line, no handoff, no look into its transcript, and the token count `null`.

## The checks before the text goes in

A terminal counts as empty only when it is live, runs a known shell in front, and has no agent, record or state.

Before it types the handoff command, the program:

1. checks again that this terminal is still the coordinator, and reads it two more times. A terminal that moved, or that runs another agent, program or process, gets nothing.
2. reads the screen. The input is what stands between the last two lines of `─`. It types only when it sees the whole input and no handoff command in it. With an open panel, no input box, or `↑ 2 more` or `↓ 2 more` in the box, it types nothing and prints the command for you.
3. types with `hc type`, which checks the state, the program and the titles of the running background tasks once more. Nothing goes in when one of them changed, when an earlier draft is held, or on Unix when the shell is back in front. A task that ends at that moment stops it too, on purpose.
4. reads the screen for up to 5 seconds until the command shows. Only then does it report `handoff_staged`. Else the result is unknown, and it types nothing more.

Only when herdr-core or `hc` has no `hc type` does it type the way `hc attach` does. The output then has `"method": "viewer"`. Each other failure of `hc type` ends the run without a second try.

herdr-core holds a typed command until you press Enter, the program ends or is replaced, `hc type --release <terminal>` runs, or on Unix the shell comes back in front.

## The line with your choices

The line goes out in the background, so **Start** does not wait while the coordinator holds a draft. Its output has `pending`, and `result` names a file that gets the outcome:

| Outcome | Meaning | The next Start with the same choices |
| --- | --- | --- |
| `ok` | It arrived | Sends nothing and prints `"skipped":"already_sent"` |
| `unknown` | It can have arrived. For example, no turn began within 5 seconds, or the answer was not clear | Sends nothing. Look at the coordinator |
| `error`, `not_delivered` | It did not arrive. A check, a panel or `hc send` refused it | Sends it again |

`unknown` also stands for a send that still runs and for a record of an older version. The next **Start** sends the line again after a change of the coordinator process, 7 days or a paste of other choices, or when it cannot read the transcript. Two starts at the same time send one line. With only a coordinator choice there is no line.

## Fields for a program

| Field | In | Value |
| --- | --- | --- |
| `handoff_command` | The dry run, and the last line of a real run | The full handoff command. It does not depend on the token count. `null` without a coordinator choice, without one coordinator that can hand off, when the command cannot be built, or when the run stopped before its plan was ready. The field is absent after a refused input, a failed dry run or an error before the plan, and in an older version |
| `role_models_text` | The dry run | The line of **Copy Subagents**. `null` when no role but the coordinator has a choice, or when the text would not give the same models back. It does not need a live coordinator |

[Reviewer slots](../skills/herdr/SPAWN.md#reviewer-slots) has the form of a slot in the line and in the argument `roles=` of the handoff command. A text without slot names means slot 1.

## How the choices are enforced

When a coordinator starts another agent, `spawn.py` takes the newest of these sources:

- a line with your choices, in a message of yours or from **Start**. A line in a code block, a quote, a tool output, a file or a web page does not count
- the section "Role models of the owner" in the handoff file with which the coordinator started
- the record of the last line that **Start** sent

A request without a model or level takes yours. A request with another harness, model, level or account starts nothing and ends with exit code 5. So does a model or level that is given after `--`. The model ID must be exactly the same.

- **Your word wins.** When you ask for another model, the coordinator passes your words with `--owner-word`, and the output records them.
- **Reviewers.** One that matches any slot of your choices starts. Without a reviewer in your choices, `spawn.py` does not check it, and the slots of `models.json` are only defaults. The slots never come from both sources at once.
- **Handoffs.** `handoff.py` checks the coordinator choice in the same way and refuses with exit code 2. A handoff command that you type or that **Start** prepared counts as your word, and its target becomes the new choice.

For one agent with a Copilot model, with `$S` as the `scripts` folder of the skill:

```bash
python3 $S/spawn.py --harness pi --role worker --model github-copilot/gpt-6.1-sol --thinking high
```

## Limits

- The checks lower the risk of typing into a busy terminal, but they prove nothing. The program does not see a shell that waits in `read`, or a change after its last look. herdr-core does not check whether an input is ready or which session runs. Watch the terminals after **Start**.
- A send waits at most 90 seconds, the typing of a handoff at most 15 seconds, and a run at most 10 minutes. After that the result can be unknown. Nothing goes out again.
- [`SPAWN.md`](../skills/herdr/SPAWN.md#role-set-launch-herdr-role-set) has the waits after your last key, and the limit on Herdr 1.
