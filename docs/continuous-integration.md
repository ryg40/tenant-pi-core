# The checks on GitHub

Continuous integration (CI) runs the checks of the kit after a change. In a public copy of the kit, the workflow "Offline checks", `.github/workflows/checks.yml`, runs `python3 scripts/check.py --all` on each push and pull request, on every branch.

## What it does

- It has one job on Linux and one on macOS (Apple silicon). One failed job does not cancel the other.
- Each job installs Node, the package dependencies and Pi at `runtime.piVersion` of `config/manifest.json`. It also installs the Betterleaks archive of the pin, and stops when the SHA-256 checksum of the archive differs from [the pinned one](secret-handling.md#pinned-checksums). So the checks include `scripts/scan.sh tree`.
- It makes no model request, uploads no artifact and uses no repository secret. It never publishes a snapshot or proposes a Pi update.
- The workflow file holds the versions of its actions as full commit hashes.

A rerun uses the workflow of the original commit. To get a repair of the workflow into the public copy, publish a new snapshot after approval. Do not move an old tag.

`tests/test_ci_workflows.py` checks the workflow offline. Not verified offline: that the hashes belong to the tags of the actions, and a run on a GitHub machine.

## In a release of the kit

The maintainer creates the release entry only after both jobs pass on the snapshot. The one exception is [a macOS job that no machine took](guides/release-reference.md#a-macos-job-that-no-machine-took).

The development repository has two workflows of its own, which no edition contains: Linux checks on pushes and pull requests, and macOS checks only on a push to its `main`. A CI run does not replace [the stamp](publishing-reference.md#offline-checks-and-local-stamps) of the full check.

## What it costs

In a private repository, the jobs use the Actions minutes of the account. The included minutes and the price depend on the plan and on the type of the machine. Check the Actions usage of the account before you turn the workflow on. A push to a branch with an open pull request can start two runs, one for the push and one for the pull request, and use the minutes twice.

## Turn it off

1. Open **Actions** in the repository on GitHub.
2. Select the workflow "Offline checks".
3. Choose **Disable workflow** from its menu.

Or remove `.github/workflows/checks.yml` from each branch where you do not want a run.
