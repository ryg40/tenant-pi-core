# What Herdr and the coordinators read, send and keep

A coordinator is the agent session that talks to you and starts other agents. Every install loads these parts, but most act only in a pane of the Herdr app. [The privacy guide](privacy.md) has the other components, also Commandr.

`<state>` is `HERDR_SKILL_STATE_DIR`, else `herdr-skill` under `XDG_STATE_HOME`, else `~/.local/state/herdr-skill`. `<config>` is `XDG_CONFIG_HOME`, else `~/.config`.

A task that a coordinator gives to another agent goes to the model provider of that agent, which can be another one than your own.

## Where the logs are and how long they stay

| File | Text | How long |
| --- | --- | --- |
| `.local/DUMMIES.md` of the main checkout, or `<config>/dummies-skill/logs/` outside a Git repository | The report of each coordinator session, only [with DUMMIES on](#dummies-log) | Until you delete it |
| `<state>/spaces/core-<space>/tasks.json` | [What you typed](#notes-of-typed-texts), and the tasks of the coordinator | Until the first write 7 days after a task was collected or stopped, or 14 days after a text was closed. An open row: no limit |
| `~/.local/state/commandr/goals/` | [The goal](#goal-of-the-owner) | No limit |
| `<state>/spaces/core-<space>/tasks/<key>/` | [The prompt and the output](#herdr-watch) of each wait in the Herdr app | Until the first write to the ledger 7 days after the task was collected or stopped. An open task: no limit |
| `herdr-watch-<random>` in the temporary folder | The prompts of waits in Pi, and without the ledger also the output | The kit does not delete it |

Each agent program also keeps its own session files, Pi in the folder `sessions` of the profile. The output that a wait gives to an agent is then also in the session file of that agent.

## herdr-watch

- **Reads:** in the terminal interface, at the start of a session and every 10 seconds, the watch records of its own pane in `<state>/watches/`. A coordinator also reads its task ledger. A wait reads the session file of the other agent, and its screen when there is no reply.
- **Sends:** no request of its own. But the end of a wait starts a turn of the model, so this text goes to the model provider of the session: the first 12,000 characters of the output, the last 2,000 of the errors, the pane and the paths of the files. Without a reply, the output can hold up to 4,000 characters of the screen of the other pane.
- **Sends at a start:** the start of a researcher or a scout, and `resources.py`, can check the addresses that you wrote into `<config>/herdr-skill/resources.json`, to see if they answer. The prompt of such an agent holds the names, hints and file paths of your entries.
- **Keeps:** [the prompt, the output and the full reply](../../packages/tenantext/docs/herdr-watch.md#files) of each wait, in the folders of [the table](#where-the-logs-are-and-how-long-they-stay). It removes a watch record when its process is gone, or when it is more than 10 minutes over its time limit.
- **Switch off:** `/resources`. The files stay. This does not stop the waits that an agent runs in a shell.

## DUMMIES log

- **Keeps:** with DUMMIES on, an entry for each coordinator session in [the log on this computer](#where-the-logs-are-and-how-long-they-stay).
- **Sends:** nothing, until you run `share.py on` in the checkout of a project; see [what sharing sends](#what-sharing-the-log-sends). An agent that runs `page.py recent` sends the text to its model provider.
- **Switch off:** `state.py log off` stops new entries and keeps the file. [Turn DUMMIES on or off](dummies.md) has all switches.

### What sharing the log sends

Sharing is a trial and off by default.

- **Reads:** the log, `share.json` in `<config>/dummies-skill/share/`, the token file that it names, the file `dummies-share` in the shared Git folder, and the Git remotes of the project.
- **Sends:** each entry that comes into the log after `on`, to the private Forgejo repository that you chose. An entry has your text, the agent, the model, the session ID and the name of the computer. The script also fetches the entries of the other computers. The token goes only to the host of the saved address: the script follows no redirect and uses no proxy.
- **Keeps:** the settings without the token, and copies of the sent and fetched entries, in `<config>/dummies-skill/share/` (files `0600`, folders `0700`), with a `.gitignore` against a Git checkout around that folder.
- **Switch off:** `share.py off` removes the settings of the project and its ID in `dummies-share`, and keeps the copies.
- **Limits:**
  - The log refuses an entry with text that looks like a credential, also without sharing. This check finds forms, not meanings.
  - Sharing refuses a repository that is not private, and one that is a Git remote of the project.
  - It does not see Actions, mirrors or webhooks of the log repository. Leave them off.
  - Each person with access to the repository can read the entries. So can each agent that runs `page.py recent`.

## Notes of typed texts

Warning: a secret that you type goes in clear text into the task ledger.

- **Reads:** in a coordinator pane of the Herdr app, `duty.py` of the `herdr` skill gets each prompt that you type and each answer in a question dialog. It does not get a command of Pi or an extension, a shell command with `!`, or input outside of the terminal interface. It leaves out an input that is one message of another agent. In doubt it keeps the whole input.
- **Sends:** nothing itself. An agent that runs `duty.py list` sends the text to its model provider. Each agent pane of the space can run it, also a task pane with another provider.
- **Keeps:**
  - Up to 4,000 characters of each text, in clear text, in `<state>/spaces/core-<space>/tasks.json` (mode `0600`). `duty.py sort` without `--text` copies the text into a second row.
  - For a dialog: the question, your choices, your own text and the note. For a cut text: also its length and the path of the transcript.
  - For a text that got no row: a note without the text in `missed-words/` beside the ledger, with the time, the pane, the cause and the path of the transcript. `duty.py close` removes it.
- **Switch off:** `duty.py notes off`, see below.

### Switch the notes off

The notes are on until you switch them off. Run this in the folder of the kit, in any shell:

```bash
python3 packages/tenantext/skills/herdr/scripts/duty.py notes off
```

The notes stop at once, for each agent program and each space of your user on this computer. No session needs a restart. `notes` alone shows the state.

`notes on` starts them again, but only for a coordinator in a terminal that is created later: hand the work over, or open a new terminal. A terminal that was there before `notes on` stores nothing until it ends. To restart the agent program in it is not enough. So a text that you typed while the notes were off is not stored later.

- **What stops:** no typed text and no dialog answer goes into the ledger, and no note comes into `missed-words/`. A text that you send directly before `notes off` can be lost for the ledger too.
- **What goes on:** a coordinator can still write a decision or a next step into the ledger in its own few words. The kit tells it not to copy your words, and to ask you when it is not sure what you said. No program checks that.
- **What stays:** the notes that are there, until you [remove them](#remove-the-notes). What you type is also in the session files of the agent program, can be in the handoff file that a coordinator writes for the next one, and is in Pi in [the recall](privacy-memory.md#cross-session-recall). This switch does not change them.
- **The switch:** `<state>/duty-notes.json`, beside the ledgers, holds the state and the time of the last change. Do not delete it: without the file, the notes are on, also in terminals that are there. A shell or session with another `<state>` has another ledger and another switch.
- **A switch that cannot be read:** no text and no note in `missed-words/` is stored, because you could have switched the notes off. `duty.py list` names the cause. `notes on` or `notes off` repairs it.

In Pi, you can also switch off all of `herdr-watch` with `/resources`.

### Remove the notes

A closed note leaves the ledger 14 days after its close, at the next write. To remove all notes of a space now:

1. Find the space: each folder `<state>/spaces/core-<space>` is one.
2. Run this in the folder of the kit, with the name of your space in place of `<space>`.

   Warning: this deletes the notes for good, also the open ones and the rows that a coordinator sorted from them. Like each write of the ledger, it also removes what is past its time: tasks that ended more than 7 days ago with their files, and rows that were closed more than 14 days ago.

   ```bash
   cd packages/tenantext/skills/herdr/scripts
   python3 -c '
   import sys
   from _common import ledger_update
   def remove(data):
       rows = data.get("duties", {})
       for name in [name for name, row in rows.items() if row.get("auto")]:
           del rows[name]
   ledger_update(sys.argv[1], remove)' '<space>'
   ```

3. Delete the files in `<state>/spaces/core-<space>/missed-words/`.

Other rows that are not past their time stay, also when a coordinator repeats your words in one. So do the session files.

## Goal of the owner

- **Reads:** the Pi module `goal` and `handoff.py` of the `herdr` skill read the text of a `/goal`. It goes into the prompts of the session that holds it, and so to its model provider.
- **Sends:** nothing itself. A handoff gives the goal to the new coordinator, and can print an old goal in the old pane.
- **Keeps:** one file for each space or session in `~/.local/state/commandr/goals/`, or under `XDG_STATE_HOME` (mode `0600`). `space-<space>.json` is the goal of a coordinator space: the text, its state and times, and the session and terminal of its holder.
- **Switch off:** [`/goal clear`](goal.md) ends the goal. Its text can stay in the file until the next goal of the same space or session.

## Context limit of a coordinator

- **Reads:** the Pi module `goal` reads `<config>/herdr-skill/handoff.json`, the context size of the session, the labels of its terminal and the records of `handoff.py`.
- **Sends:** nothing itself. Its message starts one more turn of the model.
- **Keeps:** one file for each session with a token count in `<state>/handoff-limit/` (mode `0600`).
- **Switch off:** delete `handoff.json`.

## Coordinators before a handoff

`handoff.py` writes the label `skill.before` on the terminal of the new coordinator, in a terminal of herdr-core. The label holds the session IDs and the paths of the session files of up to 20 earlier coordinators. Each program that can use `hc` on this computer can read it.
