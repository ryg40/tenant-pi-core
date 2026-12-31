# An LLM Wiki as a source

An LLM Wiki source shows the pages of a wiki folder in [the memory viewer](../../README.md). One entry is one Markdown file (`.md` or `.mdx`) below the folder `wiki/`. The viewer reads the files on this computer and sends nothing.

## The entry in the settings file

Do the steps of [Add a source](../add-a-source.md#add-a-source). This is a whole settings file with one wiki. Replace `/home/me/.llm-wiki` with the folder that holds your `wiki/`:

```json
{
  "sources": [
    {
      "id": "llmwiki",
      "type": "llmwiki",
      "mode": "live",
      "path": "/home/me/.llm-wiki",
      "includeRaw": false
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `path` | The folder of the wiki, in full. It must hold a folder `wiki/` |
| `includeRaw` | `true` also shows the Markdown files below `raw/`. That folder can be missing. Default: `false` |
| `refreshSeconds` | How long the index stays. Default: 120 |

[The common fields](../add-a-source.md#the-settings-file) are `id`, `type`, `mode`, `name` and `description`. For a second wiki, add an entry with another `id`.

## What you see

- The folders below `wiki/`, some with a plain name, for example `Concepts` for `wiki/concepts`. The viewer leaves out hidden files, symbolic links, each `index.md` and the folder `meta/`.
- The title comes from the page properties, else from the first heading, else from the file name.
- The date is `updated`, else `created`, else `date` of the page, else the time of the file. The page names which one it is, and shows the time of the file beside it.
- The text, the properties, the path and the size of the page.
- A search finds pages that hold each word of your search. It takes the first 12 different words with two or more characters. It does not search by meaning.

## When it fails

[The messages of all sources](../add-a-source.md#when-a-source-shows-an-error) say what to do. "The source directory is not available" means that `path` has no folder `wiki/`.

[How the viewer reads local files](../add-a-source.md#sources-of-local-files) has the limits, and says why a page can be missing.
