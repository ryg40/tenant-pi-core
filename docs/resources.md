# Resources component

`/resources` in Pi shows the extensions, skills, prompts, and MCP servers of your profile in one list. You switch each one on or off there, and save a set of switches under a name. The core install loads it.

## Switch a part off or on

These steps change the Pi profile for all its projects, without a backup. [For one project](#for-one-project-only), there is another way.

1. Type `/resources` in Pi.
2. Go to the item with the arrow keys, or press `/`, type a part of its name, and press Enter.
3. Press Space. The mark changes from `[x]`, on, to `[ ]`, off. Nothing is written yet.
4. Press `s`. The menu writes the changes, shows `Saved <N> change(s) to <file>.`, and reloads Pi. Then the change is active.

A save writes only the file that changed in the folder of your profile: `mcp.json` for MCP servers, `settings.json` for the rest. It keeps all other keys, and [the reference](resources-reference.md#how-a-switch-is-written) shows what it writes. Not verified: that a reload also unloads an extension that already runs in the session. When in doubt, start Pi again.

When you switched off `resources` itself, there is no `/resources` any more. Switch it on in a shell with `<start command of your profile> config`, which shows the same extensions.

### For one project only

The menu does not write files of a project. Pi has a command for it. Run it in the folder of the project, with the start command of your profile in place of `pi`:

```sh
pi config --local
```

1. Type a part of the name, and go to the item.
2. Press Space until the line shows the state that you want: `[-]` with `project unload`, `[+]` with `project load`, or `inherited global`, the choice of the profile. Pi writes each change at once into `.pi/settings.json` of the project.
3. Press `Esc`, and start Pi again in this project.

Pi reads this file only in a project that you trust. If it says `Project is not trusted`, start Pi there and decide about the trust first. `/resources` then shows the item with `project` and `read-only`. The file names the package by its path on your computer, so do not commit it for others.

To switch off an MCP server for one project, use `/mcp` in Pi, in a trusted project: **Disable in this project**. When the project has its own entry for the server, use **Disable**, if its text says `saved to the project mcp.json`.

## Menu

The list has these groups: extensions, skills, prompts, MCP servers, and built-ins, the extensions of Pi itself. An item can have the flags `project`, `read-only`, and `changed`.

| Key | What it does |
| --- | --- |
| Up, Down, PgUp, PgDn, Home, End | Move |
| Space or Enter | On an item: switch it on or off. On a header: open or close the group. An item of a project is read-only |
| `/` | Filter by name, source, or id. While you type, Enter keeps the filter and Esc clears it. Later, the first Esc clears it |
| `s` | Write the changes for all projects of the profile, without a backup, and reload. See also [one project only](#for-one-project-only) |
| `p` | Save the switches of the list as a set. It asks for a name |
| `a` | Apply a saved set. It shows what changes, asks, and writes as `s` does. Your unsaved changes are lost |
| Esc | Close. With unsaved changes, it asks `Discard <N> unsaved change(s)?`. No goes back to the list |

Without the full terminal interface, for example in RPC mode, you get a plain list to choose from. There, `Set as default (write settings and reload)` writes as `s` does, and Esc discards the changes.

## Save and apply a set

The menu calls a saved set a profile. It is not a Pi profile, but a file of one: `resource-profiles/<name>.json`. A name starts with a lowercase letter or a digit. Up to 63 lowercase letters, digits, dots, underscores, or hyphens can follow.

Warning: without a user interface, for example with `pi -p`, `save` replaces a set of the same name without a question, and the old one is gone.

| Command | What it does |
| --- | --- |
| `/resources save <name>` | Saves the state of now. With a user interface, it asks before it replaces a set |
| `/resources apply <name>` | Shows the items that change, asks, writes as the key `s` does, and reloads |
| `/resources profiles` | Lists the sets with their dates |
| `/resources delete <name>` | Deletes a set, after a yes |
| `/resources list` | Prints all items as text: `[x]` or `[ ]`, kind, scope, source, and id |

Without a user interface, `/resources` alone also prints the list, and `apply` and `delete` do nothing.

`apply` changes only items that are in the set and in your list now.

## When something is different from what you expect

- **A row has a text in parentheses.** The project has its own entry for this MCP server. [The project entries](resources-reference.md#mcp-servers-with-an-entry-in-the-project) explain each text.
- **`/resources` stops with `is not valid`.** `settings.json` or `mcp.json` is not valid JSON. The message names the file, and nothing was written. Correct the file.
- **An item shows as on, but does not load.** The list does not know whether you trust the project. It shows the resources of a project that you do not trust too, and Pi does not load them.
- **An item is missing.** The list has no themes, models, or subagents, and no skills from `.agents/skills` in the folders above your project. It finds an npm package only in the folder `npm/node_modules` of the profile.
- **You want to remove a package.** The menu installs, updates, and removes nothing. See [Remove a module](guides/modules.md#remove-a-module).

## How Pi reads a list

[The reference](resources-reference.md#how-pi-reads-a-list) has the rules for the lists in `settings.json`.
