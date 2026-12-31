# Names, conditions and files of the optional modules

This page has the names for `--with`, the conditions of an upgrade, and what the installation of a module writes. To choose a module, read [the module guide](modules.md). To add or remove one, read [add a module](modules.md#add-a-module).

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## Names for `--with`

Name modules in `--with`, or as the answer to the module question that comes without the screen. Separate the names with commas. Spaces around a comma are allowed.

| `--with` | What it selects |
| --- | --- |
| `all` | `wiki`, `hermes`, `mcp-codemode`, `okknow`, `servr`, `heliumpublic`, `walkr` and `memory`, and on Linux also `computer-use`. Without a terminal, `all` needs the okknow origin, as `okknow` does. |
| By name only | `computer-use-macos`, `memory-search`, `agent-mail`, `commandr`, `confluence` and the AWS rows `aws-core`, `aws-agents`, `aws-data-analytics`, `aws-agents-for-devsecops`, `aws-startup-advisor` and `aws-emulator` |
| `none` | No optional module |

- Use `all` or `none` alone, not with other names.
- An upgrade keeps the installed modules that you leave out, except the AWS rows.
- `openviking` and `agentcore` are not names of `--with`: add them with [`pi install`](pi-install-modules.md).

### Before an upgrade

Before each run of `install.sh` for a profile that exists, check these conditions.

Warning: the run turns off each AWS row of the kit that you leave out. Name the rows that you want to keep.

- When the profile still has the old MCP adapter, first follow [Review the servers first](leave-the-mcp-adapter.md#review-the-servers-first).
- With Bash or Zsh, the run makes its profile the default for `pi`. Upgrade your default profile last.
- For a profile without a kit launcher, add `--runtime <full path of pi>`.

## What the installation writes

These rules hold for `okknow`, `servr`, `heliumpublic`, `confluence` and `agent-mail`. The page of each module gives the names. The command of `agent-mail` links to a copy outside the clone.

- **Package.** The installer adds the folder of the module, `<clone>/packages/<module>`, to the `packages` list of `<profile>/settings.json`. Pi then loads its skills. Each module is a separate package, because Pi loads every skill of a package entry: a profile without the module does not get its skill.
- **Command.** It links the command into `~/.local/bin`. It replaces a link into the clone and a broken link, also a broken link that another program made. It keeps a file of that name and a working link to another place, with one `skipped:` line. The launcher of the profile adds `~/.local/bin` at the end of `PATH`.

Keep the clone in place: the package entries and the links name its path.

[The installer reference](install-reference.md#what-the-script-writes) says what the script writes for each profile.

## The AWS rows

[Agent Toolkit for AWS](aws-agent-toolkit.md) says what each row gives and needs, and what a run removes.

### Take over your own AWS entries

Warning: `--adopt-aws` counts for the whole run. It takes over your own entries of all chosen AWS rows, also your own `aws-mcp` server with `aws-core`. You cannot choose single entries.

1. Run the same upgrade without the flag, and read each `kept:` line. An entry whose line does not name `--adopt-aws` stays with the flag too. Project links leave out only the Pi skills entry of their row: the flag still takes over the server.
2. If an entry that the flag takes must stay, leave the flag out.
3. Otherwise, run the upgrade again with `--adopt-aws`. The run moves the entries to the version of the kit.

The run writes a backup of `settings.json` or `mcp.json` in `<profile>` only when it changes that file.
