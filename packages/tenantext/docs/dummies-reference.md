# DUMMIES reports and their switch

[Turn DUMMIES on or off](../../../docs/guides/dummies.md) has the steps.

## The compact report

It is the default form: plain Markdown lines without a table or a code fence.

- A `REPORT <n>` line, or an `OUTCOME` line at the end of the work, gives the result.
- About four item lines follow, without a fixed maximum. Each has a number in brackets, a state word and one short subject.
- `Warning:` lines name risks, failed checks and limits that nobody checked.
- `Next:` lists the actions, each with its actor and any condition, and with a small letter as its label. The first one of each group, yours and the agent's, is recommended. `Next: None.` with a reason says that no safe action or no work is left.
- One to three sentences of prose end the report. Addresses stand in full.

Numbers start at `1` and letters at `a` in every report. After `z` come `aa`, `ab`, up to `zz`, then `aaa`. So a number or a letter means something only inside its report, and a letter names an action, never an item. To answer, write for example `explain item 2` or `do action b`.

## The detailed report

It gives more text. The first paragraph has the result with its proof, and a warning is a quote line. Items with numbers follow in the sections `## ✓ Done`, `## ✗ Failed`, `## » Running`, `## ! Blocked` and `## ? Not verified`. After a `---` line, the actions stand in `## Owner` (`Decide` and `Do`) and `## Agent`, with capital letters from `A` in one sequence over both.

## The actions for you

`Owner decides` or `Decide` asks for your decision. `Owner` or `Do` is a step that only you can do. Two lines below each of these explain the names, and what your answer starts or stops. The second line of a step for you starts with `Only you: ` and says why the agent cannot do it. A command, a push or a message that the agent can send itself is no such step. An `Agent` action gets the two lines only for a short name.

- After the report, the agent asks you about the ready actions in a dialog. It shows only the text of the action, without its condition. A complex decision gets a round of questions instead.
- [The reminder at the end of a turn](../../../docs/guides/end-turn-dialog.md) sends a report back once when these lines are missing, or when no program can read it.
- In Pi, the lines are fainter and start below the first letter of the action.

## The session log

The log is `.local/DUMMIES.md` of the main checkout, also for a worktree. Outside a Git repository, it is a file in the folder `dummies-skill/logs/` of your configuration. Its entries keep the labels `Important`, `Open`, `Next` and `Goal`, in this order, and its tables, in both report forms.

It stays out of commits: the script puts its path into `info/exclude` of the shared Git folder, and writes nothing when Git tracks the file or a rule shows it. [The log document](../skills/coordinator-skills/dummies/LOG.md#the-log-file) names what can still put it into a commit.

You can also ask where the project stands. The agent then answers from the log, also with DUMMIES off.

## The switch

`dummies/scripts/state.py` in `skills/coordinator-skills` does the work of all the commands. It needs Python 3.11 or later and no package.

| Command | What it changes |
| --- | --- |
| `on` | The state file only. It prints the autostart block and the file for it |
| `on --autostart` | Also adds the block of three lines to the instruction file of the agent program |
| `off` | Sets the state to off and removes the blocks. The reports and new log entries end, but `on`, `off`, `status` and a question about the log still work |
| `format compact`, `format detailed` | The form of the report, for all agent programs. No instruction file changes |
| `log on`, `log off` | New entries in the log, for all agent programs |
| `status` | Nothing. It shows the state, the files, the format and the role of the pane |

- **The state file** is `dummies-skill/state.json` in `XDG_CONFIG_HOME`, or in `~/.config` when that variable is not set or is a relative path. It has one value for each agent program, and shared ones for the format and the log. No file means off, with the compact form and the log on. `autostart` lists the files that got the block, and `created` the ones that `on` made. A state file that is a link is refused with exit 3.
- **The instruction file** of Pi is the first that exists of `AGENTS.override.md`, `AGENTS.md`, `AGENTS.MD`, `CLAUDE.md` and `CLAUDE.MD` in the agent directory. When none exists, the script makes `AGENTS.md`.
- **`off` gives your text back.** The instruction file then has the same bytes as before `on --autostart`. A file goes away only when `on` made it. A line of yours that quotes a marker stays, because a marker must be a line of its own. From the list `autostart`, the script uses only absolute paths with a file name that the program loads. It names each other path and does not change it.
- **`off` always turns the state off first.** When it cannot change an instruction file, for example one with a single marker line, it names the file for a repair by hand and ends with exit 4.

The role of a pane comes from Herdr, which the core install does not have. The scripts change no other instruction file and no settings file.

## For maintainers

An agent reads `dummies/REPORT.md` with the rules of both forms, then `COMPACT.md` or `DETAILED.md`. `SYNTAX.md` is for programs: it defines syntax 2 of both forms and when [the next-prompt reader](next-prompt.md) gives no draft. The compact syntax 1 with capital letters and mixed reports give no suggestion. The readers still read the `## Next` block of the detailed syntax 1. No program links an action to an item by its position.

Only the user starts the skill (`disable-model-invocation: true`), so no agent program puts its description into a session. A session learns the state from the autostart block.

The offline tests check the examples of `COMPACT.md` and `DETAILED.md` against syntax 2. Not verified: that models follow the form, how it looks in a live terminal, the commands in a live session, and two rules from the documents of Pi 1.1.0: Pi puts no description of such a skill into a session, and it loads only the first instruction file of its list.
