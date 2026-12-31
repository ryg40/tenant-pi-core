# Hermes as a source

A Hermes source shows the memory that `pi-hermes-memory` keeps for Pi in [the memory viewer](../../README.md). One entry is one row of its database, or one entry of a memory file. The viewer reads the files on this computer and sends nothing.

## The entry in the settings file

Do the steps of [Add a source](../add-a-source.md#add-a-source). Replace the folders with those of your Pi profile. For the profile `main`, they are as in this example:

```json
{
  "sources": [
    {
      "id": "hermes",
      "type": "hermes",
      "mode": "live",
      "path": "/home/me/.pi/profiles/main/pi-hermes-memory",
      "projectsPath": "/home/me/.pi/profiles/main/projects-memory"
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `path` | The Hermes folder, with `sessions.db`, `MEMORY.md`, `USER.md` and `failures.md`. The folder must exist. Each file can be missing |
| `projectsPath` | Optional: the folder with one folder for each project. When you name it, your user must be able to read it |
| `refreshSeconds` | How long the index stays. Default: 60 |

[The common fields](../add-a-source.md#the-settings-file) are `id`, `type`, `mode`, `name` and `description`. Each profile has its own Hermes folder, so add one entry for each profile.

## What you see

| Folder of the page | Entries |
| --- | --- |
| `store/<target>` | The rows of the table `memories` in `sessions.db`, by the kind that Hermes gives them |
| `active/memory`, `active/user`, `active/failure` | The entries of `MEMORY.md`, `USER.md` and `failures.md`. A line with only `§` stands between two entries |
| `projects/<project>` | The entries of `<project>/MEMORY.md` below `projectsPath`. Hidden folders and symbolic links stay out |

- The same memory can stand in the database and in a file, and the viewer shows both. An entry of a file names each row with the same text.
- A row shows its number, dates, category, project, failure details and hits.
- The date of a row is the last use, else the day of its creation. An entry of a file can end with `<!-- created=2026-07-01, last=2026-10-30 -->`: the date is `last`, else `created`, else the time of the file. The page names which one it is.
- The number of a file entry is its place in the file. A new entry above it changes the number, and a saved link then opens another entry.

## How it reads the database

The viewer opens `sessions.db` for reading only, and reads the table `memories` and its description. It never reads the tables `sessions` and `messages`, which hold your conversations.

- SQLite can still make or change its helper files `sessions.db-wal` and `sessions.db-shm`.
- When SQLite cannot use these files, the viewer reads the database without them. The newest rows are then missing until Hermes writes them into the database itself.
- The number and the length of the rows have no limit. A large database can stop the page for a moment.

## When it fails

[The messages of all sources](../add-a-source.md#when-a-source-shows-an-error) say what to do. For Hermes also:

- **"The source directory is not available."** The folder in `path` does not exist.
- **"The read failed."** Your user cannot read `projectsPath` or the database, or the database is damaged. The viewer then reports the error for the whole source, in place of a list with missing rows.

[How the viewer reads local files](../add-a-source.md#sources-of-local-files) has the other limits, and says why an entry can be missing.
