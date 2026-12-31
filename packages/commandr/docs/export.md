# Exports for other programs

`commandr export run` writes the state of the spaces, the question queue, the quotas and [records in your words](#records-in-your-words) into six files for other programs, one time. [The export files](export-files.md) has the fields and what the files leave out.

## Run one export

It needs `python3`, and `hc` for the spaces. `hc` also reads the answers to open [requests](requests.md#send-a-request-and-read-its-answer) from the machines to which they went. Their text goes into no file. `hc` starts the Herdr app when it does not run.

1. Run `commandr export run`. It sends nothing to a pane.
2. Look at the files in `export/` in [the store](reference.md#the-store).

The questions in the files are those of the last `commandr pass`. To refresh them, first read [Read questions](../README.md#read-questions): a pass keeps their text.

## Records in your words

Two commands add one record each. They check the form and keep the text as it is. Put no secret into a record.

```bash
commandr done --name "shorter wait for a check" --result "A check starts at once when the computer is free." \
  --kind faster --state live --proof "commit 1a2b3c4" --before "9 min" --after "2 min"
commandr digest add "Moved the next start to the second account until Monday."
```

`commandr done` is for the coordinator of a space:

- `--result` is one sentence that says what is better for the user.
- `--kind` is `faster`, `safer`, `looks better`, `new ability`, `fixed`, `cheaper` or `upkeep`.
- `--state` is `planned`, `moving`, `waits for you`, `done` or `live`; the last two need `--proof`. For a new state, add a record with the same name again: the last one counts.
- Give `--before` and `--after` only when they are measured.
- `--repo` and `--goal-revision` are optional.
- The space is that of the pane in which it runs, or the one of `--space`.

`commandr digest add` is for Commandr: one line for each thing that it changed.

The files `deliverables.jsonl` and `digest.jsonl` in the store only grow. At 16 MB the command refuses a new record, and you move the file to a place where you keep it. Both commands refuse a store that is a link or overlaps the folder of the questions.

## Turn on the regular export

Nothing turns it on for you. It needs systemd. The timer starts an export 2 minutes after the last one ended. It starts no `commandr pass`: when the last one is more than 60 minutes old, the list of questions is unknown, but the service shows success. If you need the list, also [run `pass`](../README.md#read-questions) regularly.

The service does nothing while the socket of the Herdr app (`$XDG_RUNTIME_DIR/herdr-core/default.sock`) is not there, and the files grow old. Else `hc` would start the app in the service, and the app would end with it. It looks only one time, before the start, and does not notice an old socket or an app that ends in that moment.

1. [Run one export](#run-one-export) by hand and look at the files.
2. In `packages/commandr` of your clone of the kit, install the service:

   ```bash
   install -D -m 0644 -t ~/.config/systemd/user export/systemd/commandr-export.service export/systemd/commandr-export.timer
   systemctl --user daemon-reload
   ```

3. Give the service its [variables](reference.md#variables) with `systemctl --user edit commandr-export.service`, because it does not read your shell. Copy these from the shell that runs `commandr pass`, when that shell has them: `COMMANDR_STATE_ROOT`, `COMMANDR_REQUESTS_ROOT`, `COMMANDR_MACHINE`, `COMMANDR_MACHINES`, `COMMANDR_DRY_SPACES`, `COMMANDR_CODE_LINE`, and `PI_FOOTER_PROFILE` of the status line. Without the names of the machines, the export takes this one for another one.
4. Open the Herdr app, start the service one time and look at the result:

   ```bash
   systemctl --user start commandr-export.service
   systemctl --user status commandr-export.service
   ```

   If the status shows the exit code 127, `node` or `python3` is not in the `PATH` of the service. Set [the whole `PATH`](reference.md#variables) as in step 3, and start the service again.
5. Run `systemctl --user enable --now commandr-export.timer`.
6. The timer runs only while you are logged in. `loginctl enable-linger` changes that.

To turn it off, run `systemctl --user disable --now commandr-export.timer`. The files stay and grow old. [Step 1 of the removal](remove.md) names the files of the service.

## When an export stops

It changes no file and ends with exit code 2 in these cases:

- The store is a link or overlaps the folder of the questions.
- One of the six names is a link, has a second name (a hard link), or holds something else or a newer format. Move a foreign file away yourself.
- The folder is open to other users.
- Another export runs.

A run ends after at most 120 seconds. What `hc` did not answer within 60 seconds is unknown, with the cause.

A run that is killed at once can leave a folder `tmp...` in the export folder, and the next run can complain about a second name. Delete that folder only while no export runs, and only when it is a real folder that holds nothing but files with the six names of [the export files](export-files.md#fields).
