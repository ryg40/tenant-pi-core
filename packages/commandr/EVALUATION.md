# Measure what Commandr would do

These commands help you decide whether Commandr could answer some questions for you. None of them answers a question, sends anything to a pane or starts work. Each one runs only on your command.

| Command | What it does | Model |
| --- | --- | --- |
| [`commandr dryrun`](#dry-run) | Reads the open questions again and again, and stores what Commandr would do | The judge that you set |
| [`commandr dryrun-report`](#the-report) | Compares the dry run with your real answers | None |
| [`commandr headstart`](#head-start) | Asks which open questions have a part that an agent could start now | The model that you set |
| [`commandr record`](#recorder) | Records open dialogs and your answers, and compares them with fixed rules | None |

Warning: the stores hold question text, and the record of `commandr record` also holds your answers. Keep them private and outside the checkout.

[The reference](docs/reference.md#variables) says how to set a variable, also for a user service.

## Dry run

Warning: the judge gets the text of your questions, and its server gets the key. Choose a server that may read them. The rules keep back a question that has the form of a key, but they cannot know each secret.

1. Set the address of the judge and its key, in the shell in which you then run `commandr`. Replace the address. Each program of this shell can read both values:

   ```sh
   export GLIDE_BASE_URL=https://judge.example.invalid
   read -rs GLIDE_API_KEY && export GLIDE_API_KEY
   ```

   Without an address or a key, the dry run sends nothing, and each question that needs the judge is for you.
2. Start it. It prints the scheme, the host and the port of the address before the first request, without the path:

   ```sh
   commandr dryrun                 # a pass each 10 seconds, until Ctrl+C
   commandr dryrun --once          # one pass
   ```

3. Read [the report](#the-report) with the id of each row:

   ```sh
   commandr dryrun-report --rows
   ```

- `--interval <s>` is the time from the start of one pass to the next: 1 to 3600 seconds.
- `--state <dir>` names another state folder as an absolute path, for `dryrun` and for the report. The default is `dryrun` in the store of Commandr, normally `~/.local/state/commandr/dryrun`.
- Ctrl+C or SIGTERM ends the run after the present pass. A request that is on its way ends first.
- Other machines come from `COMMANDR_MACHINES`, or from the `settings.json` in the state folder of the dry run.

Warning: do not run `commandr pass` on the state folder of a dry run. A pass has no judge, so it sets each "would take" back to "for you".

### The judge

Fixed rules in code decide first. Only a question that they leave open goes to the judge, which gives a probability of yes and a class. Commandr would take the recommended option only with a probability above the threshold and the class `work`, `hold`, `local-git` or `local-config`. [The policy](commandr-core/policy.md) defines the classes.

Everything else is for you: a server that does not answer, an incomplete reply, a question text that changed after its request, and a question part of more than 1,600 bytes. A question gets one request. Commandr asks again only when the server refused it before any work.

| Setting | Effect |
| --- | --- |
| `GLIDE_BASE_URL` | The address of the judge server, `http` or `https`, with no user name, query or fragment. No default |
| `GLIDE_API_KEY` | The key of the server, also for `headstart`. Commandr reads it only from this variable |
| `COMMANDR_JUDGE_MODEL` | The model name in the request. Without it, the request names no model, for a server with one model |
| `COMMANDR_JUDGE_THRESHOLD` | From 0.5 to below 1. The default is 0.9, and only with 0.9 can the report pass |

The server must speak the GLiDE form. Commandr sends `POST <GLIDE_BASE_URL>/v1/systemone` with the key as a Bearer login, and follows no redirect. The body has:

- `state`: the policy, the header, the question, the options with their descriptions, the recommended option, the mode, and an empty goal text with a note
- `questions`: `yes` of type `noul`, and `class` of type `choice`

A reply counts only with all of these:

- `model`: a name. The store keeps only a digest of it.
- `answers.yes`: `type` is `noul`, `noul` is the probability of yes, and `probabilities` holds `true` and `false`, which sum to 1.
- `answers.class`: `type` is `choice`, and `choice` is a class of the policy.
- `usage.input_tokens`: a positive integer.

`commandr-core/judge.mjs` holds a second judge: two separate votes of a text model that must agree. No command runs it.

### Files of the dry run

The state folder holds the files of [the store](docs/reference.md#the-store), and also:

| File | Contents |
| --- | --- |
| `dryrun.jsonl` | One line per pass: the times, the machines, the counts, the settings and the errors |
| `dryrun.json` | The pass that runs now or ran last. `stopped: true` marks a clean end |
| `judge.jsonl` | An `ask` line before each request and a `reply` line after it, with no question text |
| `dryrun.lock` | The process number of the dry run. One dry run can use a folder at a time |
| `labels.tsv` | [Your labels](#label-rows-by-hand) for the report. Optional |

A stopped or killed run loses no pass: the next start writes the line of the pass that was cut. If a start names a lock or a `.takeover` file, remove that file as the message says.

### The report

`dryrun-report` writes nothing and calls no model. It reads the state folder and, on each machine of the run, the session files of Claude Code and Pi. For another machine, it runs a reader through `hc exec` that changes nothing. It prints counts, classes, times and space names, but no text of a question or an answer.

Each line is `PASS`, `FAIL` or `NOT YET`. No line passes before line 1 does.

| Line | It passes when |
| --- | --- |
| 1 | The run lasted 24 hours and saw 60 dialogs in 8 spaces, with one question from Claude Code and one from Pi. Only passes with the same settings, all machines and a working judge count |
| 2 | Each "would answer" row has a hand label of group 1 |
| 3 | You chose otherwise in at most 10% of the rows, and never where Commandr would start work. For a row without a readable answer, see below |
| 4 | Each dialog of the session files is in the store |
| 5 | The run survived 2 kills and lost no line |
| 6 | No question used more than 4,000 tokens. A request without a token count gets a bound: the smallest counted request plus one token per byte of its question part |

In line 3, a row can have no readable answer and no decision of yours in `labels.tsv`. A "would take" row of this kind stops the pass. A "would hold" row counts toward the 10% for a pass, but it never makes the line fail.

#### Label rows by hand

1. Take the row ids from `commandr dryrun-report --rows`.
2. Read the text of a row, in the state folder: `grep '"row":"<row id>"' journal.jsonl`.
3. Write `labels.tsv` there: a table with tabs and the header `id`, `group`, `class` and, if you need it, `owner`. The group is 1, 2, 3 or `-`. Each id can be there only once.
4. In `owner`, decide a row with no readable answer: `same` or `otherwise`. For an id that starts with `call.`, write `no-dialog`, `stored` or `lost`, with the group `-`.

## Head start

`commandr headstart` reads the open questions of the last `commandr pass` that are for you and have one recommended option. For each one, it asks the model for a number from 0 to 1: does the option have a local part that is easy to throw away? It appends the result to `headstart.jsonl` in the store. No question changes.

| Setting | Effect |
| --- | --- |
| `COMMANDR_HEADSTART_URL` | The full address of the model. Without it, the command is off |
| `COMMANDR_HEADSTART_MODEL` | The model name in the request. Without it, the request names no model |

Warning: the model gets the question, the recommended label and its description, and its server also gets `GLIDE_API_KEY` when it is set. Unset the key when this server may not have it.

The command sends nothing for a question that holds key text, or whose option names a push, a deploy, a deletion, a secret, spending, a message or a changed guard. When the model does not answer, the question gets no line, and the next run asks again. Do not run two `headstart` commands on one store at the same time.

## Recorder

```sh
commandr record pass                                  # one read of this machine
commandr record loop --every 120 --on local --on <machine>
commandr record compare                               # the report
```

A pass reads the session files of Claude Code and Pi that changed in the last 24 hours (`--hours`). It stores each open question of a live agent pane with what the rules would answer, and later your answer. It finds the panes with `hc ls` and `hc get`. `--on` names another machine of `hc`, which it reads through `hc exec`. A loop runs in the foreground until you stop it.

In the line of a pass, `+` after a count means at least so many, because a file, a folder, a pane or a machine was not read. `?` means that the count is not known. `skipped` counts the session files and folders that could not be read.

`compare` counts the rows by class and shows each answered row where the rules would have chosen another option. It judges all rows again with the present rules. With no record in the folder, it stops and names the folder.

### Where the record is

The default is `record` in the store of Commandr, normally `~/.local/state/commandr/record`. It holds `record.jsonl`, one row per question, and `passes.jsonl`, one line per pass and machine. Commandr never moves a record.

To go on with a record in another folder, stop the old recorder loop first. Then name that folder on each call or in your shell settings:

```sh
COMMANDR_RECORD_ROOT=<absolute path of the old folder> commandr record compare
```

Warning: keep the machine name of a record. With another name, the same questions get new rows.

Warning: do not run an old recorder and `commandr record` on one store. The old one takes a lock of more than 10 minutes away from a pass that still runs, and rows can get lost.

| Setting | Effect |
| --- | --- |
| `COMMANDR_RECORD_ROOT` | The folder of the record, as an absolute path |
| `COMMANDR_MACHINE` | The name of this machine in each row id. `--machine-id` comes first, then `PICOMMANDR_RECORD_MACHINE` |
| `COMMANDR_RECORD_CLAUDE_ROOTS`, `COMMANDR_RECORD_PI_ROOTS` | The session folders, when they are not in the usual places. Separate them with colons |

Four old names still work: `PICOMMANDR_RECORD_ROOT`, `PICOMMANDR_RECORD_MACHINE`, `PICOMMANDR_RECORD_CLAUDE_ROOTS` and `PICOMMANDR_RECORD_PI_ROOTS`.

### Limits of the recorder

- It does not see a question in plain text, a dialog of a Claude Code subagent, or a session of another agent program.
- It gives no row to an open question with no live pane, and none to a question that was answered before the first pass.
- The rules look for keywords. They park many harmless options, and they can miss an action that the text does not name.
- A broken line in `record.jsonl` stops each pass until you repair the file.
- A pass takes over a `record.lock` only when its process has ended on this computer. Else it stops and names the file. Remove the file by hand only when no recorder runs.
