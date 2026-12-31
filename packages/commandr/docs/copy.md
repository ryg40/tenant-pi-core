# A daily copy

`commandr copy` keeps some dated copies of folders of another machine on this computer. It only reads the other machine.

It needs `python3`, SSH without a password, and `rsync` 3 on both machines. The `rsync` that macOS brings is another program and is not supported.

| Command | Effect |
| --- | --- |
| `commandr copy run` | Makes one copy, then removes the oldest ones above `keep`. |
| `commandr copy run --accept-smaller` | The same, also when a folder has less than half of the files or bytes of the last copy. It can cost you [the last good copy](#when-a-run-or-the-status-complains). An empty folder is never accepted. |
| `commandr copy status` | Shows the newest complete copy with its age and size, and the last failure. `--json` gives one JSON object. |
| `commandr copy restore <copy> <folder>` | [Gets a copy back](#get-a-copy-back). |

## Make the first copy

Warning: A copy holds all that the source holds, also keys, passwords and login files that lie there. Leave such files out with `exclude`, and keep the target on a disk that only you can read.

Warning: `keep` also counts damaged copies. With `keep` 2, a good copy and a newer damaged one, the next good run removes the good old one, and only the newest copy can be restored.

1. Make the folder above the target, here `~/copies`.
2. Add the part `copy` to [`settings.json`](reference.md#settingsjson) of this computer, by default `~/.local/state/commandr/settings.json`. Replace the machine, the folders and the target:

   ```json
   {"copy": {
     "machine": "host1",
     "folders": {"work": "/srv/work", "state": "~/.local/state/commandr"},
     "to": "~/copies/host1",
     "keep": 7, "exclude": ["*.key", "/cache/"], "freeGB": 20
   }}
   ```

   [The settings of copy](reference.md#settings-of-copy) says what each one takes and which targets the command refuses.
3. Run `commandr copy run` and `commandr copy status`. The state must be `good`.

Change nothing inside a copy: an unchanged file is the same file in each copy, so the change would show in the others too.

## Turn on the daily run

Nothing turns it on for you. It needs systemd. The timer starts at around 05:30 to 05:40 local time (`systemd` can add a minute), or later when the computer was off or slept.

1. [Make the first copy](#make-the-first-copy) by hand.
2. In `packages/commandr` of your clone of the kit, install the service:

   ```bash
   install -D -m 0644 -t ~/.config/systemd/user copy/systemd/commandr-copy.service copy/systemd/commandr-copy.timer
   systemctl --user daemon-reload
   ```

3. When your shell sets `COMMANDR_STATE_ROOT`, set it as [a variable of the service](reference.md#variables) too.
4. Start the service one time and look at the result:

   ```bash
   systemctl --user start commandr-copy.service
   systemctl --user status commandr-copy.service
   ```

   - If the status shows the exit code 127, `node` or `python3` is not in the `PATH` of the service.
   - For another failure, read the cause with `journalctl --user -u commandr-copy.service`. When SSH can log in only in your terminal, the service may not reach your SSH agent.
   - If needed, set `SSH_AUTH_SOCK` or [the whole `PATH`](reference.md#variables) with `systemctl --user edit commandr-copy.service`. Then start the service again.
5. Run `systemctl --user enable --now commandr-copy.timer`.
6. The timer runs only while you are logged in. `loginctl enable-linger` changes that.

A failed run shows as `failed` with [its exit code](reference.md#exit-codes) in `systemctl --user status commandr-copy.service`. If no run starts, `commandr copy status` shows `old` after 36 hours.

`systemctl --user disable --now commandr-copy.timer` turns the daily run off. The copies stay. [Step 1 of the removal](remove.md) names the files of the service.

## Get a copy back

1. Run `commandr copy status` for the dated name of the newest complete copy.
2. Run `commandr copy restore <copy> <folder>`. `<copy>` is the dated name of a copy in the target of the settings, or the path of any copy. `<folder>` is an empty or a new folder on this computer.
3. Use the restored files only when the output says that each one is the same. The command compares both folders with the list of the copy, each file by its hash. It also names the machine and the folders that the copy came from.
4. Bring the files to their place yourself.

## When a run or the status complains

- **`rsync` is missing.** The run says on which machine.
- **A folder became much smaller, or no older copy has a usable list.** The run made no copy, and the older ones stay. Look at the source.

  Warning: A run with `--accept-smaller`, or a later run, removes the older copies above `keep`. The last good copy can be one of them.

  If the source lost files, stop and [get the old copy back](#get-a-copy-back) first. `restore` refuses a copy without a usable list: copy its files out of `data/`, unchecked. Use `--accept-smaller` only when the source is complete and each reduction was on purpose.
- **The newest copy is not older than the clock of this computer says.** The run stops before it copies. If both times are the same second, run it again. Else set the clock right. If the copy was made with a wrong clock, use a new target, or remove that one dated folder yourself after a look into it, when you do not need it.
- **Something is mounted below the target.** The run fails and removes nothing.
- **Each run refuses the target after the first run was killed at its start.** The target can hold one file `new-<letters>` and no `commandr-copy.json`. The command cannot know whose file that is and never removes it. Look with `ls -la`, and name another new or empty folder in `to`.

See also [what a copy is](reference.md#what-a-copy-is) and [the states of status](reference.md#the-states-of-copy-status).

## Start Commandr from a copy

1. Make sure that Commandr on the old machine is stopped and stays off.
2. On the computer with the copies, run `commandr copy restore <copy> <folder>`. Go on only when it says that each one is the same.
3. On the new machine, [install the kit with the module `commandr`](../README.md#install-and-check), and stop each `commandr` command there.
4. Bring `<folder>/<name>/` of each folder to its old path there, for example with `rsync -a`. The path must be new or an empty real folder, not a link: `rsync` replaces files of the same name without a question. The standing orders do not come with the store: they are in [their own file](reference.md#the-file-of-the-orders) on the old machine.
5. Delete the copied lock files, because their process numbers can belong to another process here. `<store>` is only the one that you brought in step 4.
   - Look first, because a copy keeps links: `ls -ld <store> <store>/dryrun <store>/record`, with no `/` at the end. The line of each one that is there must begin with `d` (a real folder). `l` is a link.
   - Delete nothing through a link. Remove only the link itself, and put a real folder with the files that you want to keep in its place. Commandr refuses the store or `dryrun/` as a link, but it writes through a link `record/`.
   - When each folder that is there is a real one and no `commandr` command runs there, delete each of these that is in the store: `pass.lock`, `dryrun/dryrun.lock`, `dryrun/pass.lock`, `record/record.lock`, `requests.json.lock`, `requests.json.send`, and the same names with `.takeover`. Each must be a regular file (`-` in `ls -l`). If one is a link, remove only the link itself.
   - Do the same in a folder of `dryrun --state` or `COMMANDR_RECORD_ROOT` that you brought from outside the store, with the names of `dryrun/` or `record/`.
6. Set the names of the machines right. Without this, the open questions of the old machine never close, and texts go to the old one:
   - First, if the copied `settings.json` is a link, replace the link with a file of its own. An edit through the link would change the file that it names.
   - `COMMANDR_MACHINE` on the new machine: the old name keeps the old questions and closes them at the next pass. With a new name, they stay in the queue with a warning. Put it where [each command and service](reference.md#variables) reads it.
   - `COMMANDR_MACHINES`, or `machines` in `settings.json`, on each machine whose `pass` read the old one.
   - `tell.machine` in `settings.json` on each other machine that sends requests to Commandr. On the new machine it is `local`.
   - `watch.machines`, `watch.mayBeOff` and `watch.names` in `settings.json` on each machine that watched the old one.
7. Run `commandr doctor`, `commandr pass` and `commandr status` there. Then start the session of Commandr in its working folder.
