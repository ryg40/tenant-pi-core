# Publish a clean copy of the kit

You can keep a private copy of the kit with your own notes and publish a clean copy. The publisher, `scripts/publish_portable.py`, builds a separate history of snapshots that holds only reviewed files. This page has the steps. [The publisher reference](publishing-reference.md) has its rules.

For a release of the kit itself, follow [the release checklist](guides/release-checklist.md): it adds scans, approvals and trials.

## The command

You need Git 2.36 or later, Betterleaks on `PATH`, and a Git remote for the public copy. The default is the branch `main` of the remote `github`. Name another remote with `--remote`. Git takes the login from a credential helper, for example after `gh auth login`, or from an SSH agent. Never write a login into the address of the remote, because the script reads and can print it. `python3 scripts/publish_portable.py --help` lists all options.

Warning: a push to a public repository is public at once. A later snapshot does not remove a value from the history, and the publisher has no option to replace that history.

1. Write your private names into `.local/host-values.deny`: see [deny lists](secret-handling.md#deny-lists). The publisher refuses to start when the list is missing or holds no pattern, for each edition and also with `--no-push`.
2. Check that each private file is on [the list of private files](guides/add-a-public-file.md#keep-a-file-private). Without that list, the publisher takes all tracked files of its folders.
3. Commit your work. The snapshot comes from the committed `HEAD`, never from unsaved edits. The command refuses a dirty working tree, also one with an untracked file.
4. Build and tag the snapshot on this computer only:

   ```sh
   python3 scripts/publish_portable.py --no-push  # build and tag locally, inspect first
   ```

   The publisher first runs [the full check set](guides/full-check.md) when the tree has no matching stamp. Then it looks for content that a public reader must not get. A failure or a finding stops the command before the build.
5. Read the snapshot with `git show portable`. Check that each new file belongs in [the publish set](publishing-reference.md#the-publish-set) and follows [the public reader rules](publishing-reference.md#public-reader-rules). When something must not go out, [reject the snapshot](#reject-a-snapshot).
6. For a release of the kit, go to the first open step of [the release checklist](guides/release-checklist.md). It pushes in step 10, with the stop record. For a private copy, get the approval of the maintainer of the public copy for this snapshot. The core edition has [steps of its own](#core-edition).
7. Push it from the same commit, with the same options as in step 4 without `--no-push`:

   ```sh
   python3 scripts/publish_portable.py            # checks, snapshot, tag, push to the selected remote
   ```

A reader of the published copy can run the same checks.

## Reject a snapshot

Warning: do not run the publisher without `--no-push` before you finish these steps. With an unchanged tree it prints `no change` and pushes the rejected snapshot.

The two commands change only the local snapshot branch and tag, not your files. For the core edition, use the core remote, `portable-core` and a `core/` tag. Never do this for a snapshot that you pushed.

1. Read the published head, the commit of `main` on your public remote. Replace `github` when you use another remote:

   ```sh
   git fetch github main && git rev-parse FETCH_HEAD
   ```

2. Move the branch back and delete the tag of the rejected snapshot:

   ```sh
   git branch -f portable <published head>
   git tag -d portable/<yyyymmdd>-<source sha>
   ```

   When nothing is published yet, there is no published head. Check the name of the remote and of its branch, then delete the branch with `git branch -D portable` in place of the first command.
3. Correct the files, commit, and build again.

## Core edition

The core edition is the published set without the parts of the agent programs other than Pi and without the phone parts of `servr`. `scripts/editions/core.txt` lists these paths, and [marked parts](publishing-reference.md#one-source-for-both-editions) of the shared guides stay out too. It goes to [a repository and a remote of its own](publishing-reference.md#the-two-editions), `tenant-pi-core` and `github-core`.

Publish the full edition first, then the core edition from the same commit. Steps 1 to 3 of [the command](#the-command) must be done for this commit, and its warning holds here too.

1. Build the snapshot on this computer only. Replace `<core remote>` with the name of the Git remote of the core repository:

   ```sh
   python3 scripts/publish_portable.py --edition core --remote <core remote> --no-push
   ```

2. Read it with `git show portable-core`, and check each new file as in step 5 of [the command](#the-command).
3. [Test the archive](#test-the-core-archive).
4. For a release of the kit, go to the first open step of [the release checklist](guides/release-checklist.md). It pushes in step 10, with the stop record. For a private copy, get the approval for this snapshot.
5. Push it, with the class of step 1:

   ```sh
   python3 scripts/publish_portable.py --edition core --remote <core remote>
   ```

### Test the core archive

Before the push, run the full check set on the files of the core:

1. Export the snapshot:

   ```sh
   tmp=$(mktemp -d)
   git archive portable-core | tar -x -C "$tmp"
   ```

2. Install the npm packages of the kept packages in `"$tmp"` as `.github/workflows/checks.yml` does.
3. In the same shell, run the checks. Go on only when the last line is `check: passed`. The scan and `git diff --check` are skipped, because the folder is no Git work tree:

   ```sh
   python3 "$tmp/scripts/check.py" --all
   ```

## History

The history only moves forward: a new snapshot builds only on the published head. [The table of the states](publishing-reference.md#history) says when the publisher stops.

## Offline checks and local stamps

[The reference](publishing-reference.md#offline-checks-and-local-stamps) says when the stamp of a passed check counts.

## Adding a file to the portable set

[Add a file to the public copy](guides/add-a-public-file.md) has the steps, also for a file that stays private.

## Public reader rules

[The rules](publishing-reference.md#public-reader-rules) name the content that must not go out, and what no rule can find.

## Continuous integration

[The checks on GitHub](continuous-integration.md) have a page with their cost and the way to turn them off.
