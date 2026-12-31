# MCP with codemode

Pi has a built-in Model Context Protocol (MCP) client. It reads `<profile>/mcp.json` and connects to enabled servers at session start. The `codemode` tool lets the model write scripts that call tools. By default, Pi exposes server tools to these scripts without listing each tool in the prompt.

You do not need this module for `okknow` or `aws-core`: each adds its own server to `mcp.json` with `codemode` exposure.

`<profile>` is the folder of your Pi profile. The name `codemode` in the commands is an example of a profile. Run the commands in the clone of the kit.

## Add mcp-codemode

Choose one of the two commands.

Warning: with `--shell bash` or `--shell zsh`, each command also makes its profile the default for `pi`. To keep your default, use `--shell none`; start a new profile then [with the raw Pi executable](../../POST_INSTALL.md#after-the-install).

- **For a new profile.** See [add a second profile](../../POST_INSTALL.md#add-a-second-profile).

  ```sh
  ./install.sh --new codemode --shell bash --with mcp-codemode --yes
  ```

- **For an existing profile.** When it still has the old MCP adapter, first follow [Review the servers first](leave-the-mcp-adapter.md#review-the-servers-first).

  Warning: the upgrade turns off each AWS row that you leave out of `--with`. Add the rows that you want to keep.

  ```sh
  ./install.sh --upgrade codemode --shell bash --with mcp-codemode
  ```

`--with all` includes the module. It installs no package. It removes `-builtin:mcp` and `-builtin:codemode` from `extensions` and adds `+codemode` to `defaultTools`. So `codemode` is active even without a server.

## Check the servers

To check the servers, run this command with [the launcher of your profile](../../POST_INSTALL.md#after-the-install). It connects to each enabled server, so it starts the local ones, and it reports each invalid entry:

```sh
"$HOME/.local/bin/codemode" mcp list
```

## Hide the other tools from the model

To let the model reach the other tools only through scripts, set `codemode.mode` in `<profile>/settings.json`. The value `only` also hides `read`, `bash`, `edit` and `write`:

```json
{
  "codemode": { "mode": "only" }
}
```

## Compare a profile with codemode and one without

1. Choose one prompt that needs an MCP tool and only reads, because it runs two times, and one model. The profiles must have the same servers.
2. Run the prompt once in each profile, each time in a new session.
3. Export each session with `/export` to an HTML file, then compare the tool count. The export has the block System Prompt and, beside it, the list Available Tools.
4. Compare the input tokens of the first turn and of the full session.
5. Compare the results.

## Remove mcp-codemode

The module is only settings, so no command removes it. For a profile that had the adapter, you can also [go back to the adapter](leave-the-mcp-adapter.md#go-back-to-the-adapter).

Else edit `<profile>/settings.json`. Undo only what the install changed: compare with the `settings.json.backup-*` from before it, when there is one.

1. Delete `codemode.mode` when you set it: `only` keeps the other tools hidden.
2. Look at `defaultTools`. When the backup has `+codemode` or `codemode` there, change nothing. Else:

   Warning: an empty list `[]` turns off `read`, `bash`, `edit` and `write`.

   - When `defaultTools` is exactly `["+codemode"]`, delete the whole key.
   - Else delete only the entry `+codemode` or `codemode`.
3. Look at `extensions` in the backup. When it has `-builtin:codemode`, put that entry back. Put `-builtin:mcp` back only when you want no server at all: it also stops `okknow` and `aws-mcp`. A new profile has no such backup, and nothing to put back.
4. An enabled server with `codemode` exposure in `<profile>/mcp.json` still turns `codemode` on. `"autoEnableCodemode": false` beside `mcpServers` there stops only this automatic activation. To keep the model away from a server, set `"enabled": false` in its entry: Pi then does not connect to it. A trusted project can override both values.
5. Quit Pi and start it again: `/reload` does not turn off a tool that you removed from `defaultTools`.

A later run with `mcp-codemode` or `--with all` adds the settings again.
