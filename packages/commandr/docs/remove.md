# Remove Commandr

Step 1 stops Commandr and removes the command. Steps 2 to 7 each delete data, and none of them is needed to stop Commandr.

These rules hold for each step:

- **Stop first.** Turn off the timers (step 1). Then stop each `commandr` command on this machine, also `watch`, `dryrun` and `record loop`, and wait until no copy, export or send runs. Start none, and send no order to this machine, until you are done.
- **Use the places that your commands use.** "The store" is the folder in `COMMANDR_STATE_ROOT`, else `~/.local/state/commandr/`. `COMMANDR_RECORD_ROOT` (or its older name `PICOMMANDR_RECORD_ROOT`), `XDG_CONFIG_HOME` and the option `--state` move other files. Look in the shell and in the service files where the commands ran.
- **Keep the questions of the Herdr app.** The folder in `COMMANDR_REQUESTS_ROOT`, else `~/.local/state/herdr-app/chat-requests/`, is not part of Commandr.
- **Delete nothing through a link.** When a folder or a file of a step is a link, leave it and its target alone. The one exception is the link `~/.local/bin/commandr` in step 1.
- **Look before you delete.** Open each file, and look into each folder. Delete only what the step describes, by its full name, and a folder only when it is empty then (a dated copy of step 5 goes as a whole). Keep each thing that you are not sure about.

Warning: Do not delete the store as a whole, and never `~/.local/state/commandr/goals/`. It holds the active `/goal` records of the module `goal`.

Warning: Nothing here can be undone.

1. Turn off the timers that you turned on: `systemctl --user disable --now commandr-copy.timer` and `systemctl --user disable --now commandr-export.timer`. Delete `commandr-copy.service`, `commandr-copy.timer`, `commandr-export.service` and `commandr-export.timer` in `~/.config/systemd/user`, where you installed them. Delete there also `override.conf` in `commandr-copy.service.d` and `commandr-export.service.d`, from `systemctl --user edit`: a later install would use it again. The command `~/.local/bin/commandr` is a link that serves each profile: remove the link itself, and only if nobody else uses it and it points into this clone.
2. The standing orders are in `${XDG_CONFIG_HOME:-$HOME/.config}/herdr-skill/orders.jsonl`. Coordinators still read them. Delete this one file, on each machine with its own place, to drop all orders and their history. Keep the rest of the folder.
3. The question text and the working files are in the store. A file of Commandr has one of these names, or one of them with an ending such as `.bad`, `.lock`, `.takeover`, `.send` or `.tmp.<number>`. [The store](reference.md#the-store) tells what each one holds.
   - In the store: `journal.jsonl`, `machines.json`, `staged.json`, `pass.lock`, `headstart.jsonl`, `watch.json` and `requests.json`.
   - In `questions/`: `q_<16 hex digits>.json`.
   - In `dryrun/`, or the folder of `dryrun --state`: the names above, `dryrun.json`, `dryrun.jsonl`, `dryrun.lock` and `judge.jsonl`. You wrote `labels.tsv` and `settings.json` there yourself, so decide yourself whether to keep them.
   - In `record/`, or the folder in `COMMANDR_RECORD_ROOT`: `record.jsonl`, `passes.jsonl` and `record.lock`.
   - The file of `watch --state`, with `"kind": "commandr-watch"` in it, and its `.lock`.
4. The exports are in `export/` in the store: `spaces.json`, `queue.json`, `quotas.json`, `health.json`, `deliverables.jsonl` and `digest.jsonl`. Delete one only when `export/` is a real folder and the first object in the file has `"kind": "commandr-export"`. A file that `export run` refused is not one of them. Then delete `export.lock` in the store if it is an empty file.
5. The dated copies of `commandr copy` are in the folder that `copy.to` in `settings.json` names. That folder can also hold other work.

   Warning: Each copy holds all that the source held, also secrets. It can be the only copy of a source that is gone.

   A copy is a real folder with a name such as `2026-01-31T233000Z`, and its `copy.json` has `"kind": "commandr-copy"` and the same name. Delete only the copies that you no longer need.
6. The histories of `done` and `digest add` are the files `deliverables.jsonl` and `digest.jsonl` in the store itself, not in `export/`.

   Warning: These two files are the only place of these records. An export has only a copy.

   Delete one only when you want to lose it.
7. Delete `settings.json` in the store last, because step 5 needs it, and only if you wrote it for Commandr alone.
