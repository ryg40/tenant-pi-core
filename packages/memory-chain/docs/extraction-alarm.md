# The extraction alarm

OpenViking makes memories from your sessions. This step is the extraction. When it fails, you lose memories without a message. The extraction alarm is a check that you can run each hour with a timer of systemd. [The OpenViking row of the footer](../../tenantext/docs/ops-footer.md#memory-status-stack) shows its result.

The check needs to read the folder of the OpenViking server, so it runs on the computer of that server. The footer shows the result only on the same computer. It sends nothing, and it writes nothing into that folder.

## Start the timer

You need Linux with systemd and Node 24. Run all steps from the root of the clone.

1. Write the settings of the check. Replace `<store>` with the path in full, without `~`, of the folder that holds the OpenViking accounts. The second command replaces an older file of this name.

   ```sh
   install -d -m 700 ~/.config/tenant-pi/memory-chain
   printf 'KIT=%s\nSTORE=%s\n' "$PWD" "<store>" > ~/.config/tenant-pi/memory-chain/extraction-alarm.env
   ```

   The timer does not read the variables of your shell. When `node` is not in `~/.local/bin`, `/usr/local/bin`, `/usr/bin` or `/bin`, add a line `PATH=<folder of node>:/usr/bin:/bin` to this file, with the folder in full. When you set `XDG_STATE_HOME` for Pi, add the same line `XDG_STATE_HOME=<folder>`, so that the footer finds the result.

2. Install and start the timer. The first command replaces older files of these names.

   ```sh
   install -D -m 644 -t ~/.config/systemd/user packages/memory-chain/systemd/tenant-extraction-alarm.service packages/memory-chain/systemd/tenant-extraction-alarm.timer
   systemctl --user daemon-reload
   systemctl --user enable --now tenant-extraction-alarm.timer
   systemctl --user start tenant-extraction-alarm.service
   ```

3. Read the result in `~/.local/state/tenant-pi/memory-chain/extraction-alarm.json` (mode 0600), or below the `XDG_STATE_HOME` of step 1. `"alarm": false` is good. `"error"` means that the check could not read the folder.

User timers stop when you log out. To let them run, use `loginctl enable-linger $USER`. This holds for all user services of your account.

## Stop the timer

1. Stop it, and delete its two files:

   ```sh
   systemctl --user disable --now tenant-extraction-alarm.timer
   rm ~/.config/systemd/user/tenant-extraction-alarm.service ~/.config/systemd/user/tenant-extraction-alarm.timer
   systemctl --user daemon-reload
   ```

2. Delete the result too. An old one shows as `extraction not checked` in the footer. With `XDG_STATE_HOME` in the settings file, the result is below that folder and not below `~/.local/state`.

   ```sh
   rm ~/.local/state/tenant-pi/memory-chain/extraction-alarm.json
   ```

The settings file `~/.config/tenant-pi/memory-chain/extraction-alarm.env` can go too. Your memories stay.

## What gives an alarm

OpenViking keeps each part of a session in a folder, an archive. A finished archive gets the file `.done`, or `.failed.json` when it failed or somebody cancelled it. `failing` counts only the archives that finished in the last 24 hours.

| Cause | Field of the result |
| --- | --- |
| More than 2% of them failed, and at least 2 | `failing` |
| The last 5 of them failed | `failing` |
| An archive has no result 2 hours after its messages came or its last retry started. One that did not change for 30 days does not count | `waiting`, the number of archives |
| OpenViking paused the extraction. Its file `session_extraction_pause.json` beside the store names an account. A short pause can show until the next check | `paused`, the number of accounts |

`alarm` is `true` for each of them. The footer shows `extraction not checked` when the check cannot read the folder, finds no archive or a damaged pause file, when the result is damaged, or when it is older than 2.5 hours. Without a result file, it shows nothing.

## What to do when archives wait

An archive that waits has no memories yet. The later archives of its session wait behind it. Find the cause of the oldest one first.

| Cause | What to do |
| --- | --- |
| A pause. No quota left or a refused sign-in (401) starts one at once | Repair the login or wait for the quota. The archive goes on by itself. Do not cancel it |
| A long queue, for example after a pause or many retries | Wait. OpenViking works on a limited number at a time. Do not cancel |
| The model fails for this archive with 429, 5xx or a broken connection | OpenViking tries for at least 24 hours, then the archive fails. It can wait without an end when fewer than 10 other archives call the model in 24 hours, when more than 20% of the others have a failed call each day, or with few archives and many restarts |
| The model fails with a timeout, an unknown error, 403 or 404 | The archive fails after 5 counted failures. One counts only when the model answered another call since the last one |
| The OpenViking worker stands still | Look into the log of the server |

An error that no retry can repair, for example an input that is too long, fails at once and does not wait.

Warning: a cancelled archive counts as failed and gives no memories. Its messages stay on the disk.

**To end a wait without a result**, cancel the task `session_commit` of the oldest waiting archive with `POST /api/v1/tasks/<task_id>/cancel` on the OpenViking server. Cancel only that one: a later one would fail and not end the wait.

An older OpenViking without the pause never changes the pause file. After a change to such a version, delete `session_extraction_pause.json`, or the sign `extraction paused` stays.
