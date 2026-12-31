# Store and manage pages

`artifactr` stores HTML and Markdown files as pages and prints a link for each one. [The store](store.md) has the files and the exact rules.

SLUG is the last part of a view link `/v/<slug>`. `artifactr list` prints the slug of each page.

With [a remote store](remote-store.md), `upload`, `thumb`, `list`, `open`, `archive`, `restore`, and `delete` work on the other computer. Open the links there, because the servr of each computer shows only its own store. To use the store of this computer for one call, put `--here` first, for example `artifactr --here list`.

## Store a page

You can store a file of the type `.html`, `.htm`, `.md`, or `.markdown`, in UTF-8, up to 10 MiB. The upload needs no running server.

1. Go to the folder of the repository that the page is about. Without `--repo`, the page gets the name of that repository.
2. Run `artifactr upload FILE`. Add `--title TEXT` for a title of your own, or `--repo NAME` for another repository name. [The title rule](store.md#the-title) says which title the page gets without `--title`.
3. Open the link after `view:` in the output. The browser needs a running server (`servr start`) and the [login](login.md).

The link names `127.0.0.1`, so it works only on the computer of the server, or through a [port forward](../README.md#open-the-pages-from-another-computer) to it. To give the page to another person, send the file, because [the login key opens all of servr](../README.md#start-servr-and-store-the-first-page).

## When the secret scan stops an upload

`artifactr` scans each file for secrets before it stores the file. Exit code 5 means that the store got nothing. The error output says which case you have:

- `the scanner reported a finding`: the file holds a secret, or text that a policy of the kit does not allow. The lines before this message show the report of the scanner.
  1. Remove the finding from the file.
  2. Run the same upload again.
- `the scanner could not run` or `the scanner did not run`: a tool is missing or failed, for example the program Betterleaks. [Install Betterleaks](../../../docs/secret-handling.md#install-betterleaks), then upload again. `artifactr doctor` names the scanner in its line `scanner:`, but `doctor: PASS` does not say that the scan works.

Do not go around the scan. No option of `artifactr` switches it off.

The scan is `scripts/scan.sh --level warn tree` of the kit. It reads a copy of the file in a scratch Git repository, with the same bytes that go into the store. A CLI outside a kit tree has no scanner. It prints one warning line and stores the file, or sends it to a remote store, without a scan.

## Replace a page and keep its link

Warning: a replace has no undo. The old file is gone. With a remote store, the command replaces the page on the other computer.

1. When the page has a picture that you gave it, add `--thumb IMAGE` to the next command, because a new version without it loses that picture. Run `artifactr upload FILE --replace SLUG`.
2. In an open viewer, press **Reload**.

The title and the repository name stay, unless you give `--title` or `--repo`. An archived page stays archived. An unknown slug, a wrong file type, or a scan finding changes nothing.

When a page shows that its replacement was interrupted, run the same command again with the file. The page offers no **Retry** for this case.

## Give a page a picture

The list shows a picture of the first screen of each page. Give your own picture when the first screen does not show what matters, or when the page loads slowly or loads data from the network:

- For a new page, run `artifactr upload FILE --thumb IMAGE`. A refused picture stores nothing.
- For a stored page, run `artifactr thumb SLUG IMAGE`. A refused picture changes nothing.

IMAGE is a PNG, JPEG, or WebP file up to 10 MiB. [Pictures of the pages](pictures.md) says what the computer needs and why a page can have no picture.

## Archive and restore pages

An archived page leaves the main list. Its link still works, and it still uses disk space.

- `artifactr archive SLUG [SLUG ...]` moves pages to the list `/artifactr/archive`.
- `artifactr restore SLUG [SLUG ...]` moves them back.

Both commands check each slug before they change a page. The archive does not protect a page: `artifactr delete` and the [retention](#delete-old-pages-by-age) also remove archived pages.

## Delete pages

Warning: a delete has no undo. With a remote store, the command deletes on the other computer. Use `artifactr archive` to keep a page out of the main list.

Run `artifactr delete SLUG [SLUG ...]`. It prints one `deleted:` line for each page. When one slug names no stored page, it deletes nothing and exits with code 2.

In the browser, you can delete only an archived page, on `/artifactr/archive`.

## Delete old pages by age

Without a setting, the server deletes no page. `artifactr retention` prints the present setting. The setting and these steps are for the store of this computer, also when you use a remote store. For the pages on the other computer, do the steps there.

Warning: after you set a number of days, the server deletes each page whose last upload or replace is older, also an archived page. A running server starts within one hour. A delete has no undo.

1. Run `artifactr --here list` and look at the pages that you want to keep. To start the time of an old page again, [replace it](#replace-a-page-and-keep-its-link). The replace has no undo, and a picture that you gave the page needs `--thumb IMAGE` again. For that page, run `artifactr --here upload FILE --replace SLUG`.
2. Run `artifactr retention <days>`, with a number from 1 to 3650. The command itself deletes nothing. It counts the pages that are too old now, and the server deletes them at its next check.

`artifactr retention none` removes the setting.

## Repair titles that are file names

1. Run `artifactr retitle`. It changes nothing. For each page whose title came from its file name and whose content has a title, it prints one line `slug<TAB>old title<TAB>new title`, then a count.
2. To write these titles, run `artifactr retitle --apply`. A title that you gave with `--title` stays.

The command works only on the store of this computer. With a remote store, it exits with code 2. Then run `artifactr --here retitle` for the pages on this computer.

## Take over the pages of an earlier kit version

An earlier kit version had other names for the server and its folders. `servr migrate` copies the configuration files and the stored pages into the folders of servr, one time on each computer. It deletes and moves nothing.

Read [the steps of the rename](../../../docs/guides/one-time-update-steps.md#2026-11-28-the-servr-rename) before you update the kit, because the first step comes before the update. `servr migrate --dry-run` prints the plan and changes nothing.

The command refuses in these cases:

- A server of the old or the new version answers on the configured port.
- A target folder holds other content.

A second run says `already migrated`. The command leaves each other file of the old configuration folder, for example a token of the hosted artifact service.
