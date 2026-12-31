# Resources component: files and rules

This page says what [`/resources`](resources.md) reads, what it writes for each switch, and how it shows an MCP server that a project changes. It is for a user who edits these files by hand, and for the maintainer of the kit.

The code is `packages/tenantext/extensions/resources/`. The component is `resources` in `config/manifest.json`, with the status `unverified`.

## What the list reads

`<agent dir>` is the value of `PI_CODING_AGENT_DIR`, the folder of a Pi profile. Without the variable, it is `~/.pi/agent`.

- The files in `extensions/`, `skills/`, and `prompts/` of `<agent dir>` and of `.pi/` in the project, and the skills in `~/.agents/skills`.
- The entries of the lists `extensions`, `skills`, and `prompts` in `settings.json`.
- The resources of each package in `packages`: the `pi` field of its `package.json`, else the usual folders. A local path starts at `<agent dir>`. An npm package is in `<agent dir>/npm/node_modules/<name>`, not in an old global npm folder, and a Git package below `<agent dir>/git/`.
- The servers in `<agent dir>/mcp.json` and in `.pi/mcp.json`.
- The extensions of Pi itself: `builtin:mcp`, `builtin:llama.cpp`, `builtin:codemode`, and `builtin:tool-search`.

| Field of an item | Value |
| --- | --- |
| Kind | `extension`, `skill`, `prompt`, or `mcp` |
| Scope | `user` for `<agent dir>`, `project` for `.pi/` |
| Source | `local`, `package`, or `mcp`. The menu shows the package name for a package item (`npm:<name>` without the version, `git:<repository>`, or the folder of a local path), and `builtin`. [An override](#mcp-servers-with-an-entry-in-the-project) shows `override`, but a saved set holds its source `mcp` |
| Id | The path from `<agent dir>`, from `.pi/`, or from the package. For an MCP server, its name. Never an absolute path. The id `~/.agents/skills/<name>` gets the entry `-skills/<name>`, which also switches off a skill of this name in the profile |
| Short name in the menu | The last part of the path without `index.ts` and the file ending, the folder of a skill, or the server name. For `src`, `dist`, `lib`, or a whole package, the package name |

## How a switch is written

The component changes only what the switch needs. It keeps the other keys, their order, the indent, and the end of the file. A new file gets an indent of 2 spaces and a newline at the end. It writes no file of a project: `writeProject` is `false` in `index.ts`.

| Item | Off | On |
| --- | --- | --- |
| File in the profile | Adds `-<id>` to the list of its kind in `settings.json`, and removes `+<id>` | Removes `-<id>`, and a `!` pattern that matches only this item. When another `!` pattern still matches it, adds `+<id>` |
| Extension of Pi | Adds `-builtin:<name>` to `extensions` | Removes it |
| Item of a package | Adds `!<id>` to the list of its kind in the entry of the package. A text entry becomes an object first | Removes `!<id>` or `-<id>`, then does [what the list needs](#a-package-item-goes-on) |
| MCP server | Sets `"enabled": false` in its entry in `mcp.json` | Deletes the key `enabled`. An entry in the old block `disabledMcpServers` moves to `mcpServers` |

An example of `settings.json` with a local extension, the MCP client of Pi, and one extension of a package off:

```json
{
  "extensions": ["-extensions/my-tool.ts", "-builtin:mcp"],
  "packages": [
    { "source": "npm:example-package", "extensions": ["!extensions/noisy/index.ts"] }
  ]
}
```

A server that is off in `mcp.json`:

```json
{
  "mcpServers": {
    "example": { "command": "example-server", "enabled": false }
  }
}
```

A package item goes off with another entry in three cases:

- Its id has characters of a pattern: `-<id>`, because `!` could then match other files.
- The list holds only the path of this item: the list becomes `[]`.
- The package entry has `autoload: false`: `-<id>` for off and `+<id>` for on, at the end of the list.

### A package item goes on

- The list is empty now: the component removes the key, because `[]` means none.
- The list was `[]` before, or has plain paths: it adds the plain path `<id>`. The other items stay as they are.
- A `!` pattern that also matches other files still excludes the item: it adds `+<id>`.
- The entry has no list any more: it becomes a text again.

Off and on again does not always give the first text. An empty list and an explicit `"enabled": true` go away. Pi reads both forms in the same way.

## How Pi reads a list

These rules are in `applyPatterns` in `dist/core/package-manager.js`, read again in Pi 1.12.0. Pi applies them in this order:

| Entry | Meaning |
| --- | --- |
| A plain path or pattern | Take these files. A list without a plain entry takes all |
| `!pattern` | Leave out each file that matches |
| `+path` | Take this one path back. It wins over `!` |
| `-path` | Leave out this one path. It wins over all others |

For a package entry this means:

| List | Result |
| --- | --- |
| No key | All files of the kind load |
| `[]` | None loads |
| Only `!` entries | All load, except the matches |
| Only `+` entries | All load, because `+` is no plain entry |
| `autoload: false` in the entry | Only files that an entry matches change, and the last match wins |

## MCP servers with an entry in the project

In a trusted project, Pi reads `.pi/mcp.json` after the file of the profile. An entry with `command` or `url` is a full server. An entry without `command`, `url`, and `type` is an override of the user server with the same name. It can set only `enabled`, `exposure`, and `toolExposure`.

For the server `example` and the override `{ "example": { "enabled": false } }`, the list shows:

```text
[ ] mcp user mcp example (project override: off in a trusted project; user file: on)
[ ] mcp project override example (override of the user server)
```

| Entry in the project | The user row | The project row |
| --- | --- | --- |
| Override with `enabled` | The state of the override, with the text above | The state of the override |
| Override without `enabled` | The state of the user file | The same state, with `the user file sets the state` |
| Override with no user server of this name | None | Off, with `Pi ignores this override: no user server has this name` |
| Override with another key, or an `enabled` that is not `true` or `false` | The state of the user file | Off, with `Pi ignores this override` and the reason |
| Full server with the name of a user server | Off, with `replaced by the project server in a trusted project` and the state of the user file | A server row |

- For an override that it ignores, Pi reports an error and keeps the user server.
- In a project that you do not trust, the user file decides. The list cannot see that.
- A switch of the user row writes the user file. When the project decides the state, the result says so in one more line.
- A saved set holds the state of the user file, so it carries no override into another project.
- With `builtin:mcp` off, Pi does not read `mcp.json`. The list then shows each entry of both files as a server. A `+builtin:mcp` in the settings of a trusted project switches it on again there.
- An installed extension that registers `/mcp` replaces the MCP client of Pi, also when `builtin:mcp` shows as on.

Some faults of an entry do not show in the list: a server name with a wrong character, two names that differ only in `-` and `_`, or a bad `url` or `exposure`. Pi ignores such an entry. For a project server, the list checks only that it has `command` or `url`, and no `auth` with a `url`. After a change of a user row in the menu, the override row can show the old state until you save.

## The file of a saved set

```json
{
  "schemaVersion": 1,
  "name": "minimal",
  "savedAt": "2030-01-01T12:00:00Z",
  "items": [
    { "kind": "extension", "scope": "user", "source": "local", "id": "builtin:mcp", "enabled": false },
    { "kind": "skill", "scope": "user", "source": "package", "packageSource": "npm:example-package", "id": "skills/example", "enabled": true },
    { "kind": "mcp", "scope": "user", "source": "mcp", "id": "example", "enabled": false }
  ]
}
```

`savedAt` is in UTC. The file holds no absolute path and no secret value.

## Tests

`packages/tenantext/test/resources-*.test.ts` compare the list and a written override with the installed Pi, on a temporary folder.

Not verified: each behavior of this page in a live Pi session, and the state of an MCP server there.
