# The export files

This page is for the author of a program that reads the six files of [`commandr export run`](export.md). They are in `export/` in [the store](reference.md#the-store). Only this command writes there; a reader only reads.

## How to read the files

- **One set.** Each file is whole at every moment, and `health.json` is the last to be replaced. The six belong together only when their `run` is the same. When it differs, a run is putting them in place or was cut there: read them again.
- **Age.** Treat a file as unknown when its `written_at` is missing or damaged, in the future, or more than 10 minutes old. A run that fails leaves the old files, or files with different `run`. This needs a correct clock. Times of other machines can be up to 5 minutes ahead, because clocks differ. A question that is open since a time later than that makes its pane unknown.
- **Reading.** A reading is `{"value", "read_at", "unknown"}`. When `unknown` has a cause, `value` is `null`, and `last` can hold the last known value with its time. No cause means "none" or zero.
- **Doubt.** An empty list means "none" only when `unknown` is `null` and `doubt` is empty. `doubt` names what could hide more, each with its cause: a machine, a pane, `the store`, `the settings`, `the watch` (its state file cannot be used, so the last looks and the quota samples are missing) or `the accounts` (none is in the settings, so a missing one is not noticed).
- **Names.** This machine is `local`. A pane on another machine has the name of the machine before it.

## Fields

| File | Contents |
| --- | --- |
| `spaces.json` | `machines` (a reading each); `spaces`: `key`, `name`, `coordinators`, `panes`, `read_at`, `doubt`, `unknown`; `panes`: `address`, `machine`, `space`, `status`, `asked_at`, `read_at`, `agent`, `role`, `unknown`; `sizes`: `pane`, `machine`, `account`, `tokens`, `doubt`; `scans`: for each machine why its list of sessions is not complete, or `null`. `doubt` at the top names each machine and pane that could hold another space. |
| `queue.json` | `questions`: `id`, `state`, `space`, `machine`, `pane`, `class`, `unread`, `asked_at`, `age_seconds`, with their `doubt`. `requests`, of `commandr tell` and `commandr order-space`: `id`, `kind`, `state`, `at`, `state_at`, `ended`, `until`, `known`, `answered`, `answer_unknown`, `answered_at`. |
| `quotas.json` | `quotas`: `account`, `window`, `left`, `resets_at` and `pace` (`use`, `lasts`, `over_minutes`, `read_at`, `unknown`), with `unknown` and `doubt` for the whole list. |
| `deliverables.jsonl` | The records of `commandr done`. |
| `digest.jsonl` | The lines of `commandr digest add`. |
| `health.json` | `machines`: `answers`, `unknown`, `read_at`, `since`, `last_answer`; `unlisted`: machines with live panes that `hc` knows and the settings do not, so their spaces are not here; `pass` and `watch`: the time of the last one; `copy`: `state`, `copies`, `unusable`, `running`, `newest` (`started_at`, `finished_at`, `files`, `bytes`) and `last_failure` (`at`); `export`: `began_at` and `previous`. |

Each file also has `kind`, `v`, `run` and `written_at`; `spaces.json` and `quotas.json` have `read_at`. A `.json` file is one object. In a `.jsonl` file the first line has these four, `unknown` and the number of `damaged` lines, and each other line is one record. A record that cannot be read, or that has a time in the future, is there as `{"damaged": true, "line": <number>}`, without its text.

### Questions and requests

- The questions are those of the last finished `commandr pass`. A pass that was cut stays `no finished pass` until the next one ends. When the pass is more than 60 minutes old, `questions` is unknown and `last` has the old list.
- `unread: true` means that the last read of the record failed. A `null` as space, pane, class or age is not known.
- `panes` of `spaces.json` also has the status and the time of a question that is open now. It needs no pass.
- `answered` of a request is `null` when nobody could look, and `answer_unknown` has the cause. For a space order the cause is always `not supported`, because its answer comes as a request of its own.
- `ended: null` means that the send has no known end.

### Health

`answers` is `null` when `hc` itself gave no list. `since` is the time of the first run that saw the same without a gap of 10 minutes, so it can be so for longer.

## What the files hold and leave out

The files hold only IDs, numbers, times and fixed words, with two exceptions: the display name of a space, and what you or an agent wrote for `done` and `digest add`. They hold no text of a question, a request or an answer, no alias of an account, no name of a model, no path and no error text. For those, use `commandr fleet`.

- A word of another program becomes `other`: an agent other than `claude-code`, `pi`, `antigravity` and `codex`, and a role that the `herdr` skill does not have.
- The quota windows are `5h`, `7d`, `7d model` for that of one model, and `other`.
- An account has its ID; one that is named after a text of its provider is `agy-other` or `other`. So two rows can have the same account and window.

## Causes

`unknown` and `doubt` hold one of these causes. `commandr queue` prints some of them too.

| Cause | Meaning |
| --- | --- |
| `not supported` | This version has no reader for it. |
| `not configured` | A setting is missing. |
| `no file`, `no session`, `no reply yet`, `no reading`, `no time`, `too few readings`, `no end of the window` | The source is there or can be, but it does not have this yet. |
| `cannot start`, `no answer in time`, `failed`, `cannot be read` | The reading failed. |
| `wrong form`, `time in the future` | The answer or the file is damaged, or its clock is wrong. The whole source is unknown then, not only the damaged part. |
| `not found`, `not connected` | `hc` does not know the machine or the pane, or has no connection to it. |
| `old`, `the window ended` | The last value is too old to count. |
| `the clocks differ` | The clock of that machine differs from the one here by more than 5 seconds. A pass uses that clock to check whether a question there is over. Set the clocks right. |
| `no finished pass` | A `commandr pass` runs or was cut, so the questions could be from two moments. |
