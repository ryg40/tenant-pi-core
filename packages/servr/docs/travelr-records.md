# Travelr records and page data

This page is the reference of the Travelr store, for its maintainer: the files, the job, the record, the rules that make `page.json`, the settings, and the commands. [The Travelr page](travelr.md) has the steps for a user.

- `packages/servr/server/travelr_records.py` holds the store, the check of a record, and the fold that makes `page.json`.
- The code decides each fact: times, hosts, names of repositories, Git references, links, numbers, and the proof of a stage. The model gives only judgments: the outcome line, the workstream, the stage with its evidence, the milestone, the initiative, the proposed issue links, and the next step.
- A record is never changed after it is stored.

## Store layout

The store is `~/.local/state/tenant-servr/travelr/`, or `$XDG_STATE_HOME/tenant-servr/travelr/` when that variable holds an absolute path. The folders have mode 0700 and the files 0600. The code refuses a symlink at the folder or at a file.

| File or folder | What it holds |
| --- | --- |
| `records.jsonl` | One line for each accepted session: `sessionKey`, `repo`, `host`, `endedAt`, `record`, `evidenceEvents` (the events that the record names), `issueMentions` (the issue numbers that the code found), and `writtenAt` |
| `failed.jsonl` | One line for each rejected session: `sessionKey`, `repo`, `host`, `endedAt`, `rules`, and `writtenAt` |
| `initiatives.json` | Your initiatives, a list of `id`, `name`, and `goal`. The code writes [the default list](#the-default-initiatives) when the file is missing and never changes one that exists |
| `issues.json` | The issues of each repository with a tracker (`schemaVersion` 1), with `readAt` (the last good read), `lastAttemptAt`, `lastError`, and `lastErrorAt` |
| `issue-jobs.json` | The answers of [the checks and drafts](#issue-drift-checks-and-read-only-drafts), the failed keys, and the calls of the day (`schemaVersion` 1) |
| `prompt-known.json` | The list of workstreams and initiatives of the repeated part of the prompt (`schemaVersion` 1). It only saves tokens, and you can delete it |
| `page.json` | The data of the page (schema version 3) |
| `jobs/<name>.json` | The waiting jobs on the computer of servr. `<name>` is made of the session key and 12 characters of its SHA-256. A job goes away when its record is stored |
| `jobs/failed/<name>.json` | The jobs whose answer broke the rules two times, or one time before the second call failed. `servr travelr retry` takes them |
| `jobs/bad/<name>.json` | Broken job files, moved aside so that they do not stop the queue: not valid, too large, or a symlink |
| `outbox/<name>.json`, `outbox/<name>.remote` | The jobs that wait for another computer, and the value of `remote` from the time when the job was made |
| `outbox/rejected/<name>.json` | The jobs that the other computer refused (exit 4). Also a job of an agent program that this edition does not have: it is not sent, and `<name>.reason.txt` beside it has the reason |
| `seen/<name>` | An empty file for each session that has a job, or that was left out as a task or a short session |
| `lock` | The lock of each short write and of a fold |
| `runner.lock` | The lock of one `run`, `retry`, or `issues`. A `put` never waits for it |

The code appends to `records.jsonl` and `failed.jsonl` one whole line at a time. It writes each other file, and each change of an earlier line of `failed.jsonl`, as a temporary file that then takes the place of the old one.

The runner writes a new `prompt-known.json` when the file is missing or broken, names an unknown workstream, has other initiatives than the store, or misses 20 or more recent workstreams in their present form.

### The default initiatives

[`travelr_initiatives.default.json`](../server/travelr_initiatives.default.json) has them, with name and goal: `local-server`, `herdr-workflow`, `portable-releases`, `memory-knowledge`, and `secrets-security`. A session record cannot add one.

## Job input

The computer of the session writes a job with the facts of the session. The runner, on the computer of servr, completes it.

### Which sessions get a job

`servr travelr job` takes the sessions of the same agent program and the same repository. A session counts when it did not change for 5 minutes, is at most 3 days old, is not the one that starts, and has no file in `seen/`. One run writes at most 3 jobs. The code removes text that looks like a login before it writes a job.

Git decides which repository a session belongs to, from the folder that the session names, after it resolves links. The main checkout, a worktree, and a folder inside one count as the same repository. The folder is the `cwd` in the header of a Pi session.

- A repository of its own below the main checkout, for example a clone in `.local/` or a submodule, is another project.
- When the folder is gone, Git looks from the nearest parent folder that exists. So a session of a removed worktree outside the checkout is not taken, and one of a deleted clone inside the checkout is.
- Without Git, only the sessions of the start folder itself count.
- A session that names no absolute folder, or whose folder gives an error in Git, is not taken. It gets no file in `seen/`, so its own project can still take it.

#### Jobs for another computer

A waiting job goes only to the computer that `remote` named when the job was made, compared as exact text. After a change of `remote`, the older jobs stay in `outbox/`. They go out when `remote` has the old value again. A waiting job keeps its destination, also when its session is found again.

A job without a `.remote` file, from an earlier version, or with one that cannot be read, is not sent. [A job that does not go out](travelr.md#a-job-that-does-not-go-out) has the steps.

### The job file

```json
{
  "schemaVersion": 1,
  "sessionKey": "workstation:pi:8061bbb8",
  "repo": "example-repo",
  "host": "workstation",
  "endedAt": "2026-11-28T20:00:00Z",
  "outcome": "**OUTCOME** Rename fix merged after review",
  "events": [
    {
      "id": "E41",
      "type": "merge",
      "text": "Merged topic/rename into main",
      "integration": true,
      "ref": "merge !42",
      "href": "https://tracker.example/org/example-repo/pulls/42"
    }
  ],
  "harness": "pi",
  "createdAt": "2026-11-28T20:10:00Z"
}
```

| Field | Rule |
| --- | --- |
| `schemaVersion` | `1` |
| `sessionKey` | `<host>:<harness>:<session id>`, one line |
| `repo` | The last part of the path of the main checkout, also for a worktree |
| `host` | The short host name |
| `endedAt` | The time of the last entry of the transcript, in ISO 8601 and UTC |
| `outcome` | The last message of the agent when it is a report or an outcome of the skill `dummies`, up to 1,500 characters. Else `null` |
| `events` | At most 200 events in the order of time, with [the event types](#the-events). Each `text` is one line of at most 300 characters, all together at most 32,000. No raw output of a tool is in an event |
| `harness` | The agent program: `pi` |
| `createdAt` | The time when the job was made, in ISO 8601 and UTC |

### The events

An event has an `id` that occurs one time, a `type`, and a `text`. The types are `owner`, `report`, `commit`, `merge`, `push`, `tag`, `check-failed`, and `pane`.

- A `merge` also needs `integration`, `true` or `false`: whether the merge is on the integration branch.
- A `commit`, `merge`, or `tag` can have `ref` and `href`.

### The full job input

`check_record(record, job)` and `add_record(record, job)` take this object. It has the fields of the job file without `harness`, `createdAt`, and `schemaVersion`. The runner adds these three:

```json
{
  "workstreams": [
    {
      "id": "rename-servr",
      "title": "Rename local server",
      "purpose": "Move the server and store to their final names",
      "stage": "in progress",
      "initiative": "local-server"
    }
  ],
  "initiatives": [
    {"id": "local-server", "name": "Local server and its pages"}
  ],
  "openIssues": [
    {"number": 42, "title": "Finish local server rename"}
  ]
}
```

| Field | Rule |
| --- | --- |
| `sessionKey`, `repo`, `host`, `endedAt`, `outcome`, `events` | As in the job file. `endedAt` needs a time zone |
| `workstreams` | The known workstreams, each with an `id`: all of this repository, and those of other repositories that changed in the last 14 days. Also an older one that `prompt-known.json` still lists |
| `initiatives` | The initiatives, each with an `id` |
| `openIssues` | Up to 40 of the newest open issues of the repository without a workstream, each with a whole `number` and its title. Without issue data, an empty list |

## Session record schema

```json
{
  "schemaVersion": 1,
  "sessionKey": "workstation:pi:8061bbb8",
  "kind": "work",
  "outcome": "Rename fix merged after three review rounds",
  "workstreams": [
    {
      "ref": "rename-servr",
      "newTitle": null,
      "newPurpose": null,
      "stage": "merged",
      "stageEvidence": ["E41"],
      "milestone": "Rename merged into main",
      "milestoneEvidence": ["E41"],
      "initiative": "unchanged",
      "issueLinks": []
    }
  ],
  "nextStep": "Cut over both hosts to servr"
}
```

### Validation rules (`check_record`)

A record that breaks one rule is rejected as a whole. No field has a default, and an unknown key breaks a rule. Each broken rule names its field.

| Field | Rule |
| --- | --- |
| `schemaVersion` | The whole number `1` |
| `sessionKey` | The one of the job |
| `kind` | `work` or `no-change`. With `no-change`, `workstreams` is empty |
| `outcome` | 1 to 12 words |
| `workstreams` | 0 to 4 objects, each for another workstream. At most 2 are new |
| `workstreams[].ref` | An `id` of the job, or `null` for a new workstream |
| `workstreams[].newTitle` | For a new workstream, 2 to 6 words with at least one ASCII letter or digit. Else `null` |
| `workstreams[].newPurpose` | For a new workstream, 4 to 20 words. Else `null` |
| `workstreams[].stage` | `idea`, `planned`, `in progress`, `merged`, `released`, `parked`, `dropped`, or `unchanged` |
| `workstreams[].stageEvidence` | 1 to 3 event IDs of the job. With `unchanged`, 0 to 3, normally none |
| `workstreams[].milestone`, `milestoneEvidence` | Both `null`, or 3 to 14 words with 1 to 3 event IDs of the job |
| `workstreams[].initiative` | An `id` of the job, `unsorted`, or `unchanged` |
| `workstreams[].issueLinks` | 0 to 5 objects with `number`, an open issue of the job, and `evidence`, one event ID of the job |
| `nextStep` | 2 to 16 words, or exactly `unknown` |
| Each text | Has no `http` in any case, no `<`, no line break, and no control character |

### Write and retry rules (`add_record`, `mark_failed`)

- `add_record` checks the record first. With a broken rule, it writes nothing and returns the list of the broken rules.
- A second record for a `sessionKey` is refused.
- When a failed session succeeds later, its record goes into `records.jsonl` and its line out of `failed.jsonl`.
- `mark_failed` writes or updates one line for a `sessionKey` in `failed.jsonl`. It refuses a session that has a record.

## Fold rules (`page_data` and `write_page`)

The fold reads `records.jsonl` by `endedAt`, the oldest first, and for the same time in the order of the file. With `failed.jsonl`, `initiatives.json`, `issues.json`, and `issue-jobs.json`, it makes this object:

```json
{
  "schemaVersion": 3,
  "generatedAt": "2026-11-28T21:00:00Z",
  "staleIssueDays": 14,
  "sessions": [
    {
      "sessionKey": "workstation:pi:8061bbb8",
      "endedAt": "2026-11-28T20:00:00Z",
      "repo": "example-repo",
      "host": "workstation",
      "outcome": "Rename fix merged after three review rounds",
      "state": "ok",
      "source": {"kind": "merge", "label": "merge !42", "href": "https://tracker.example/org/example-repo/pulls/42"}
    }
  ],
  "initiatives": [{"id": "local-server", "name": "Local server and its pages", "goal": "servr, artifactr, Walkr, Memory, Travelr"}],
  "workstreams": [
    {
      "id": "rename-servr",
      "title": "Rename local server",
      "purpose": "Move the server and store to their final names",
      "stage": "merged",
      "stageNote": null,
      "initiative": "local-server",
      "repos": ["example-repo"],
      "milestone": "Rename merged into main",
      "milestoneDate": "2026-11-28T20:00:00Z",
      "milestoneSource": {"kind": "merge", "label": "merge !42", "href": "https://tracker.example/org/example-repo/pulls/42"},
      "nextStep": "Cut over both hosts to servr",
      "updatedAt": "2026-11-28T20:00:00Z",
      "issues": []
    }
  ],
  "repos": [{"name": "example-repo", "lastSessionAt": "2026-11-28T20:00:00Z", "unsortedIssues": [], "issuesReadAt": null, "issuesState": "no-tracker", "issuesError": null, "issuesErrorAt": null}],
  "proposedUpdates": []
}
```

### The workstreams

| Field | Value |
| --- | --- |
| `id` | The `ref`, or for a new workstream its title in lower case with one `-` between the words, only ASCII letters and digits. When that `id` exists, the record joins the existing workstream, which keeps its title and purpose |
| `stage`, `stageNote` | By [the stage rules](#the-stage-rules) |
| `initiative` | An `id` of `initiatives.json`, or `unsorted`, also for an unknown one. `unchanged` keeps the present one, at first `unsorted` |
| `repos` | The repositories of all sessions that named the workstream, in the order of the first one |
| `milestone`, `milestoneDate` | The text of the newest record with a milestone, and the `endedAt` of its session |
| `milestoneSource` | From the first event of the evidence. A `commit`, `merge`, or `tag` with `ref` and `href` gives `commit`, `merge`, or `release` with that label and link. Else `{"kind": "session", "label": <sessionKey>, "href": ""}` |
| `nextStep` | The one of the newest session that named the workstream, or `unknown` |
| `issues` | By [the link rules](#link-rule-and-stale-marks-code-only) |

### The stage rules

A stage counts only when at least one event of its evidence proves it:

| Stage | Event that proves it |
| --- | --- |
| `idea`, `planned` | `owner` or `report` |
| `in progress` | `commit` or `pane` |
| `merged` | `merge` with `integration: true` |
| `released` | `tag`, or a `push` whose text has `tag`, `tags`, or `refs/tags/` |
| `parked`, `dropped` | `owner` |

- The stages go forward in the order `idea`, `planned`, `in progress`, `merged`, `released`.
- A stage goes back only to `parked` or `dropped`, or from `merged` or `released` to `in progress` with a `commit` in the evidence.
- Any other claim changes nothing and sets `stageNote` to `stage claim not proven`. The next good claim clears the note.
- A new workstream starts as `idea` when its stage is `unchanged` or not proven.

### The sessions and the repositories

- `sessions` has the accepted sessions (`state` `ok`) and the failed ones (`state` `update failed`, an empty `outcome`, no `source`), the newest first. The `source` is the first `commit`, `merge`, or `tag` with `ref` and `href` in the evidence of the milestone, then of the stage. Else it is the session itself.
- `repos` has each repository of these sessions, the newest first. `lastSessionAt` is its newest session.
- A repository also has `unsortedIssues`, `issuesReadAt` (the last good read), `issuesState`, `issuesError` (a short reason without a secret), and `issuesErrorAt`, or `null` where there is none. An older `page.json` without the last three still works.

| `issuesState` | The line on the card of the repository |
| --- | --- |
| `ok` | `Issues read <age>` |
| `no-token` | `Issues are not read: no token` |
| `no-tracker` | `Issues are not read: no tracker setting` |
| `not-read` | `Issues are not read yet` |
| `error` | `Last read failed · issues read <age>`, or `Last read failed` without an earlier good read |

An issue number is a link only when its `href` is valid.

## Tracker issues, links and stale marks

`packages/servr/server/travelr_issues.py` reads the issues of each repository that has a processed session and an entry in `travelr.trackers`. Travelr writes nothing to a tracker. [Read the issues of a tracker](travelr.md#read-the-issues-of-a-tracker) has the steps.

### The token and the requests

- **The token file** is `~/.config/tenant-servr/tracker-token`, or below `$XDG_CONFIG_HOME`. `travelr.trackerTokenFile` names another absolute path. The reader opens it only for a read of the tracker, and the web server never does. The token goes into no log, no file of the store, and no error.
- **The check.** The file must be a regular file of your user with mode 0600 or 0400, not a symlink and not empty, without spaces or control characters in the token. Else the reader refuses it, and the error names the path and `chmod 600 <path>`.
- **Without the file**, the reader sends nothing.
- **The requests** are only `GET`, with `Authorization: token <value>`, and go only to the scheme, host, and port of the `api` address. The reader follows no redirect.

| What it reads | Request | Limits |
| --- | --- | --- |
| All open issues | `<api>/issues?state=open&type=issues&limit=50&page=<p>`, until a page is empty | 20 pages. Pull requests are left out |
| An issue that a record names and that is not in the open list | `<api>/issues/<n>` | 100 issues. A 404 and a pull request are ignored |

Each request has 20 seconds and 4 MiB, and all requests of one repository together 120 seconds.

An issue is stored with these fields:

| Field | Value |
| --- | --- |
| `number`, `state`, `comments`, `repo` | As in the tracker. `state` is `open` or `closed` |
| `title` | One line of at most 200 characters |
| `bodyExcerpt` | The first 1,200 characters of the text as one line, or empty. It stays in `issues.json` and never gets into `page.json` or a job. It goes to the model only in [the checks and drafts](#issue-drift-checks-and-read-only-drafts) |
| `labels` | At most 20 names |
| `updatedAt` | In ISO 8601 and UTC |
| `href` | The `html_url` of the tracker, only with `https`, or `http` on a loopback address, and the host and port of `api`. Else empty |

After an error of the tracker, the last issues and `readAt` stay, the error is stored in `lastError` and `lastErrorAt`, and the reader goes on with the next repository.

### Link rule and stale marks (code only)

The code finds issue numbers in the `commit`, `merge`, and `report` events of a session. A session links only issues of its own repository, and a number that is not in the stored issues links nothing.

- Each of these events matches `#<n>`, without a letter or a digit directly before the `#` or after the number: `(?<![^\W_])#([1-9][0-9]{0,6})(?![^\W_])`.
- A `report` also matches the words `issue <n>` and `ticket <n>`, in any case: `(?i)(?<![^\W_])(?:issue|ticket)[ \t]+([1-9][0-9]{0,6})(?![^\W_])`.
- An older record without `issueMentions` is searched in its `evidenceEvents`. The file stays as it is.

| Link | When |
| --- | --- |
| `linkKind: "code"` | An event names the number, and the record moved exactly one workstream. So one issue is not linked to work that it does not belong to. Of several sessions, the newest wins |
| `linkKind: "proposed"` | The model proposed it in `issueLinks`, and no code link exists. It never makes a stale mark |
| None | An open issue goes into `unsortedIssues`, the newest `updatedAt` first, then the highest number. A closed one is left out |

Only an open issue gets a stale mark, and only the first that fits:

| Mark | When |
| --- | --- |
| `merged` | A `merge` with `integration: true` in a session of the repository names `#<n>`. The mark has the merge as `evidence`. The stage of a workstream alone never sets it |
| `drift` | The issue has a code link and a `bodyExcerpt`, its workstream has a milestone, and the model said that the text no longer fits. The reason is `the text no longer fits the work`, `detail` is the answer, and `evidence` the source of the milestone |
| `inactive` | `updatedAt` is at least `staleIssueDays` whole days ago |

## Issue drift checks and read-only drafts

`packages/servr/server/travelr_issue_jobs.py` asks the model two small questions at the end of a run, with the settings of the runner. Both prompts name the title and the text of the issue as untrusted data. `href` is left out, and each `http` or `https` link inside a text becomes `[link]`. Another link, for example `mailto:`, goes out as it is. So do links in the issue titles of a session prompt. An answer follows the rule for [each text](#validation-rules-check_record), and a broken one gets one retry.

| | Drift check | Draft |
| --- | --- | --- |
| For | An open issue with a code link and a `bodyExcerpt`, without the mark `merged`, when the newest milestone of its workstream is later than `updatedAt` | An open issue with a stale mark and a code link |
| Input | `issueTitle`, `bodyExcerpt`, `workstreamPurpose`, and `recentMilestones`: the last three with their day | `issueTitle`, `bodyExcerpt`, `kind`, `staleReason`, and the facts of the kind |
| Answer | `{"drifted": true, "detail": "<1 to 20 words>"}`. `drifted` is `true` or `false`, always with `detail` | `{"draft": "<1 to 40 words>"}` |
| Effect | Only `true` sets the mark `drift`. A second bad answer or a failed call sets none | One entry in `proposedUpdates`. After a second bad answer or a failed call, none |

| Stale mark | `kind` of the draft | Facts for the model |
| --- | --- | --- |
| `merged` | `close with evidence` | `evidenceLabel`, the name of the merge |
| `drift` | `new text` | `driftDetail` and `recentMilestones` |
| `inactive` | `progress comment` | `lastChangeDate`, `workstreamStage`, and `newestMilestone`. The reason is always `no recent tracker activity`, without a number of days |

### The cache and the limits

- An answer stays in `issue-jobs.json` and counts while its input is the same. For a check, that is the title, the text, the newest milestone, and the workstream. For a draft, it is the kind, the title, the text, and the facts of the kind. A new day alone asks for no new answer, and neither does a comment on an issue marked `merged` or `drift`.
- The page shows a draft only while the issue is open, has the code link and the same mark, and its input is the same.
- A key that failed is left alone for 24 hours.
- Each call counts against `issueJobCallsPerRun` and `issueJobCallsPerDay`, also a retry. The day is stored as `YYYY-MM-DD` in UTC. A broken one only resets the count. When the clock goes back, the stored day and number stay.
- When there is more work than calls, the order is: drafts for `merged`, drift checks, drafts for `drift`, drafts for `inactive`. In each group, the newest `updatedAt` is first. The rest waits for the next run.
- A missing or broken cache file counts as empty. A symlink, a folder at its place, or a folder that cannot be written stops both jobs before a call.

## Runner and settings

No timer and no service runs the runner. `servr travelr put` and a local `servr travelr job` start `servr travelr run` in the background when they stored a new job. That process prints nothing, so look at `servr travelr jobs`. For each job, the one with the oldest `endedAt` first, the runner does this:

1. It reads the file and moves a broken one, or one above 256 KiB, to `jobs/bad/`.
2. It builds [the full job input](#the-full-job-input) and a prompt of two parts. The first part repeats between jobs: the rules and `KNOWN`, the list of `prompt-known.json`. A workstream stays in that list, also after its 14 days, until the runner writes a new one. The second part is `INPUT`: the session, `repoWorkstreamIds`, `changedWorkstreams` (new or different since the list), and `openIssues`.
3. It calls [the model](#the-model-call).
4. It takes only one JSON object in UTF-8, up to 64 KiB, without a code fence, and checks it.
5. It stores a valid record, removes the job, and writes `page.json`. After a broken answer, it asks one more time with the list of the broken rules. After a second one, or when that call fails, the session counts as failed and the job goes to `jobs/failed/`.
6. When the call itself fails, it tries one more time. That is a missing program, another exit code than 0, a missing or failed login, a timeout, or an empty answer. After two failed calls in a row, the run stops with exit 3, the job stays in `jobs/`, and the session does not count as failed. For a login problem, the error names the model and the folder of Pi, without the output of the program.
7. After the last job, it reads the issues whose last try is at least `issueRefreshMinutes` ago, runs [the checks and drafts](#issue-drift-checks-and-read-only-drafts), and writes `page.json` again. An error in this step fails no record and gives no other exit code.
8. It takes the jobs that came in during step 7, without a second step 7.

A run that you start prints `<sessionKey>\t<status>` for each job, with `stored`, `stored after retry`, `failed`, or `model call failed`. A broken file gives `<file>\tbad job: <reason>`. No text of an event, an outcome, or the model is in these lines.

### The model call

The runner starts this command in a new, empty, private folder, with `PI_STDIN_TIMEOUT_MS=0`, and writes the prompt to standard input:

```text
pi -p --no-session --session-id travelr --no-tools --no-extensions -e <server folder>/travelr_split.ts [-e <extension> ...] --no-skills --no-prompt-templates --no-context-files --no-mcp --no-approve --model <model> --thinking <thinking> --system-prompt <task role>
```

`travelr_split.ts` sends the two parts as two messages, removes the name of the folder from the system prompt, and sets the user agent `travelr`. The model takes the first part from its cache only when it is a whole message, the session ID is the same, and the start of the request is identical.

Travelr writes nothing into the folder of Pi. Pi itself can create its file for logins there and renews its login, as in each session.

### Runner settings (`config.json`)

The settings are the object `travelr` in `~/.config/tenant-servr/config.json`, or below `$XDG_CONFIG_HOME`. You edit the file. `servr setup` has no option for them and keeps them. An unknown key or a wrong type stops `run`, `retry`, and `issues` with exit 2.

| Key | Default | Rule |
| --- | --- | --- |
| `model` | `openai-codex/gpt-6-luna` | The name for `--model`, one line |
| `thinking` | `xhigh` | `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, or `max` |
| `piAgentDir` | Not set | The value of `PI_CODING_AGENT_DIR` for the call, as an absolute path. Leave the key out for the default folder, `~/.pi/agent` or an inherited `PI_CODING_AGENT_DIR`. The `pi` command of the kit replaces it: see `piCommand`. `null` is refused |
| `piCommand` | `pi` | The program, by name or absolute path. When `pi` on the `PATH` is a launcher that sets another `PI_CODING_AGENT_DIR` or needs more variables, name the Pi runtime itself, for example `/home/user/.local/share/tenant-pi/pi-1.12/bin/pi` |
| `piExtensions` | `[]` | Absolute paths of the Pi extensions that the call loads. Name the one that registers the provider of `model`. The default model needs none. Without the right one, `pi` ends with 1 and the run stops with exit 3 |
| `timeoutSeconds` | `300` | 30 to 1800 |
| `trackers` | `{}` | For each name of a repository, `{"api": "<url>"}` and no other key. The address has `https`, or `http` for a loopback address, and the path `/api/v1/repos/<owner>/<repo>`. It has no user, no query, and no fragment |
| `trackerTokenFile` | `tracker-token` beside `config.json` | The absolute path of [the token file](#the-token-and-the-requests) |
| `staleIssueDays` | `14` | The days without a change before the mark `inactive`, 1 to 3650 |
| `issueRefreshMinutes` | `30` | The shortest time between two automatic reads of a repository, 1 to 1440 |
| `issueJobCallsPerRun` | `5` | The most model calls for checks and drafts in one run, 0 to 100. `0` turns both off |
| `issueJobCallsPerDay` | `20` | The same for one day of UTC, 0 to 1000. `0` turns both off |

- Write each path in full. `~` is not expanded.
- Messages can show `model`, `piAgentDir`, and `piCommand`, so put no secret into them.

Two variables are for tests, not settings: `SERVR_TRAVELR_MODEL_COMMAND` holds a command line that replaces the call of `pi`, and `SERVR_TRAVELR_NO_RUN=1` stops the start of a run by `put` and `job`.

## Command line

[The commands](travelr.md#the-commands) say what each one does. This part has the exact output and the exit codes.

### Session job queue and runner (`servr travelr`)

| Command | Output | Exit codes |
| --- | --- | --- |
| `job` | None | 0, also when a send over SSH fails. 2 for an agent program that this edition does not have, whose sessions are not read |
| `put` | `stored`, or `known` for a session that has a job, a record, or a failed line | 0. 4 for content that breaks a rule: nothing is written, and `refused` with the reason goes to standard error. 2 for an error of the file, the store, or the lock |
| `jobs` | The waiting jobs as `<sessionKey>\t<endedAt>`, the failed sessions with a third column `failed`, then the broken files as `<file>\tbad job: <reason>` | 0 |
| `run` | One line for each job, or `busy` when another run holds the lock | 0, also for `busy`. 2 for a bad setting, a bad argument, or an error of the store. 3 after two failed calls in a row |
| `retry` | One line for the job | 0. 2 for an unknown key or a bad setting. 3 for `busy` or two failed calls |
| `issues` | `<repo>\t<status>` for each processed repository: `ok`, `failed`, `no token`, or `no tracker` | 0. 2 for a bad setting, a refused token file, or an error of the store. 3 for `busy` |
| `drafts` | One JSON object with `generatedAt` and `drafts`, each with `repo`, `issueNumber`, `issueTitle`, `kind`, `staleReason`, `evidenceLabel`, and `draft` | 0. 2 for a bad setting or a broken `page.json`. 3 when the call to the other computer fails |

- `<harness>` is `pi`.
- `--session` and `--transcript` name the session that starts, which `job` leaves out.
- **`job` with a remote store** writes into `outbox/` and sends each waiting job for this `remote` as `servr --here travelr put -` over SSH. A job that was not taken stays for the next start, except after exit 4: then it goes to `outbox/rejected/`. With `servr --here`, `job` ignores `remote`.
- **`put`** takes at most 256 KiB of UTF-8, from a file or from standard input with `-`, and checks the exact keys and the events.
- **`retry`** starts from `jobs/failed/`. On success, the record is stored, and the job and the failed line go away. After another failure, both stay, with the new reasons.
- **`issues`** ignores `issueRefreshMinutes`.
- **`drafts`** calls no model. With a remote store, it runs on the other computer, and prints only a valid answer.

### Record store and page fold (`travelr_records.py`)

```sh
python3 packages/servr/server/travelr_records.py check <record.json> <job.json>
python3 packages/servr/server/travelr_records.py add <record.json> <job.json>
python3 packages/servr/server/travelr_records.py page
```

| Command | What it does | Exit 0 prints |
| --- | --- | --- |
| `check` | Checks the record against the job | `ok` |
| `add` | Checks the record and appends it to `records.jsonl` of your store | `added <sessionKey>` |
| `page` | Writes `page.json` | Its path |

Exit 1 prints the broken rules on standard error. Exit 2 is a file that cannot be read, bad JSON, a job that is not valid, or an error of the store or the lock.
