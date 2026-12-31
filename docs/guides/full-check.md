# Run the checks of the kit

`scripts/check.py` runs the offline checks of the kit: the unit tests, the package tests, the format of JSON and of Markdown headers, the scan and `git diff --check`. Run each command at the root of the clone. A clean clone of a release tag [needs no test run](../../UPDATE.md#checks).

| Goal | Command |
| --- | --- |
| Check your changes | `python3 scripts/check.py --tier fast` runs the tests of the changed files. It is no release qualification |
| Check everything | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/check.py --all`. The last line is `check: passed` when no part failed. A part can still be `skipped`, so read the lines above it. CI runs `python3 scripts/check.py --all` |
| Check everything in a linked worktree | `python3 -B scripts/worktree_check.py`. See [a worktree](#in-a-worktree) |
| Check a commit on a second computer | [`scripts/remote_check.py`](remote-check.md) |
| See whether the clean tree passed before | `python3 scripts/check.py --stamp-status` |

`python3 scripts/check.py --help` says which tests a run selects. [The stamp](../publishing-reference.md#offline-checks-and-local-stamps) records a run of everything on a clean tree with no skipped part.

- Betterleaks must be on `PATH`. Without it the scan is skipped, and the run writes no stamp.
- A package suite needs Node, the `node_modules` of the package and, for `packages/tenantext`, the links to Pi: see [the package tests](../packages.md#tests).
- Run the tests with `unittest`, not with `pytest`: see [troubleshooting](troubleshooting.md#the-publish-check-fails-after-pytest).
- The publish rules of `scripts/publish_check.py` run when the publisher makes a snapshot, not in this check.

**In a container.** For the root tests of a snapshot in a Linux container, for example Ubuntu, run `npm ci --ignore-scripts --prefix packages/memory` in the files of that snapshot, then copy them into the container. Without these packages, the memory cases of `tests.test_servr_contract` fail with `MEMORY_CLOSED`. That test needs no Node in the container.

## In a worktree

`scripts/worktree_check.py` runs the full check set. It copies missing test dependencies from the main checkout and removes the copies after the run.

- It holds the lock `$HOME/.cache/heavy-jobs/heavy.lock` while it runs. Use the same lock for each heavy job of this repository and of herdr-app. No program may delete or replace the file.
- It waits for a low load before it takes the lock, and gives the lock back when the load is high again. After 20 minutes of this wait it starts at any load. `--load-timeout <seconds>` changes the time.
- After 30 minutes in the lock it stops with exit code 124 and removes its copies. That is not a failed check. `--limit <seconds>` changes the time.
- `$HOME/.cache/heavy-jobs/heavy.holder` names the last holder on one line: `repository=<name> command=<shell-quoted command> pid=<process ID> start=<UTC time>`. `commandr heavy` adds `folder=<path>` before the command. More fields can follow the start, such as `limit=<seconds>`.

## Clean up after SIGKILL

When SIGKILL stops the worktree check, its child check keeps the lock until it ends. When SIGKILL stops `check.py` itself, its suites do not have the lock and can go on without it. A later check takes the copies that stayed for real installations.

Warning: these copies lie beside folders of other runs. Remove only what you can attribute to the killed run, and keep everything that you cannot identify.

1. Take the exclusive lock on `$HOME/.cache/heavy-jobs/heavy.lock`, and hold it until the end of the cleanup.
2. Find the copies of the killed run: `packages/*/node_modules` in the worktree, and its two folders `/var/tmp/wt-*`. Look for `.wt-stage-*` and `.wt-cleanup-*` too, in each package folder and in `/var/tmp/`. `git status` can miss these folders. A `.wt-cleanup-*` folder can hold a replacement from another process: keep it.
3. After all suites of that run have stopped, remove its folders.
4. Remove `heavy.holder` only if it still names that run.
5. Release the lock. Keep the lock file.
