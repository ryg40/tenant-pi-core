# OpenViking as a source

An OpenViking source shows the memory files of one user of an OpenViking server in [the memory viewer](../../README.md). One entry is one visible Markdown file below a folder that you name. Not verified: the viewer against a live OpenViking server.

## The entry in the settings file

Do the steps of [Add a source](../add-a-source.md#add-a-source). Write one entry for each agent user, each with its own key:

```json
{
  "sources": [
    {
      "id": "openviking-sample",
      "type": "openviking",
      "mode": "live",
      "name": "OpenViking \u00b7 sample",
      "baseUrl": "https://openviking.example.invalid",
      "apiKeyFile": "/home/me/.config/tenant-servr/memory-secrets/openviking-sample",
      "roots": [
        {
          "uri": "viking://user/sample/memories/",
          "label": "User memories"
        },
        {
          "uri": "viking://user/sample/peers/sample-peer/memories/",
          "label": "Peer sample-peer"
        }
      ]
    }
  ]
}
```

`\u00b7` shows as a middle dot. For a second user, add an entry with the `id` `openviking-<user>` and the name `OpenViking \u00b7 <user>`. The page shows all OpenViking sources as one group.

| Field | Meaning |
| --- | --- |
| `baseUrl` | The address of the server. The viewer does not refuse `http`: then your key, your searches and the memories go without encryption |
| `apiKeyFile` | The path of a file (mode 0600) with one API key. The key must belong to the user of the `roots`. The viewer only reads, but the key itself can have more rights |
| `roots` | The memory folders to show, at least one. Each one is a folder of the page. `label` is its name there |
| `timeoutMs` | The time limit of one request, and of all pages of one folder list together. Default: 10,000 milliseconds |
| `refreshSeconds` | How long the list of all files stays. Default: 60 |

[The common fields](../add-a-source.md#the-settings-file) are `id`, `type`, `mode`, `name` and `description`.

After a changed key, write the new one into the same file. The read after a refused one takes it, with no new start.

### Which roots to name

| Root | Holds | Use |
| --- | --- | --- |
| `viking://user/<user>/memories/` | The memory of the user | Name it |
| `viking://user/<user>/peers/<peer>/memories/` | The memory of one peer, for example of one project | Name each one that you want and that the key can read |
| `viking://user/<user>/peers/` | Also resources of the peers | Do not name it |
| `viking://agent/` | Shared abilities and settings | It holds no memory |

- Write the full address, not `viking://~/`. The viewer refuses a root with `..`, a hidden part, or an encoded or special character.
- The viewer finds no peers by itself, and shows nothing outside the roots. A file below two roots counts one time.

## What goes out

The viewer sends the key and these requests to `baseUrl`, and to no other address. It follows no redirect.

| Method | Route | Use |
| --- | --- | --- |
| GET | `/api/v1/fs/ls` | Lists a folder, and all files for the counts and the newest entries |
| GET | `/api/v1/fs/stat` | Checks each root, and reads the date and size of a file |
| GET | `/api/v1/content/read` | Reads one file |
| POST | `/api/v1/search/find` | Sends your search text for a search by meaning |
| POST | `/api/v1/search/grep` | Sends your search text for a search by words, when the first one fails |

Opening the page reads the counts and the newest entries. The viewer sends no request that writes, changes or deletes, or that reveals a private value: a privacy placeholder stays in the text, and a short preview shows `‹private›` in its place. The viewer keeps the lists in memory only, and never writes the key or a memory into a log.

## What you see

- Folders below a root, for example `entities`, `events` and `preferences`, and files that end in `.md`, for example `profile.md`. Hidden files stay out, also `.abstract.md` and `.overview.md`.
- The date is the time of the last change on the server.
- A search looks for the meaning of the text. A note above the results names the kind of search.
- When the search by meaning fails or runs out of time, the viewer looks for your text letter for letter, in upper or lower case. It uses the first 200 characters and at most 5,000 matches for each root, and the server limits how deep it looks. So matches can be missing. Such a result has a date only when the viewer listed the file before. A wrong answer to this second search is an error, not an empty result.
- The number of results counts the files that the viewer got, not all matches of the server. An empty result is a result. It starts no second search, and neither does a refused key.

## When it fails

[The messages of all sources](../add-a-source.md#when-a-source-shows-an-error) say what to do. For OpenViking also:

- **Error at once.** Each root must exist, and the key must be allowed to read each root. One wrong root gives the whole source an error.
- **"Partial count" beside the number.** The viewer stopped after 200 list requests. The count, the newest date and the newest entries then cover only the files that it found. Name smaller roots.
- **A large folder ends with the deadline.** The page then shows an error, not a part. Name a smaller root.

| Limit | Value |
| --- | --- |
| Entries on one page of a folder | 200 |
| Search results | 100 inside the source, 10 in the search over all sources. No further pages |
| Preview text | 220 characters |
| Size of an answer | No limit |

A file that changes on the server while the viewer lists a folder can be missing or stand twice until the next read.
