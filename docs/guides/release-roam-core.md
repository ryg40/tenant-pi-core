# Release Pi Roam core

`tenant-pi-roam-core` is the core edition of a fork of Pi and Pi Roam. It has its own scripts and version numbers, so [the classes and the gate numbers of the kit](release-reference.md) do not apply. Run the commands in a clean checkout of its source, outside the kit.

Warning: the repository is public, so a push is public at once. Each of steps 1 to 6 must pass for the exact commit before the push.

The first public step of any new repository also needs the approval of the maintainer. In the commands, replace `X.Y.Z` with the version, `<core remote>` with the Git remote of the public repository and `<account>` with its GitHub account.

1. Prepare the checkout and build the snapshot without a push:
   - Set the local branch `local-dev` to the approved source commit. The script builds from this branch, not from the commit that is checked out.
   - Put the deny list of Pi Roam into `.local/host-values.deny`. The script refuses a missing or empty list.
   - Fetch the published tags and set the local branch `portable-core` to the published head. Without this branch, the snapshot gets no parent. After a rejected snapshot that was never pushed, the second command also moves the branch away from it. Otherwise the rejected snapshot becomes the parent of the new one, and the push publishes it:

     ```sh
     git fetch <core remote> 'refs/heads/portable-core:refs/remotes/<core remote>/portable-core' 'refs/tags/core-v*:refs/tags/core-v*'
     git branch --no-track -f portable-core <core remote>/portable-core
     ```

   - After such a rejected snapshot, delete only its local tag too, before the build: `git tag -d core-vX.Y.Z`. Never delete a published tag.
   - Build: `sh scripts/promote.sh --edition core --version X.Y.Z`. Then run `git rev-parse 'portable-core^@'`. It must print only the published head.
   - Record the commit and the tag object. Write the notes in a release folder outside the checkout.
   - Make the package list `sbom.cdx.json` (a software bill of materials, SBOM) in the release folder too, because the script refuses a checkout with a new file. Run this command in a scratch clone of the tag, in a folder with the name `tenant-pi-roam-core`, because npm writes the folder name into the list:

     ```sh
     npm sbom --package-lock-only --sbom-format cyclonedx | jq --arg commit "$(git rev-parse HEAD)" '.metadata.component.properties += [{name: "release-commit", value: $commit}]' > '<release folder>/sbom.cdx.json'
     ```

   The notes and the package list must name the snapshot commit. A new commit starts steps 2 to 6 again.
2. Scan for private values:
   - Run `sh scripts/scan.sh --level fail tree` and `sh scripts/scan.sh --level fail history` on the snapshot three times, once with each private deny list: the kit, the terminal server and Pi Roam. The script reads the list from `.local/host-values.deny`, so use one scratch clone for each list.
   - Scan the notes and the package list in the same way, as tracked files of a scratch repository.
   - Put a value of each list into a scratch copy once. The scan must find it.
   - Scan again when the tree, the history, the notes or the package list changes.
   - Review each hit. Only a reviewed public value can stay, for example the account name.
3. Scan the full tree with the CodeQL bundle of [the publish steps](release-checklist.md#publish-steps) of the kit. `scripts/codeql_scan.py` does not read this repository, so call the CodeQL program itself.
   - Scan each language of the matrix in `.github/workflows/core-codeql.yml` (now `actions`, `javascript-typescript`, `python` and `rust`) with `--build-mode=none` and the code-scanning suite of that language, for example `codeql/rust-queries:codeql-suites/rust-code-scanning.qls`.
   - The database and the analysis of each language must succeed before the push. The scan takes about 25 minutes: start it when the snapshot exists.
   - Compare the results with the list of known alerts. A new alert stops the release until it is reviewed and, when it is real, fixed.
4. Run the tests:
   - Each step of the jobs `checks` and `security` in `.github/workflows/core-checks.yml`, on Linux, in a clean clone of the snapshot with its whole history. The workflow is the source of the commands.
   - The network test, in a closed network that records each request: start Pi, Pi Roam and `pi-env`, also with old Radius settings. Radius is the hosted service of upstream. Require 0 requests to it, and a control run that the record does show.
   - The script tests of the macOS job in the same workflow, on a Mac of yours, because GitHub does not always have a macOS machine. `scripts/mac_check.py` has no job for this repository.
   - When the installer changed: an update from the last real release, with a running daemon. The daemon must go on, and a second installation must change nothing.
5. Get three independent reviews of the snapshot commit, the council. Require `High: 0` in each one. A fix makes a new commit.
6. Do the push dry run, then compare the visibility of the repository, each remote ref, and the local commit and tag with your record:

   ```sh
   sh scripts/promote.sh --edition core --tag core-vX.Y.Z --push <core remote> --dry-run
   gh repo view '<account>/tenant-pi-roam-core' --json visibility --jq .visibility
   git ls-remote 'https://github.com/<account>/tenant-pi-roam-core.git'
   git rev-parse portable-core core-vX.Y.Z
   ```

   - The `URL:` line of the push plan names the repository that the next two commands check.
   - The visibility is `PUBLIC`.
   - The remote refs are the same as after the last release, and the tag `core-vX.Y.Z` is not there yet.
   - The local commit and the tag object are the recorded ones, and `git rev-parse 'portable-core^@'` prints only the published head.

   Another value stops the push. Never force a push, and never move a published tag: make a new version.
7. Push:
   1. Get the approval of the maintainer. Then repeat step 6, because the checks can be out of date.
   2. Look at the stop record of the release, the file `STOP` in its release folder. The small `git` of [the kit](release-stop-record.md) does not stop this push: `promote.sh` calls `git -c ... push`, so the first word is not `push`. A stop record that comes after the start of the script stops nothing.
   3. Directly after that look, run the first command of step 6 without `--dry-run`.
   4. Compare the remote refs again: only `portable-core` (with `HEAD`) and the new tag changed.
8. Wait for the workflows "Core checks" and "Core CodeQL" on the pushed commit. Each job must be green. The one exception is [a macOS job that no machine took](release-reference.md#a-macos-job-that-no-machine-took), with the Mac run of step 4 as the proof.

   Then look at the stop record again, and compare the open code-scanning alerts with the known ones. A green CodeQL job can still report a new alert:

   ```sh
   gh api --paginate 'repos/<account>/tenant-pi-roam-core/code-scanning/alerts?state=open'
   ```

   A new alert stops the release entry until it is reviewed.
9. Create the release entry from the scanned files, with the package list:

   ```sh
   gh release create core-vX.Y.Z --repo '<account>/tenant-pi-roam-core' --verify-tag --title core-vX.Y.Z --notes-file '<release folder>/<notes file>' '<release folder>/sbom.cdx.json'
   ```

10. Check the release as a stranger, without a sign-in: the page opens, a clone of the tag gives the recorded commit, and the latest entry is the new tag with its package list. Then compare the open alerts with the known ones a second time, and review each new one.
