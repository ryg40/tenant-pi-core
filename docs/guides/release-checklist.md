# Release checklist

This checklist takes the maintainer of the kit through one release, from the choice of the class to the release entry. A release is a snapshot of the reviewed [publish set](../publishing.md) on the branch `portable`, or `portable-core` for the core edition.

## Before you start

Warning: a push to a public repository is public at once, and the public history only moves forward. A later snapshot does not remove a value from it.

1. Choose [the tracks](release-reference.md#release-tracks). This checklist covers the two editions of the kit. Do the full edition first, then the core edition from the same commit. [Pi Roam](release-roam-core.md) has its own steps.
2. Choose [the class](release-reference.md#release-classes): `patch`, or `full` at each move of the Pi pin, for a new component or on request. Without an earlier full tag, make a full release.
3. After a move of the Pi pin, do [the steps after a pin move](#release-after-a-pin-move) first.
4. Open a record for [the gates](release-reference.md#gates). Record each gate as passed, failed, blocked or not run. Never write "passed" for a gate that did not run. A passed gate counts for this release only.

## Publish steps

`python3 scripts/publish_portable.py --help` lists the options of the publisher. Run each command at the root of the main checkout. `<core remote>` is the name of the Git remote of the core repository.

1. Commit every change on your source branch. The publisher refuses a dirty working tree, and it needs the same commit again in step 10.
2. On the computer that builds the release, fill [the local deny list](../secret-handling.md#deny-lists), `.local/host-values.deny` of the main checkout. It must hold each private name that a reader must not get: host names, domains, account names, private projects and paths. The publisher refuses a missing or empty list for both editions, but it cannot see that a name is absent.
3. Run [the full check set](full-check.md) once on the clean tree, with Betterleaks on `PATH`:

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/check.py --all
   ```

   Go on only when the last line is `check: passed`. Then `python3 scripts/check.py --stamp-status` must report a matching stamp.
4. Do the other gates of the class:
   - Full class: run `scripts/scan.sh all`, require exit 0, and keep its result line with the level. Do not run it for a patch.
   - Full class: do [gate 6](release-reference.md#gate-6-the-clean-linux-core-trial), the clean Linux core trial, except on an approved [fast track](#release-after-a-pin-move). Always record [gate 7](release-reference.md#gate-7-optional-live-services), the optional live services.
5. Build the snapshot without a push. Replace `patch` with your class. For the core edition, add `--edition core --remote <core remote>`:

   ```sh
   python3 scripts/publish_portable.py --no-push --class patch
   ```

   The publisher first compares your local snapshot branch and tags with the published head. When they do not fit, or it cannot read the remote, it stops before the long checks, and [its message](../publishing-reference.md#history) names the cause and, for a wrong branch or tag, the command. For an unpublished snapshot of an earlier build, that command drops it, so decide first:
   - You still want it: check out its source commit and go on at its first step that is not done, with its own class.
   - Else [reject it](../publishing.md#reject-a-snapshot), then build again.

   At the end it prints `notes: <path>`, the draft of the release notes. Keep the notes outside the checkout.
6. Inspect the snapshot with `git show portable --stat`, or `git show portable-core --stat` for the core edition. Check that each new file belongs in [the publish set](../publishing-reference.md#the-publish-set) and follows [the public reader rules](../publishing-reference.md#public-reader-rules). Let reviewers read each added file as a reader without access to the private development repository. They look at names, paths, tracker references, service choices, historical claims, licenses and provenance, not only at scanner matches.

   Warning: after a rejected snapshot, do not run the publisher without `--no-push`. With an unchanged tree it prints `no change` and pushes the rejected snapshot. First [move the local branch back and delete the local tag](../publishing.md#reject-a-snapshot).
7. Scan the snapshot commit with CodeQL. The script needs the CodeQL bundle `2.27.7` (`codeql-bundle-v2.27.7`, `CODEQL_VERSION` in `scripts/codeql_scan.py`), unpacked at `~/.cache/codeql/v2.27.7/codeql` or at the path of `--bundle`. On macOS, unpack `codeql-bundle-osx64.tar.gz`, because macOS `tar` cannot read `.tar.zst`. For the full edition:

   ```sh
   python3 scripts/codeql_scan.py --ref portable --edition full --extended
   ```

   For the core edition:

   ```sh
   python3 scripts/codeql_scan.py --ref portable-core --edition core --extended
   ```

   Go on only with exit 0 and `0 result(s)` on the line `edition <name>:`. The line `extended <name>:` does not count for this.
   - Exit 1: fix each result in the code, [reject the snapshot](../publishing.md#reject-a-snapshot) and go back to step 1.
   - Exit 2 or 3: there was no complete scan. Stop and fix the cause.

   `--extended` also prints what the extended rule set of GitHub can find. Compare these places with the open and the dismissed alerts of the publication repository: use the command of step 12 with `state=open`, then with `state=dismissed`. Review a place that is in neither list like a new alert.

   The script exports the MIT-licensed publish set into a temporary folder and downloads nothing.
8. Core edition: [test the core archive](../publishing.md#test-the-core-archive). Then do [run 1 of the test user on a Mac](release-mac-user.md#run-1-the-candidate-before-the-publication) with this snapshot. A failed item stops the release.
9. Run the macOS job of the snapshot on a Mac of yours, from the development checkout, one job at a time. The job runs the code of the snapshot [as your Mac user](macos-maintenance.md#the-github-macos-jobs-before-a-public-push). For the full edition:

   ```sh
   python3 scripts/mac_check.py --job full --ref "$(git rev-parse portable)"
   ```

   For the core edition, use `--job core` and `portable-core`. Before a push of the Herdr app, use `--job app --repo <checkout of the app>` and its snapshot commit.

   Go on only with exit 0 for the exact commit of the push. Other codes stop the push: 1 is a red step, 2 a wrong commit or other bad input, 3 a Mac that gave no result, 124 the time limit. Record the commit, the test counts and the printed differences to GitHub. The macOS job on GitHub in step 12 stays the second proof.
10. Push the snapshot:
    1. When the tree changed, [reject the snapshot](../publishing.md#reject-a-snapshot) and go back to step 1. When the stamp of step 3 no longer matches, for example after a change of the Node version, repeat step 3 and the review of step 6. Then get the approval of the maintainer for this snapshot commit.
    2. Set up and try [the stop record](release-stop-record.md) of this release.
    3. Run the publisher once, from the commit and with the class of step 5. Replace `patch` when you built the class `full`. The folder of the small `git` is the one of the stop record. For the core edition, add the same `--edition core --remote <core remote>`:

       ```sh
       PATH='<absolute path of the folder of the small git>':"$PATH" python3 scripts/publish_portable.py --class patch
       ```

    The run reads the stamp and does not repeat the check set. It pushes only the snapshot branch and the tag of this snapshot, and writes a new notes file with the push record. Use this file from now on.

    To keep the snapshot on the development remote too, push the same branch and tag there by name. Never use `git push --follow-tags`.
11. Check with `git ls-remote` that each remote resolves the tag to the snapshot commit. Check that the visibility of the publication repository is the approved one: portable content does not make a repository public.
12. Wait for the workflow "Offline checks" of [the snapshot on GitHub](../continuous-integration.md). Both jobs, Linux and macOS, must pass. A failed job stops the release entry. The one exception is [a macOS job that no machine took](release-reference.md#a-macos-job-that-no-machine-took).

    Then wait for the CodeQL run of the push, and list the open alerts. This command only reads:

    ```sh
    gh api --paginate 'repos/<owner>/<repo>/code-scanning/alerts?state=open'
    ```

    A new open alert stops the release entry. Fix it in the code and go back to step 1 for a new snapshot. A dismissal on GitHub is the last choice, because it does not travel with the code: each one needs the approval of the maintainer and a reason for that alert.
13. Core edition: do [run 2 of the test user on a Mac](release-mac-user.md#run-2-the-update-from-github-after-the-publication). A failed item stops the release entry.
14. Finish [the release notes](#release-notes) and create the release entry. Keep the tested snapshot unchanged.
15. If you maintain a documentation site of the kit, set the new tag in its version file and update the pages that changed.

## Release notes

The publisher writes a draft outside the snapshot, because a later file changes the tested tree. The draft has [the facts of the release](release-reference.md#what-the-release-notes-hold). You add the results.

1. Take the notes file of the push run. After steps 11 to 13 of [the publish steps](#publish-steps), fill each placeholder in angle brackets: the qualification, `scan.sh all`, gates 6 and 7, the full URL of [the platforms that are not qualified](release-reference.md#platforms-that-are-not-qualified) at the tag, the known defects and the open gaps.
2. Do not write "all modules work" when only the core trial ran. Record the count of skipped tests and the client from the check result, because the count depends on the client.
3. Core edition: name the stand-in provider of [the test user](release-mac-user.md), and what was not tested: a GitHub Copilot login, the answers of its models and its quota meter.
4. Read the notes against [the public reader rules](../publishing-reference.md#public-reader-rules). The publish check does not read them, because they are not in the publish set. Each list item is one line on the release page.

   Warning: a list of changes that comes from commit messages can hold references to a private tracker.
5. Get the approval of the maintainer for the notes. Only the maintainer of the release creates the entry, after the CI run passed.
6. Directly before the entry, look again at the stop record and at the open alerts of step 12. The checks between take time.

   Warning: a release entry is public when the repository is public. The help of `gh release create` says that a published release locks its tag when the repository has release immutability on.
7. Create the entry on GitHub. `<tag>` is the tag of the snapshot, and `--verify-tag` stops the command when the remote repository does not have it:

   ```sh
   gh release create '<tag>' --repo '<owner>/<repo>' --verify-tag --title '<tag>' --notes-file '<notes file>'
   gh release view '<tag>' --repo '<owner>/<repo>' --json tagName,isDraft,url
   ```

   The view must print the tag, `isDraft` as `false`, and the URL of the entry.

Not verified: the commands for a publication service other than GitHub.

## Release after a pin move

A pin move changes the Pi version that the kit runs on, so it needs the full class and `scripts/scan.sh all`. The maintainer can approve a fast track, which leaves gate 6 not run. A fast track is not a fully qualified release.

1. Detect the candidate and read its notes with [the update checks](../pi-update.md). Record the effect of each entry on `install.sh`, the settings template, the extensions, the skills and the package APIs. Do each required migration first.
2. On a topic branch, commit your work, move the pin with [`pin`](../pi-update.md#pin), then run `qualify` once. It runs the full check set in the candidate copy, so do not repeat that in the worktree. Record each step with its exit code in the commit body. Compare an unexplained failure with the unchanged base, and name each accepted failure of the base. A commit body must hold no machine path, because the history scan reads commit messages.
3. Get an independent review of the pin change and its evidence. Then merge it.
4. On the merged `main`, run `python3 scripts/check.py --stamp-status`, or the full check set once when the stamp is missing. When the check set fails, revert the merge and stop the release until a fix passes.
5. Run gate 5 with `scripts/scan.sh all`. A development result at level `warn` is not the snapshot result: the snapshot needs the record of the push at level `fail`.
6. Fast track, with the approval: record gate 6 as not run, and the qualification as `fast track: gate 6 not run, approved by the maintainer`. Record each part of gate 7.
7. Do [the publish steps](#publish-steps) with `--class full`.
8. After the release and an approval of the local writes, reinstall each changed skill that a computer uses, with the installer in its folder below `packages/tenantext/skills/`.

A worktree can lack the Pi packages after `npm ci`. Qualification links its own copies to the candidate installation.

## Gates

[The table of the gates](release-reference.md#gates) says what each gate needs and which class requires it.

### Gate 5: the scan record

[The rules of the record](release-reference.md#gate-5-the-scan-record) say what each class records.

## Platforms that are not qualified

macOS, Windows, Pi in a browser and Pi inside Herdr are not qualified. [The table of the platforms](release-reference.md#platforms-that-are-not-qualified) has all of them, with the evidence that would change the status.
