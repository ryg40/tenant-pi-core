# Start agents with your own models (role set)

In the Herdr app, you can choose a model and a thinking level for each role of a space: the coordinator, which plans and gives out the work, the researcher (also the scout), the worker and the reviewer. This choice is the role set of the space.

The buttons belong to the Herdr app, a separate project. The kit gives the program that they run, `herdr-role-set`, which its installer links into `~/.local/bin`. [The role set reference](role-set-reference.md) has its checks, its output and its limits.

## Choose the models and start

1. Start your agent in the first tab of the space, with the model that you want for it. It becomes the coordinator, unless the space already has one. To choose another agent, use [Set coordinator](#set-coordinator).
2. On the row of the space, press **Set**. The window **Role models** opens.
3. Click the card of a role and choose a model and a level. A role on **Any** has no choice of yours. The choice for the coordinator counts for its next handoff.
4. Read the line under the row. It says what **Start** will do, for example `Start: launch 2 empty terminals; coordinator at 48K, no handoff`. When **Start** finds one coordinator, your choices for the other roles go to it, also with `nothing to do`.
5. Wait until the coordinator waits for your input, then press **Start**.
6. Give the coordinator its work. From now on it starts the agents of each role that has a choice with your model.

**Start** does these things on the computer of the space:

- It starts an agent in each empty terminal of a role tab, when that role has a choice. The tab of the coordinator counts too: a second, empty terminal there can get an agent with the coordinator choice. The coordinator opens the other role tabs with the first agent of each role, so a new space has none yet. Terminals with an agent or another program, and terminals outside a role tab, stay as they are.
- It sends the coordinator one line with your choices, when a role other than the coordinator has one. When the same line went out before, it normally sends nothing.
- Instead of that line, it prepares [a handoff](#when-start-prepares-a-handoff) when you chose a coordinator model and the coordinator holds more than 200000 tokens.

It changes no running agent. The app keeps your choices, and the kit stores no role set.

## When Start prepares a handoff

A handoff gives the work of a full coordinator to a new one. **Start** types the handoff command, with your models, into the input of the coordinator and does not press Enter.

Warning: send or remove that command before you update herdr-core or go back to an older version. An older version does not hold it, and a message of another agent can then submit it.

Warning: when the output of **Start** says `"method": "viewer"`, your herdr-core has no `hc type` and holds the command only for `draft_wait` seconds after the last key, 60 by default. After that, a message of another agent or a note of herdr-core goes in behind the command and submits it. Finish or clear the command at once.

1. Look at the terminal of the coordinator. If you had a draft there, the command stands after it: move or delete your draft.
2. Add your own text at the end of the command, if you want.
3. Press Enter. The new coordinator starts with your model and gives your other choices to its agents.

To drop the command instead, clear the input and run `hc type --release <terminal>`, with the address of that terminal. Clearing alone is not enough: until then, messages of other agents to this terminal fail with `draft_held`.

## When Start does nothing or stops

| What you see | What to do |
| --- | --- |
| The coordinator is in a turn or shows a question | Wait for the end of the turn or answer, then press **Start** again |
| The program or a background task of the coordinator changed at that moment | Press **Start** again |
| A handoff command is already in the input | Finish it or remove it, as above |
| `look at the coordinator terminal`, or the result `unknown` | The text can have arrived. Look there before the next **Start** |
| `coordinator tokens unknown, no handoff` | The coordinator still gets your choices for the other roles. For a handoff, use [Copy All](#paste-the-choices-yourself) |
| `more than one possible coordinator` | Right-click the tab of the right one and choose **Set coordinator** |
| A model that this computer does not have | Choose another model. No agent started |
| The message names an account without a login or with 0% left | Sign in, wait for the reset, or choose [another account](#active-accounts). The 5-hour limit counts too, which the footer does not show |
| `the model table is not valid` or `needs a valid model table` | Correct [the table](../skills/herdr/SPAWN.md#model-table). Until then, **Start** starts nothing |
| `spawn.py` stops with exit code 5 later | The coordinator asked for another model than yours. Tell it in words which model you want for this task |

A coordinator that started before this check existed, without a record of its handoff file, can miss your choices. Press **Start** again or repeat the handoff.

## Paste the choices yourself

The window has two buttons that copy a text and start nothing:

- **Copy Subagents** copies one line that starts with `[Herdr app Role models]`. Paste it into the coordinator as a message of yours.
- **Copy All** copies the whole handoff command. It needs a coordinator model in the window and one coordinator in the space that can hand off.

The newest choice counts. It comes before the local file `models.json` and the memory of the coordinator. What you say later about one task or one role wins over it.

## The model keys

| Provider | Keys | Thinking levels |
| --- | --- | --- |
| Codex | `codex/sol`, `codex/astra`, `codex/luna`, `codex/terra`, on the Pi provider `openai-codex`. Your Pi account must have the model | `minimal` to `max`. `codex/astra` (`gpt-6.3-astra`): `low` to `max` |
| Google | `google/neon`, on the Pi provider `google-ai-ultra` (`gemini-4-neon`) | `low` to `xhigh` |
| Google | `google/helium`, on the same provider (`gemini-helium`) | `minimal` to `xhigh` |
| Copilot | `copilot/<id>`: the Copilot models that Pi on this computer lists, without `gpt-6-astra` and `gpt-6.2-astra`. The full edition also leaves out the `claude-` models | `minimal` to `max` |
| Your model table | `table/<harness>/<name>`, for example `table/pi/astra`: [a row of your table](../skills/herdr/SPAWN.md#model-table) | The levels of the row |

- Each role takes only some of these keys. The lists are in `ROLE_MODELS` of `skills/herdr/scripts/role_set.py`.
- For Copilot models, first run `/login` for GitHub Copilot in Pi with the kit profile. Not tested: a role set with Copilot keys and a real Copilot login.
- The core edition takes only keys that run in Pi: `codex/`, `google/`, `copilot/` and `table/pi/`. The window can show more. The program refuses them with exit code 2.

## Active accounts

A model family with more than one account in your model table shows its active account in the window. Choose another one there, or run [`tenant-pi account use`](accounts.md#select-an-account), which also selects the account of new sessions, with the exceptions named there. Then open **Role models** again.

The choice counts for all later starts on this computer, in every space, that follow the active account. Running agents keep theirs. Only you change it: an agent never does. With an older `herdr-role-set`, the window shows the account but no list.

## Reviewer slots

You can choose up to four reviewers. The first is the main reviewer, whose approval a merge needs. With `/council`, all of them review.

**Start** opens a terminal only for the first one. The others go to the coordinator with your choices. Without choices in the app, `/council` takes the slots of `~/.config/herdr-skill/models.json`. See [Reviewer slots](../skills/herdr/SPAWN.md#reviewer-slots) for that file.

## Set coordinator

Right-click a tab and choose **Set coordinator** to make its newest agent the coordinator of the space. Every other coordinator of the space loses that role. An agent with another role and an empty shell never become the coordinator. Without an agent in the tab, nothing changes.
