# Add a file to the public copy

This page is for a person who adds a document, a script or a package to the kit and publishes [a clean copy](../publishing.md). It also says how to keep a file out of that copy.

## Add a file

1. Check that the file may be public. It holds no secret, no private name of a person, computer, domain, account or project, no path of your home directory and no reference to a private tracker. [The public reader rules](../publishing-reference.md#public-reader-rules) name what a check can find, and what only you can see.
2. Put the file into its place. The first case that fits says whether you change `scripts/publish_check.py`:
   - A new package: add its folder to `PUBLISH_DIRS` in the same change. Add none of its files to `PUBLISH`.
   - `scripts/`, `tests/`, `docs/` and the packages in `packages/` that `PUBLISH_DIRS` lists: a new file enters the public copy by itself.
   - Each other place: review the file, then add its exact path to `PUBLISH`. Else the publish check fails with `unreviewed_file: repository inventory`.
3. Is the file only about an agent program other than Pi? Then add its path to `scripts/editions/core.txt`, so that it stays out of the core edition. Mark each link to it in a shared page. Mark the parts of a shared page that only the full edition has too: see [the markers](../publishing-reference.md#one-source-for-both-editions). [The full check set](full-check.md) also checks the core edition.
4. Add the file with `git add <file>`. The checks read the tracked files.
5. Run the checks by hand, because the everyday check does not run the publish rules:

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/publish_check.py --public
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/publish_check.py
   python3 scripts/check.py --tier fast
   ```

   The first command lists each finding of the public reader rules. It finds your private names only with a filled [local deny list](../secret-handling.md#deny-lists). The second is the publish check, which stops at the first finding.
6. Commit the file. The hook scans the commit when [the hooks](../secret-handling.md) are installed.

The file goes out with the next snapshot that you push.

## Keep a file private

Warning: without an entry in this list, each tracked file in the folders of step 2 goes into the public copy. That includes a private file in which no check finds anything.

1. Review the file, then write its path into `scripts/dev-only-files.txt`: one path on each line, from the root of the repository, or a folder that ends in `/`. The header of the file gives the format. The list itself is never published. A public copy has no list, because the files are not there.
2. Check that no public page links to the file.
3. Run `PYTHONDONTWRITEBYTECODE=1 python3 scripts/publish_check.py`. Each entry must match a tracked file, and an entry cannot remove a file of `PUBLISH`.

An entry works for the next snapshots only. A file that you pushed before stays in the public history.
