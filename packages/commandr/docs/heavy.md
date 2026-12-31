# Heavy programs

A build, a test suite, a browser run or a measurement can take the whole computer. `commandr heavy` runs one of them at a time, with a time limit. It needs `python3`.

| Command | Effect |
| --- | --- |
| `commandr heavy run <kind> -- <command...>` | Waits until no other heavy program runs, then runs the command. The kind is `build`, `test`, `browser` or `measure`; `status` shows it. |
| `commandr heavy run --limit <seconds> <kind> -- <command...>` | The same with another limit, up to `maxLimit`. |
| `commandr heavy status` | Shows who runs, for how long, with which limit and how much CPU, and how many programs wait. It stops nothing. |

Give no secret as an argument: [a file beside the lock](reference.md#the-holder-and-the-numbers-of-heavy-status) and `status` show the command with its arguments.

Do not start `scripts/worktree_check.py` of this kit through `commandr heavy run`. It takes the same lock by itself and stops with a message when it tries, which can be after its wait for a low load.

## What a program waits for

A program waits until it gets the lock on one file, `~/.cache/heavy-jobs/heavy.lock` by default. The waiting programs have no order: each one tries once a second. This time does not count for the limit.

Programs keep each other out only when they use the same lock file. One that takes the lock by itself, for example with `flock`, keeps the others out too; `status` shows it with "no limit". No program may delete or replace the lock file, because the next one would then not see who holds it.

## What happens at the limit and at the end

- The limit is 600 seconds, and `--limit` can raise it up to 3600. [The settings](reference.md#settings-of-heavy) change both numbers.
- At its limit the command gets SIGTERM, and SIGKILL after 10 seconds, with all processes of its group. If a process still lives after SIGKILL, the next program can start all the same, and the command tries to say so on stderr.
- When the command ends, the processes that it left in the background of its group end too. A process that made a session of its own, such as a daemon, goes on.
- When `commandr heavy run` is killed, a second process ends the command and then frees the lock. If both are killed at the same moment, the lock is free but the command goes on.
- If `node` on `PATH` is older than 22.15, SIGKILL of `commandr` does not reach the command. The limit still ends it.

The reference has [the exit codes](reference.md#exit-codes) and [the numbers of status](reference.md#the-holder-and-the-numbers-of-heavy-status).
