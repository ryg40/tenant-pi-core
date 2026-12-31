# okknow as a source

An okknow source shows the pages of an OpenKnowledge base in [the memory viewer](../../README.md). One entry is one page. Its name is the path without `.md` or `.mdx`, for example `projects/gateway/brief`. Not verified: the viewer against a live OpenKnowledge server.

A base can hold a copy of an LLM Wiki in its folder `wiki/`. With both sources, such a page shows two times.

## The entry in the settings file

Do the steps of [Add a source](../add-a-source.md#add-a-source). The example has an invented address:

```json
{
  "sources": [
    {
      "id": "okknow",
      "type": "okknow",
      "mode": "live",
      "access": "http",
      "origin": "https://knowledge.example.invalid",
      "credentialFile": "/home/me/.config/tenant-servr/memory-secrets/okknow-auth"
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `access` | `http` asks the server and is the default. `files` reads [the folder of the base](#read-the-folder-without-the-server) |
| `origin` | The address of the server: `https`, the host and an optional port. The viewer refuses a login, a path or a query in it |
| `credentialFile` | The path of a file (mode 0600) with `user:password` for the server |
| `refreshSeconds` | How long the counts of the top folders stay, or with `files` the whole index. Default: 120 |
| `timeoutMs` | The time limit of one request with `http`. Default: 15,000 milliseconds. One action needs several requests, and the page waits at most 12 seconds for all of them |
| `path` | Only with `files`: the folder of the base |

[The common fields](../add-a-source.md#the-settings-file) are `id`, `type`, `mode`, `name` and `description`.

After a changed password, write the new one into the file and start servr again.

## What goes out

With `http`, the viewer sends the user and password with each request to `origin`, and to no other address. It follows no redirect. It asks for these things only:

| Request | Use |
| --- | --- |
| `POST /mcp`, tool `search` | Your search text, over the titles and the content of the pages |
| `POST /mcp`, tool `exec` with `ls -l '<folder>'` | The list of one folder |
| `POST /mcp`, tool `exec` with the command below | The number of pages in each top folder |
| `GET /api/document?docName=<name>` | One page |
| `DELETE /mcp` | Closes the session of the request. It deletes no page |

```sh
find . -type f -name "*.md" | cut -d/ -f2 | sort | uniq -c
```

The server runs this command, not you. Your search text is never a part of a command. The viewer refuses a folder name with other characters than ASCII letters, digits, spaces, `.`, `_`, `-` and `/`, with `..`, or with `/` or `-` at its start, and sends nothing then.

## What you see

- The folders of the base, without `.ok`, `.git`, `.pi`, `.obsidian`, `node_modules` and `assets`. Pages outside a folder count as `Top level`.
- The title comes from the page properties, else from the first heading, else from the name.
- The list of the newest entries has one page for each top folder, the newest one that the server names. It is not a list of all new pages, and the source has no newest date.
- The dates in a folder come from the list of the server, read as UTC. When the list has no year, the viewer takes this year, or the last one when the date would be in the future.
- A search covers the whole base, also from inside a folder. When the server has not built its search index yet, a note says that results can be missing.

| Limit | With `http` | With `files` |
| --- | --- | --- |
| Pages on one page of a folder | 200 | 200 |
| Search results | 100 inside the source, 10 in the search over all sources | The same |
| Which files | Folders show `.md` and `.mdx`. The counts have only `.md` | The first 25,000 Markdown files |
| Large pages | No limit | A page over 2 MiB shows no text |

## Read the folder without the server

With `"access": "files"` and `path`, the viewer reads the `.md` and `.mdx` files of the base on this computer. It sends nothing and needs no login. The server then checks no right and records no reader, so ask the owner of the base first.

The viewer skips hidden files and the folders named above, and follows no symbolic link. A search looks for the words of your text, also in one folder only. The date comes from `updated`, `date` or `created` of the page, else from the file. [How the viewer reads local files](../add-a-source.md#sources-of-local-files) holds here too.

## When it fails

[The messages of all sources](../add-a-source.md#when-a-source-shows-an-error) say what to do. For okknow also:

- **"The source is not configured correctly."** The address is not `https`, or it has more than a host and a port.
- **"No credential is available for this source."** The file has no `:` between user and password.
- **"The read failed."** The server refused a request or ended it with an error. The viewer does not show the text of the server.
- **"The service returned an invalid reply."** Another server answers at this address, or it sent another page than the one that you opened.
