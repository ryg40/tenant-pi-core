# Release reference

This page has the facts that a release of the kit uses: the tracks, the classes, the gates, the release notes and the platforms that are not qualified. The steps are in [the release checklist](release-checklist.md).

## Release tracks

A release has five fixed tracks. Each has its own public repository and its own tags. Record each track as released, stopped, or not changed since its last tag.

| Track | Repository | Tag | Steps |
| --- | --- | --- | --- |
| 1. The kit, full edition | `tenant-pi` | `portable/<yyyymmdd>-<source sha>` | [Release checklist](release-checklist.md) |
| 2. The kit, core edition | `tenant-pi-core` | `core/<yyyymmdd>-<source sha>` | [Release checklist](release-checklist.md) with `--edition core` |
| 3. The terminal server, full edition | `tenant-herdr` | `portable/<yyyymmdd>-<source sha>` | The guide in its repository |
| 4. The terminal server, core edition | `tenant-herdr-core` | `portable/<yyyymmdd>-<source sha>` | The guide in its repository |
| 5. Pi Roam, core edition | `tenant-pi-roam-core` | `core-vX.Y.Z` | [Release Pi Roam core](release-roam-core.md) |

## Release classes

The option `--class` of `scripts/publish_portable.py` selects `patch` (the default) or `full`. The class is in the header of the notes and in the annotated tag.

| | Patch | Full |
| --- | --- | --- |
| Use | Changes since the last tag | A pin move, a new component, or on request |
| Gate 1 and the pre-push lines | Recorded | Recorded |
| `scripts/scan.sh all` | Not run | Recorded |
| Gates 6 and 7 | Carried forward from the last full tag | Recorded |

- Publish at most one patch release each day. It bundles every change merged since the last tag. This is a rule of the maintainer, not a limit of the command.
- A tag of the class full records the checks. The class alone does not mean that every gate passed.
- An old portable tag without a `class:` line counts as full.

## Gates

| Gate | Command or evidence | Required |
| --- | --- | --- |
| 1. The check set | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/check.py --all` ends with `check: passed`; record the clean-tree stamp | Yes |
| 5. Scanner | Both classes: the pre-push line of the snapshot at level `fail`. Full only: also `scripts/scan.sh all` with exit 0 | Yes |
| 6. Clean Linux core trial | A core install on a clean Linux user, with the first start recorded | Full, except an approved [fast track](release-checklist.md#release-after-a-pin-move) |
| 7. Optional live services | Each optional module, the gateway and each MCP server: passed, failed, blocked or not run | Report only |

Gate 1 replaces the former gates 1 to 4. It includes [the documentation check](troubleshooting.md#the-documentation-check-fails) and the text checks of the coordinator and knowledge skills against [the issue tracker document](../agents/issue-tracker.md).

### Gate 5: the scan record

- The hook `pre-push` prints one line `pre-push: result` for [the commits of the push](../secret-scan-reference.md#the-range-of-a-push). The publisher copies this line into the notes. Do not run a separate scan of the snapshot range.
- A failed push keeps its failure line. A missing line is not a passed scan. An empty range is not a scan of a new commit.
- A build with `--no-push` has no such line: mark this check as not run until the approved push.
- Full class: record the result and the level of `scripts/scan.sh all` yourself. The publisher leaves a placeholder.

### Gate 6: the clean Linux core trial

- Use a Linux user with no Pi profile of its own, no credentials of the kit and no optional services.
- Follow each step of [INSTALL.md](../../INSTALL.md) with the core install and no optional module.
- Record the Pi, Node and Python versions from `scripts/check_runtime.py`.
- Record that `~/.pi/agent` of that user is absent after the first start, or unchanged when it existed before.
- A reply of a model needs a credential. Report it separately as passed, failed, blocked or not run.

Not verified: this gate with the kit pin, `runtime.piVersion` in `config/manifest.json`.

### Gate 7: optional live services

The notes name each optional module, route and service with its own result, for example "`wiki`: not run" or "Gateway route: blocked, no key on the test client". Do not describe a documentation review or an offline qualification as a live installation.

## A macOS job that no machine took

A macOS job can stay queued or end as cancelled because GitHub has no machine for it. It counts as "no machine" only when the API shows that no runner took it in any attempt of the run. A rerun hides the earlier attempts, so list them all:

```sh
gh api --paginate 'repos/<owner>/<repo>/actions/runs/<run id>/jobs?filter=all' --jq '.jobs[] | {name, id, run_attempt, head_sha, status, conclusion, runner_id, runner_name, steps: (.steps | length)}'
```

There must be a row of the macOS job for each attempt from 1 to the last. Each of these rows must have:

| Field | Value |
| --- | --- |
| `head_sha` | The snapshot commit |
| `status` and `conclusion` | `queued` with `null`, or `completed` with `cancelled`. No other pair counts |
| `runner_id` | `0` or `null` |
| `runner_name` | Empty or `null` |
| `steps` | `0` |

Read the rows again directly before the release entry, because the job can start later. An answer that you cannot read is no proof.

With the approval of the maintainer, the passed run on your own Mac for the same commit then stands in for this job, and the release entry says so. Each other job that did not pass stops the release entry.

## What the release notes hold

The publisher uses the template of the class. It fills the identity, the pin, the update block for clients, the stamp record, the line of the snapshot range and the changes. The core notes also name the edition, the SHA-256 of the edition list and of the allow list, and the line of the edition check. The maintainer fills [the rest](release-checklist.md#release-notes).

## Platforms that are not qualified

These platforms are not qualified in this release. A guide can give an adaptation for them, but marks it unqualified.

| Platform | Evidence that would change the status |
| --- | --- |
| [macOS on Apple silicon](macos.md) | Gate 6 on a clean macOS user with Homebrew or nvm Node, and the tests and the publish check on that computer |
| Windows, also WSL | Gate 6 under WSL or native Windows. The kit uses POSIX paths and modes, so a native Windows run also needs a code review |
| Pi in a browser | Gate 6 with Pi started from a browser terminal, with the environment checks of [the first start](../../INSTALL.md#first-start) |
| Pi inside Herdr | Gate 6 with Pi started in a Herdr pane, with the `herdr` component loaded and used once |
| The `questions` component | An interactive session of a profile of the kit that loads the extension and shows one question dialog, and the plain-text form in a session without it |
| A temporary Herdr session | A named test session that starts, shows its state, stops and is deleted, with no model request, on a computer that the maintainer of the release approves |
| Install on a remote Linux computer over SSH | The install steps over SSH on a disposable Linux computer that the maintainer of the release approves, with the checks of identity and ownership recorded |

Each run needs a record with the exact commands, the versions, and each check as passed, failed, blocked or not run. The maintainer of the release accepts the record before the status changes.
