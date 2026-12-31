# Publisher reference

This page has the rules of `scripts/publish_portable.py`, which makes [the public copy](publishing.md), and of the checks that it runs: the snapshot, its history, the two editions, the marked text and the content that must not go out.

## The snapshot

- The publisher copies only the publish set. The public history contains snapshots, not the history of your source.
- Each snapshot commit has the previous snapshot as its parent. So a repository downstream takes a new one with `git fetch` and `git merge`.
- The commit message and the annotated tag carry the update block of the release notes. A client reads it with `git log -1`.
- The commit and the tag carry [a neutral identity](secret-scan-reference.md#identities-that-leave-with-a-portable-snapshot).
- The branch and the tag `portable/<yyyymmdd>-<source sha>` move together. When the tag exists or the branch changed in between, neither moves.
- An unchanged tree makes no commit and no tag. The next push still sends the existing tag of that snapshot. When that tag has another class or another source commit, the publisher stops.

## Offline checks and local stamps

`python3 scripts/check.py --all` on a clean tree, with tier `full` and no skipped part, writes a stamp for the hash of that tree into the Git metadata. All worktrees of one clone share the stamps. A stamp is never pushed.

- Other runs write no stamp and remove none. A missing stamp does not fail the checks.
- `python3 scripts/check.py --stamp-status` exits 0 for a matching stamp on a clean tree, else 1. A match also needs the same version of the check set, the same Python version and the same client details.
- The publisher prints the record of a matching stamp and does not repeat the checks. Else it runs the full check set and requires `check: passed`.
- A stamp records offline evidence. It qualifies no live service and approves no publication.
- [A check on a second computer](guides/remote-check.md) writes a remote stamp into the folder `check-stamps/remote`. `--stamp-status` names it, but the publisher does not accept it.

## History

The publisher refuses to push onto a remote history that is not the parent of the snapshot, and has no option to replace or restart a history.

Before the long checks, it reads the branch `--remote-branch` on the remote `--remote` (default: `github` and `main`) with `git ls-remote`, at the push URL. It compares the result with the local snapshot branch and tags, and again before it writes. For the core edition, read `portable-core` and `core/*`:

| State of the local `portable` | Result |
| --- | --- |
| It is the published head | The build goes on. |
| No local branch and no remote branch, the first snapshot | The build goes on. |
| It has a commit that the remote does not have, for example a rejected snapshot | The publisher stops before the long checks and writes no commit, branch or tag. One line names the commit, the command that moves the branch back, for example `git branch -f portable <published head>`, and `git tag -d` for each local tag of an unpublished snapshot on the published head. |
| It is behind or on another chain | The publisher stops in the same way. The command starts with `git fetch` when the published head is not in the local repository. |
| It is the published head, but a local `portable/*` tag points at a later commit, for example a rejected snapshot | The publisher stops before the long checks. One line names each such tag and the command `git tag -d <tag>`. |
| A local `portable/*` tag is on another chain, for example an old history that the published head does not contain | The build goes on. |
| The remote cannot be read (no network, no remote, no access) | The publisher stops before the long checks. |

An unchanged tree writes nothing. So the push run after a build with `--no-push` works while the local branch is one snapshot ahead, and the tag of that waiting build does not stop it. Before the next build of a changed tree, [reject the waiting snapshot](publishing.md#reject-a-snapshot) or finish it: a kit release by step 5 of [the release checklist](guides/release-checklist.md), a private copy from step 5 of [the command](publishing.md#the-command).

`--skip-chain-check` builds without reading the remote and prints `chain check skipped`. Use it only for an offline build that you do not push, or when you checked by hand that the local `portable` is the published head. It does not see the tag of an unpublished snapshot. Such a tag then counts as the previous release: it changes the update lines and shortens the next list of changes.

## The two editions

| Rule | Full edition | Core edition |
| --- | --- | --- |
| Repository and remote | `tenant-pi`, the remote `github` by default | `tenant-pi-core`. `--remote` is required |
| Local branch | `portable`. Refuses `portable-core` and `portable-core/*` | `portable-core`. Refuses each branch other than `portable-core` and `portable-core/*` |
| Tag | `portable/<yyyymmdd>-<source sha>` | `core/<yyyymmdd>-<source sha>` |
| Refused remote | With a remote `github-core`: that remote, and each remote or URL with the same push URL | `github`, each remote with the same push URL, a URL or a path in place of a name. Without a remote `github` there is nothing to compare, so the publisher refuses too |

The comparison of the push URLs covers the HTTPS, SSH and SCP forms. For SSH and SCP it resolves host aliases with `ssh -G`, and reads `ssh.github.com` with port 443 as `github.com`. A wrong remote stops the publisher before any check, build or write.

The core edition is the publish set without the paths in `scripts/editions/core.txt` and without [the marked parts](#one-source-for-both-editions). Before the publisher writes a commit or a tag, it checks the finished core tree:

1. `scripts/edition_check.py` in fail mode, with the file list of the source commit (`--source`). Exceptions are in `scripts/editions/core-allow.txt`. The words of `scripts/editions/core-words.txt` in kept text files (`names-harness`) are printed and counted, and stop nothing.
2. `scripts/doc_check.py`. A link in a kept line to a file of the edition list, or to a heading in a full-only part, stops the build.

The three lists stay in the published tree. One function, `snapshot_tree` in `scripts/publish_portable.py`, builds the tree of an edition for the history check, the edition check, the snapshot and the export of `scripts/codeql_scan.py`. So each of them reads the text of the core. The public reader check reads the source text of the core files. The core keeps its lines unchanged, so that check finds each finding of the core text too.

## One source for both editions

A guide that both editions have is written once. A part that only the full edition keeps stays in place, marked with an HTML comment:

```text
<!-- edition:full -->
One or more lines of the full edition only.
<!-- /edition:full -->

| A table row or a list item of the full edition only | <!-- edition:full-line -->
```

- A block marker is alone on its line. The line marker ends its line. Use the line marker for a table row: a marker line between two rows ends the table.
- The core snapshot leaves out each block with its two marker lines, and each marked line. When a removed block stood between two empty lines, one of them goes too. The full snapshot keeps the text and the markers. A Markdown viewer does not show them.
- JSON has no markers. In each `package.json`, the core snapshot leaves out the names in the list `files` that name no file of the core.
- An unbalanced, nested or unknown marker stops the publisher in both editions, before the long checks. A comment that starts with `edition` or `/edition` is a marker.
- Only Markdown files are read for markers. `scripts/edition_blocks.py` holds the rules.
- A long part that is only about another agent program goes into its own file, and `scripts/editions/core.txt` lists that file. The shared guide keeps one link to it in a marked block.
- Write a sentence that names all agent programs so that it is true with Pi alone, and add the rest in a marked part. A link in the core text must not point into a marked part or to a file of the list.

**Markers and code.** A marker in a fenced code block or in inline code is text. These cases stop the publisher:

- A code fence without an end.
- A marker in a fence whose first line has an indent of four or more columns: that line can be an indented code line.
- A closing fence that closes only in a list item, because it is deeper than three columns and deeper than the opening fence. Give it the indent of the opening fence.

A line that starts with three backticks and has another backtick after them is inline code, not a fence. A fence line more than three columns deeper than the opening fence is a code line, not a closing fence.

## The publish set

`scripts/publish_check.py` selects the files: `PUBLISH` has exact paths and `PUBLISH_DIRS` has folders. [The steps to add a file](guides/add-a-public-file.md) use both.

- The rule of a package folder leaves out its technical folders, such as installed dependencies and build output.
- `scripts/dev-only-files.txt` excludes files of your private copy. It is optional.
- The components with the source kind `tree` in `config/manifest.json` are folders in `packages/`. The folder rules publish them, so each `tree` path exists in a snapshot. A kit can leave out the whole folder of such a component. The validator fails for a folder that is only partly there. The manifest holds no repository URL for these components.
- The publisher checks the set when it makes a snapshot. The everyday check does not.

## Public reader rules

A snapshot is for a reader outside your private copy. `scripts/publish_check.py` fails when a file of the publish set holds content of a class that a pattern can find:

| Rule id | Finds |
| --- | --- |
| `tracker-reference` | A reference to an entry of a private tracker: the word for an issue or a ticket and then a number, a planning map with a number, a decision with a letter code, or the name of a repository, a hash sign and a number. |
| `machine-path` | A path of the home directory of the administrator, or of the stack directory of one host. |
| `host-record` | A record of work on one host: the phrase for one reference machine, a record word such as "observed" or "verified" with a date in the same line, or a date with a phrase for one host in the same line. |
| `host-value-<n>`, `host-value-local-<n>` | A literal pattern of a deny list of [the scan](secret-handling.md#deny-lists), in any case. |

Write the lasting fact in place of such content, for example "Observed with Pi 1.0.2: ..." or "Not verified: ...".

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/publish_check.py` | The publish check. It stops at the first finding. It also looks for patterns of private keys and tokens in each file. |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/publish_check.py --public` | One line `<rule id>: <path>:<line>` for each finding of the whole set, never with text of the file or a pattern of a deny list. The last line says whether a local deny list was used. A list with no pattern counts as no list. |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/publish_check.py --public --hashes` | `<path><TAB><sha256>` for each line with a finding, the form of an entry of `scripts/host-values.allow-lines`. |

The check finds the local deny list as `scripts/scan.sh` does. A clone of the public copy has no local list, and the check works without one. The publisher does not.

The two exception lists of the scan apply. A line of `scripts/host-values.allow-lines` gives no finding of any of these rules. Add a line only after review.

**What the rules cannot find.** Review each new file before you commit it:

- A pattern finds a form, not a meaning. The check is not a full audit for secrets.
- An account name, a domain or a host name is a finding only when a deny list holds it. Keep such a value in `.local/host-values.deny`. Do not write it into a tracked file.
- No rule finds a path in the home directory of a real user, the name of a person or an agent, or the provider or model that one host uses.
- A letter code with a number, without the word "decision" before it, is not a finding.
- The check reads the files of the working tree, not the Git history or a commit message. `scripts/scan.sh` reads those for the deny lists.
