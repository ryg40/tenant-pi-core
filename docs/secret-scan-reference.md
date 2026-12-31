# Scan reference

This page has the facts of the secret scan of the kit: what it finds, its modes, levels, lists, hooks, and limits. For the steps, read [secret handling](secret-handling.md).

The files of the scan hold more details:

- The comment at the top of `scripts/scan.sh`: what each mode reads, the environment variables, the exit codes, and the host needs. tenant-pi builds no image, so there is no image mode.
- The header of each list file: its format. The files are `scripts/host-values.deny`, `scripts/host-values.regex`, `scripts/host-values.allow`, `scripts/host-values.allow-lines`, and `.gitleaks.toml`.

## What the scan finds

| Class | What it is | When it stops you |
| --- | --- | --- |
| Secret | Text that a rule of `.gitleaks.toml` finds | Always |
| Policy finding | A tracked file that can hide content from the scan | Always |
| Host value | Text that identifies a private host, such as its private network, its host names, its owner names, and its state directories | At level `fail`. At level `warn`, the scan prints a warning. |

## Levels

A release ref must not contain host values, so the default level there is `fail`. Elsewhere it is `warn`. The release refs are:

- the branches `portable`, `portable-core`, and `portable-core/*`;
- the tags `portable/*` and `core/*`.

The push hook also looks at the target of the push. `--level` sets the level by hand.

## Modes

| Mode | Use |
| --- | --- |
| `staged` | The hooks `pre-commit` and `pre-merge-commit` run it. |
| `history <range>` | The commits of a branch before you merge or push it |
| `tree` | The tracked files. `artifactr upload` runs it on a copy of the file that you store. |
| `all` | Before a full release. A patch release does not need it; see [the release checklist](guides/release-checklist.md#gate-5-the-scan-record) |
| `selftest` | After a change of a deny list. It proves that each rule still finds its sample. |

## The deny lists

| List | Holds | Rule ids |
| --- | --- | --- |
| `scripts/host-values.deny`, tracked | Generic patterns only | `host-value-<n>` |
| `.local/host-values.deny`, untracked | The values of one host, on that host | `host-value-local-<n>` |

- A clone of a published snapshot has no local list, and the scan and the checks work without one. Only a release needs it.
- A linked worktree uses its own `.local/host-values.deny` when it has one, and else the list of the main checkout. The two lists are not joined. `SCAN_LOCAL_DENY` names another file.
- The publisher and the push hook refuse a release when the list is missing, holds no pattern, or is not a regular file, for example a pipe.
- For a rule of the local list, the output gives the rule id only, so a scan prints no pattern of that list on the screen, in a hook, or in a log. To see the pattern of `host-value-local-<n>`, read pattern `<n>` of `.local/host-values.deny` on that host.
- `scripts/publish_check.py` reads the same deny lists, the allow list, and the accepted lines for the files of the publish set; see [the public reader rules](publishing.md#public-reader-rules).

## Exceptions

- `scripts/host-values.allow` holds exact URLs that can stay in tracked files.
- `scripts/host-values.allow-lines` holds single lines that the maintainer accepted, by path and hash of the exact text. The hash accepts the line for every deny-list rule, now and later. A changed line is a finding again. Review the list when the deny lists change.
- At level `warn`, the scan skips host-value findings in the paths of `scripts/dev-only-files.txt`. At level `fail`, there is no such exception. A portable snapshot excludes these paths.

None of these three hides a secret finding or a policy finding. The first two also hide no finding of `scripts/host-values.regex`. Only the allowlist by content in `.gitleaks.toml` can accept a text that a secret rule finds; see [the rules for changes](secret-handling.md#rules-for-changes).

## Policy findings

| Policy | Why |
| --- | --- |
| A tracked file named `.gitleaksignore`, `.gitleaksbaseline`, `.betterleaksignore` or `.betterleaksbaseline` | Such a file can hide a finding. |
| A tracked file in `.local/` at the root | `.local/` holds values of one host, and the scan does not report the patterns of its deny list. |
| A tracked archive, database dump or Git bundle | The scan cannot read the content line by line. |

A "gitleaks:allow" or "betterleaks:allow" comment hides no finding, not even a host value.

## Blind spots

The scan does not find or read these:

- The content of an archive in `staged` and `history`, and an archive of a format that the policy check does not know.
- A secret that is split over lines, encrypted, or encoded in more levels than the scan decodes.
- The names and e-mail addresses of authors and committers, tag messages, and notes.
- A commit message, and a commit that Git copies, for example with `git cherry-pick`, until the push. Git runs no hook for the copy.
- A commit or a push without the hooks. They run only where `scripts/install-hooks.sh` ran, they stop after the repository moves, and `--no-verify` skips them.

## Hooks

| Hook | Scan |
| --- | --- |
| `pre-commit` | `scripts/scan.sh staged`. The level follows the current branch. |
| `pre-merge-commit` | The same as `pre-commit`. `git merge` runs this hook, not `pre-commit`, when it records a merge commit without a conflict. |
| `pre-push` | One `scripts/scan.sh history` for the commits that the push sends |

For `pre-push`, the strictest local or remote ref sets the level for the whole push. The level is `fail` when one of them is [a release ref](#levels). The hook refuses a push with such a ref when the local deny list is missing or holds no pattern, also in a clone of the public repository.

Each worktree runs the hooks and `scripts/scan.sh` of its own branch. The comment at the top of `scripts/install-hooks.sh` explains how.

A hook fails closed. When the branch has the scan and the hook script, `scripts/scan.sh`, or the right Betterleaks binary is missing, the commit or the push stops. On a branch that never had the scan, the hook runs no scan and says so.

## The range of a push

The `pre-push` hook scans the commits that the remote does not have. It knows the remote only through the remote-tracking refs `refs/remotes/<remote>/*`. Its result line has the form `pre-push: result <pass|fail>; range <revisions>; level <level>`.

For every release, follow [gate 5](guides/release-checklist.md#gate-5-the-scan-record): the release notes use that line as the snapshot-range record, at level `fail` for a full and for a patch release.

Limits of the range:

- The range is only as current as the last `git fetch <remote>` or `git push` to that remote. An old remote-tracking ref makes the range larger, so the hook can refuse a commit that the remote already has. Then run `git fetch <remote>` and push again.
- After a forced push from another clone or a change of the remote URL, run `git fetch --prune <remote>` before the push.
- A first publication to a new remote has no remote-tracking ref, so the hook scans all of the history. An old finding refuses that push.
- The hook does not scan a commit that the remote has under another ref. To scan all of the history of a ref, run `scripts/scan.sh --level fail history <ref>`.
- The hook trusts each ref under `refs/remotes/<remote>/`. A ref that a person writes with `git update-ref` makes the range smaller, with the same effect as `--no-verify`.
- Do not use two remote names where one is the start of the other, such as `a` and `a/b`.
- The hook does not scan the message of an annotated tag.

## Identities that leave with a portable snapshot

A commit and an annotated tag carry the Git identity of the host that writes them, and the scan does not read [commit metadata](#blind-spots). So `scripts/publish_portable.py` writes the snapshot commit and the tag with a neutral identity and no signature. `--help` names the default identity and the variables and options that change it. A signature is left out also when the Git configuration of the host asks for one, because a signature holds the key identity of the host.
