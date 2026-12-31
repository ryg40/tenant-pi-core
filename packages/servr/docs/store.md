# The store and its files

For the steps, read [store and manage pages](pages.md).

The store is `~/.local/share/tenant-artifactr/store/`, or `$XDG_DATA_HOME/tenant-artifactr/store/` when that variable holds an absolute path. The folder has mode 0700. Each page is one folder `<store>/<slug>/`:

| File | Content |
| --- | --- |
| `source` | The bytes of the uploaded file, unchanged |
| `meta.json` | The facts of the page |
| `thumb-<key>.jpg` | The picture that the server made |
| `picture-<key>.jpg` | The picture that you gave |
| `.replacing` | A marker while a replace runs, or after one that was interrupted |

`artifactr` builds a new page under a scratch name and then renames it, so the server never shows half a page.

## The facts of a page

`meta.json` has these keys:

| Key | Value |
| --- | --- |
| `slug` | 32 random characters that are safe in a URL |
| `title`, `titleFrom` | The title, and where it came from: `given`, `content`, or `file` |
| `fileName`, `contentType`, `byteSize` | The facts of the file |
| `repo` | The repository name, never the URL of the remote |
| `createdAt` | The time of the first upload |
| `updatedAt`, `revision` | After a replace: its time, and the number of replaces |
| `archivedAt`, `move` | The time of the archive, and the number of moves for this revision |
| `givenPicture` | The ID of a picture that you gave |

A new slug does not start with `-`, but one of an older upload can. Give such a slug as `--replace=SLUG`, or after `--`, for example `artifactr delete -- SLUG`.

The repository name is the value of `--repo`. Without it, it is the last part of the URL of the Git remote `origin` without `.git`, else the folder name of the main checkout, else none.

## The title

The title is the first of these that exists:

1. The value of `--title`.
2. In HTML, the first `<title>`, else the first `<h1>`. In Markdown, the line `title:` of a front matter block at the top, else the first `#` heading outside a code block. Only the first 256 KiB of the file count.
3. The file name without its extension. This also holds when the title in the content is the file name.

Each title is one line of at most 200 characters without control and format characters.

A remote store follows the same rule on HOST. The title is the same only with the same version of the command and of Python on both computers, because the HTML parser of Python can differ.

`artifactr retitle` works on pages whose title is a file name. It changes only `title` and `titleFrom`. The version of the page stays, so an open page shows the new title only after a reload, and the event channel sends no message. It leaves out a record that would grow over 64 KiB, names its slug, and exits with code 2.

A record from before the key `titleFrom` has no origin. `retitle` then treats a title that is empty or equals the file name as a file-name title. Upper and lower case do not count.

## Replace

- `slug` and `createdAt` stay. `revision` goes up by 1. The file name, the type, and the size come from the new file.
- A file-name title takes the title of the new content when there is one.
- `artifactr` first writes both new files beside the old ones. When that fails, the page does not change. It then moves `source` into place, and after it `meta.json`. Between the two moves, a reader can get the new bytes with the old title and type. A reader never gets half a file.
- When the second move fails, the page keeps that state. The command says `cannot replace` and exits with code 2. A new `--replace` of the same slug repairs it.
- While the marker `.replacing` is there, the app pages refuse to archive, restore, or delete the page with 409 and the code `REPLACE_INTERRUPTED`, no picture goes out, `artifactr thumb` refuses the page, and the retention keeps it. The other commands still work.

## Archive, retention, and delete

- Archive and restore change only `archivedAt` and `move`. They free no disk space and change no version.
- The retention is the key `retentionDays` of [the settings](settings.md). The server checks the store at its start and then once an hour, and it reads the setting each time. The age of a page counts from `updatedAt`, else from `createdAt`. `artifactr list` and the line `expires:` of an upload use the same rule.
- Before the retention deletes a page, it takes the lock of a replace and reads the page again, so a page that you just replaced stays. `artifactr retention <days>` names the pages with the marker `.replacing` apart, with the repair.
- `artifactr delete` and the retention delete only a folder directly in the store whose name is a slug and whose `meta.json` names that slug. They never follow a link.
- A delete first renames the folder to a scratch name that starts with `.`, so the page leaves the list in one step. When the removal then fails, the scratch folder stays. The command names its path and exits with code 2. The retention writes the name to the server log.

The folders of an earlier kit version stay as they are. See [take over the pages of an earlier kit version](pages.md#take-over-the-pages-of-an-earlier-kit-version).
