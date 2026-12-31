# Secret handling: set up the scan and act on a finding

`scripts/scan.sh` finds secrets and host values before they go to a remote. It needs no network.

- **For `artifactr upload`**, [install Betterleaks](#install-betterleaks). When the scan then finds something in your file, see [a stopped upload](../packages/servr/docs/pages.md#when-the-secret-scan-stops-an-upload) and [a false finding](#a-false-finding).
- **To commit or push in a clone**, install Betterleaks, then [install the hooks](#install-the-hooks).
- **When a scan stopped you**, go to [what to do](#when-a-scan-stops-you).
- **Before a release**, fill [the local deny list](#deny-lists).

[The scan reference](secret-scan-reference.md) has the modes, the levels, the lists, the range of a push, and the blind spots.

## Install Betterleaks

<a id="scanner"></a>Betterleaks is the scanner. The scan needs exactly the version that `BETTERLEAKS_VERSION` in `scripts/scan.sh` pins. A missing binary or another version stops the scan with exit code 2. `BETTERLEAKS_BIN` names another binary.

The commands are for linux x64. On another platform, change them first:

- **linux arm64:** in steps 2, 3 and 5, use the file name `betterleaks_1.9.0_linux_arm64.tar.gz`, with [its checksum](#pinned-checksums) in step 3. Leave out step 6.
- **macOS:** do the same with `betterleaks_1.9.0_darwin_arm64.tar.gz`. In step 3, use `shasum -a 256 -c` in place of `sha256sum -c`. [The macOS guide](guides/macos.md#scanner-the-betterleaks-binary) gives the other differences.

1. Make an empty directory and go into it.

   ```sh
   cd "$(mktemp -d)"
   ```

   `pwd` must print the new directory.

2. Download the archive.

   ```sh
   curl -fsSLO https://github.com/betterleaks/betterleaks/releases/download/v1.9.0/betterleaks_1.9.0_linux_x64.tar.gz
   ```

   It must end with exit code 0.

3. Check the archive against the pinned line.

   ```sh
   echo 'f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7  betterleaks_1.9.0_linux_x64.tar.gz' | sha256sum -c
   ```

   The command must print `betterleaks_1.9.0_linux_x64.tar.gz: OK`. Stop at any other output.

4. Optional, with `cosign`: check the signature of `checksums.txt`. Download `checksums.txt` and `checksums.txt.sigstore.json` from the release into the same directory, then run:

   ```sh
   cosign verify-blob --bundle checksums.txt.sigstore.json \
     --certificate-identity https://github.com/betterleaks/betterleaks/.github/workflows/release.yml@refs/tags/v1.9.0 \
     --certificate-oidc-issuer https://token.actions.githubusercontent.com \
     checksums.txt
   ```

   The command must print `Verified OK`. Then compare the line of your archive in `checksums.txt` with the pinned line. Not verified: this signature check. The kit was not tested with `cosign`.

5. Extract only the binary.

   ```sh
   tar -xzf betterleaks_1.9.0_linux_x64.tar.gz betterleaks
   ```

6. Check the extracted binary (linux x64 only).

   ```sh
   echo '0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1  betterleaks' | sha256sum -c
   ```

   The command must print `betterleaks: OK`. Stop at any other output.

7. Install the binary into an existing directory on `PATH`. `/usr/local/bin` needs root. Without root, use a directory of your own in its place, for example `~/.local/bin`.

   ```sh
   install -m 755 betterleaks /usr/local/bin/betterleaks
   ```

8. Check the version.

   ```sh
   betterleaks version
   ```

   The command must print `1.9.0`. At another version, `command -v betterleaks` shows which binary comes first on `PATH`. Put the folder of the new one before it.

9. Go back to the folder where you were, with `cd -`. For the hooks and the tests, go to the root of your clone.

### Pinned checksums

The [Betterleaks v1.9.0 release](https://github.com/betterleaks/betterleaks/releases/tag/v1.9.0) has one archive for each platform. The checksums of the archives come from its `checksums.txt`.

| File | SHA-256 |
| --- | --- |
| `betterleaks_1.9.0_linux_x64.tar.gz` | `f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7` |
| `betterleaks_1.9.0_linux_arm64.tar.gz` | `1d39116e0a58dc94574715e2aa12a2dbd5062f193eee3fec011fef6ba06bd13b` |
| `betterleaks_1.9.0_darwin_arm64.tar.gz` | `83dd7eaab13d44a1e8e347a17064cdef153a1478db473276d41b38d55613d3f2` |
| `betterleaks`, extracted from the linux x64 archive | `0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1` |

The extracted binary has a pinned checksum for linux x64 only. On the other platforms, the checksum of the archive covers the binary.

<a id="hooks"></a>
## Install the hooks

The hooks [scan](secret-scan-reference.md#hooks) the staged changes and file names at `git commit` and `git merge`, and the commits with their messages at each push. A hook fails closed: when the right Betterleaks binary is missing, the commit or the push stops.

Warning: `core.hooksPath` is shared configuration. One run of `scripts/install-hooks.sh` changes the main checkout and each worktree.

1. Go to the root of the clone and install the hooks:

   ```sh
   scripts/install-hooks.sh           # install the dispatcher, set core.hooksPath
   ```

   When `core.hooksPath` already names another folder, the install stops with exit 1 and changes nothing. After a move of the clone, see [the repository moved](#after-the-repository-moves).

2. Check them:

   ```sh
   scripts/install-hooks.sh --check   # exit 0 if installed and current
   ```

Only to remove the hooks, run `scripts/install-hooks.sh --uninstall`.

## When a scan stops you

A finding names the file, the line, and the rule, and in a push also the commit. It never shows the secret value. The word at the start of the line says how strict it is: `FAIL` stops you, `warn` does not.

| You see | Do this |
| --- | --- |
| `no Betterleaks binary` or `Betterleaks binary is ..., need 1.9.0` | [Install Betterleaks](#install-betterleaks), then repeat your command. |
| `FAIL  secret` | [Remove the text](#remove-the-text). When it is no secret, see [a false finding](#a-false-finding). |
| `FAIL  host value` | [Remove the text](#remove-the-text): it names a private host, and the scan ran at level `fail`, for example for a release. When it names none, see [a false finding](#a-false-finding). |
| `FAIL  policy` | The file can hide content from the scan; see [the policy findings](secret-scan-reference.md#policy-findings). [Remove the text](#remove-the-text): the correction is `git rm --cached <file>`, which keeps the file on your disk. If Git refuses an empty amend, add `--allow-empty`. |
| `a release ref needs a filled local deny list` | Fill [the local deny list](#deny-lists). |
| `restore scripts/ from the index or from HEAD`, or `scripts/scan.sh is not in the working tree, but it is in the index or in HEAD` | Restore only the file that the message names as missing, and only when nothing stands at its path: `git restore <file>`, or, when its deletion is staged, `git restore --source=HEAD --staged --worktree <file>`. |

Warning: `git commit --no-verify` and `git push --no-verify` skip the hooks. Do not use them to get past a finding.

### Remove the text

For `(file names)` or `(commit message)` in place of a file, change only the name or the message.

1. When the text is a real secret that already left this computer, revoke it at its service first.
2. **In a stopped commit**, correct the file, stage it, and commit again.
3. **In a stopped push**, change the commit that the finding names, because the scan reads each commit and a new one on top does not help. Do so only with unpushed commits.
   - **The last commit:** correct the file, stage it, and run `git commit --amend`.
   - **An earlier commit:** run `git log --merges <commit>^..HEAD`. When it prints a commit, stop and ask the maintainer of the repository: the rebase can lose merge changes.

     Warning: the rebase can replace an ignored file, for example in `.local/`, with an old version. Copy it out of the clone first.

     Git refuses a rebase with uncommitted changes, so correct nothing yet. Start `git rebase -i <commit>^` and mark that commit `edit`. When Git stops there, correct and amend as for the last commit, then run `git rebase --continue` until it ends.

   Push again only when `git diff --stat '@{1}' HEAD` shows just your correction against the old branch.

### A false finding

First change the text. Then you need no exception:

- **A sample value.** Write a placeholder that the scan accepts, for example `<your-key>`, `$MY_KEY`, or `changeme`. In a test, build the value at run time from parts, as `tests/test_scan.sh` does.
- **A private address in an example.** Use an address of a documentation range, for example `192.0.2.7`.
- **A version number that looks like a private address.** Write it without a blank after the operator, `>=<version>`.
- **A file that is no archive or database dump, but has such a name.** Give it another name.

When the text must stay as it is, ask the maintainer of the kit for an exception. Only these exist:

| Finding | Exception |
| --- | --- |
| A secret | A narrow entry by content in `.gitleaks.toml`; see [rules 1 and 2](#rules-for-changes). |
| `host-value-<n>` or `host-value-local-<n>`, a pattern of a deny list | An exact URL in `scripts/host-values.allow`, or the line in `scripts/host-values.allow-lines`; see [rule 6](#rules-for-changes). |
| A host value of `scripts/host-values.regex`, for example `host-value-private-10` | None. |
| A policy finding | None. |

A comment such as `gitleaks:allow` or `betterleaks:allow` hides nothing. An ignore file such as `.gitleaksignore` is a policy finding itself.

## After the repository moves

Warning: after a move, `core.hooksPath` names the old path. Git then finds no hook, and commits and pushes go through with no scan and no message.

1. From the root of the moved clone, run `scripts/install-hooks.sh --check`. It prints the folder that `core.hooksPath` names now, and the expected one.
2. Only when it names the `scan-hooks` folder at the old path of this repository, remove the setting:

   ```sh
   git config --unset core.hooksPath
   ```

3. Run `scripts/install-hooks.sh`, then `scripts/install-hooks.sh --check`. The check must exit 0.

## Deny lists

A release needs a filled local deny list, because without it no check finds a private name. [The publisher](publishing.md#the-command) and the push hook refuse a release without one.

Warning: do not copy a line of the local list into a tracked file, a report, or a commit message. That puts the host value where the scan forbids it.

1. In the main checkout, on the computer that builds the release, run `mkdir -p .local` and open `.local/host-values.deny`. Git ignores this file.
2. Write each private name into it, one on a line: host names, domains, account names, private projects, and paths.
3. Run `scripts/scan.sh local-list`. Exit code 0 means that the list holds a pattern.
4. Run `scripts/scan.sh selftest`. It proves that each rule finds its sample.

No check sees whether the list is complete. [The reference](secret-scan-reference.md#the-deny-lists) says which list a worktree uses and how a finding names its rule.

## Rules for changes

These rules are for the maintainer and for each person who changes a rule of the scan.

1. Allowlist secrets by content only: `regexes` or `stopwords` in `.gitleaks.toml`. Do not add `paths` for secret rules. A path allowlist hides each future secret in that path.
2. Keep each allowlist entry narrow. Write the reason in a comment above it.
3. An allowlist must not name a host-value rule in `targetRules`. The scan stops with exit 2 when it does.
4. Test each change of the scan:
   - After a change of `.gitleaks.toml`, `scripts/scan.sh` or a tracked `scripts/host-values.*` file, run `sh tests/test_scan.sh`. When one of these files is staged, the pre-commit hook also runs `scripts/scan.sh selftest`. It does not for `scripts/host-values.allow-lines`.
   - After a change of `.local/host-values.deny`, run `scripts/scan.sh selftest`.
5. Do not add a value of a real host to `scripts/host-values.deny`. Add it to `.local/host-values.deny`.
6. Add a line to `scripts/host-values.allow` or `scripts/host-values.allow-lines` only after a decision of the maintainer. Then follow [the accepted host values](#accepted-host-values-in-the-publish-set).
7. `scripts/host-values.regex` must not contain an address. Its header gives the format of a rule and its sample.
8. Do not write a token or a host value into a tracked file, also not into a test. Build it at run time from parts, as `tests/test_scan.sh` does.
9. Do not use `gitleaks:allow`, `betterleaks:allow`, `.gitleaksignore`, `.betterleaksignore`, or a baseline to accept a finding. Correct the content, or add a narrow content allowlist (rules 1 and 2).

`.gitleaks.toml` keeps the rule set of gitleaks v8.30.1 under Betterleaks. Its header lists the differences from the default configuration. A change of the rule set is a separate decision. For it, take the default configuration of the new rule set, apply the differences of the header again, and run `sh tests/test_scan.sh`.

### Test

Run the test from the root of the clone:

```sh
sh tests/test_scan.sh
```

The test needs the Betterleaks binary of the pin. It runs offline in temporary repositories under `/tmp`, installs the hooks only in a temporary clone and does not change the configuration of this repository.

### Update Betterleaks

1. Choose the new version. Change `BETTERLEAKS_VERSION` in `scripts/scan.sh`.
2. On this page, replace the version, the file names and the checksums, in [the pinned checksums](#pinned-checksums) and in the install steps. The archive lines come from the new `checksums.txt`. Replace the checksum of the extracted binary too.
3. Change the version and the archive checksums in the Betterleaks step of `.github/workflows/checks.yml`. A development repository that keeps its own copy of the step gets the same change.
4. Find the other places with the old version, for example in the macOS guide: `git grep -n -F '<old version>'`.
5. Install the new binary with [the changed steps](#install-betterleaks).
6. Requalify: run `sh tests/test_scan.sh` from the root of the clone. Each test must pass.

## Accepted host values in the publish set

The lines of `scripts/host-values.allow-lines` stay in the portable publication. The maintainer accepted each one by path and hash. The list accepts the text, not a line number. With this list, a scan at level `fail` on the tree of `portable` passes.

No line holds a host value. Each line is sample data of a tracker feature, for example a synthetic fixture of the tracker tests. The rule `tracker-reference` of the public reader check finds the form "issue" or "ticket" with a number, and it cannot tell sample data from a reference.

To change the list:

- A new or changed line needs a decision of the maintainer. Then add its path and hash to the file.
- Record a new rule, value class or reason in this section. Do not write a host value here.
- Delete an entry that matches no file.

## The other subjects of this page

- <a id="what-the-scan-finds"></a><a id="exceptions"></a><a id="policy-findings"></a><a id="blind-spots"></a>What the scan finds and what it does not: [the scan reference](secret-scan-reference.md).
- <a id="the-range-of-a-push"></a>The commits that the push hook scans: [the range of a push](secret-scan-reference.md#the-range-of-a-push).
- <a id="identities-that-leave-with-a-portable-snapshot"></a>The Git identity in a release: [identities that leave with a portable snapshot](secret-scan-reference.md#identities-that-leave-with-a-portable-snapshot).

### Project session launchers

How to start an agent with the secrets of one project, and what `credsync` records about each start: [start agents with the secrets of a project](guides/project-secrets.md).
