# What the switch from the MCP adapter changes

This page has the facts of `scripts/mcp_to_native.py`: the files that it writes, when it refuses, the lines that it prints, and the values that Pi reads in another way than the adapter. For the steps, read [Leave the old MCP adapter](leave-the-mcp-adapter.md).

The installer runs `scripts/mcp_to_native.py --profile <profile>` if the profile selects the package or has only the old server file. `<profile>` is the folder of your Pi profile.

## What the switch does

1. It saves `mcp-adapter.json`, `settings.json`, `mcp.json`, `mcp-onboarding.json` and `kit-aws.json` as they are to a new folder `<profile>/backups/mcp-native-<UTC time>/`. A second run in the same second adds a suffix such as `-02`. The folder has mode 0700 and each file mode 0600. `backup.json` names the SHA-256 of each file, or `absent`, and the SHA-256 of the new `mcp.json`.
2. It writes `<profile>/mcp.json` with mode 0600. Each server gets `"exposure": "codemode"`; `directTools` and other tool overrides are dropped. Each tool of `excludeTools` gets `"hidden"` in `toolExposure`, so no script can call it.
3. It removes the adapter package from the settings and enables built-in MCP with codemode. Other settings keep their values.

`oauth.clientId`, `clientSecret`, `scope` and `clientName` stay. `oauth.redirectUri` becomes `callbackUrl` when it is an HTTP address on the local machine.

`-builtin:mcp` is in the backup: the adapter writes it only once for each adapter version (`mcp-onboarding.json`), so the restore puts both back.

## The npm files of the adapter

An upgrade runs `pi install` for each selected npm module. It then checks for `pi-mcp-adapter` files that an earlier switch left in `<profile>/npm/`. Before removal, it backs up the adapter files in `<profile>/backups/mcp-npm-<suffix>/`.

Cleanup requires a version 2 or 3 `package-lock.json` or `npm-shrinkwrap.json` in that folder. The installer skips cleanup, and explains each skip, in these cases:

- The lock is missing, the adapter is an npm alias or package names disagree.
- Another entry lists the adapter.

## When the script refuses

It then changes no file:

- `mcp.json` exists and does not hold the bytes that the last switch of the tool wrote. A hand edit after the switch counts, so a second switch never overwrites it. Move the file aside, or keep the adapter profile.
- A file of the switch is a symlink.
- A required server would be lost. The okknow entry of the kit and the kit aws-mcp entry of `kit-aws.json` are required. `--require <name>` adds a server; repeat it for more. Repair the entry, or keep the adapter profile.

## The printed lines

They name fields, never values:

- `dropped lifecycle`, `idleTimeout`, `toolPrefix`: Pi connects to each enabled server at session start, keeps it for the session, and names each tool `mcp__<server>__<tool>`.
- `disabled in the adapter file`: the server gets `"enabled": false`.
- `not safe in codemode` with a reason: the server gets `"enabled": false` and no direct tool. A login of the adapter does not transfer. The server needs one of these:
  - `requestHeadersCommand`, `socket` or `caFile`.
  - A sign-in field with no native equal: `auth`, `bearerToken`, `bearerTokenEnv`, `bearerTokenStore`, `oauth.grantType`, `clientMetadataUrl`, `authorizationParams` or `clientUri`.
  - A tool limit with no native equal: `approveTools`, `includeTools`, or an `excludeTools` entry that is not a tool name or a `*` pattern.
  - A `type` that Pi does not support, such as `sse`.
- `warning: dropped inheritEnv false`: Pi has no field that keeps its own environment from a stdio server. The server stays enabled. Set `"enabled": false` before Pi starts, unless the server may see that environment.
- `a leading !! runs a shell command in Pi`: the server stays enabled too. Repair the value before Pi starts.

## Values that Pi reads in another way

| Form | Adapter | Pi |
| --- | --- | --- |
| `${NAME}` in `env` or `headers` | The value, or empty when `NAME` is not set | The value; the server does not connect when `NAME` is empty or not set |
| `!command` as a whole value | The trimmed output | The same |
| `${NAME:-text}` | The value, or `text` | Plain text, not expanded |
| `$env:NAME`, `{env:NAME}` | The value | Not expanded in the same way; write `${NAME}` |
| `$NAME`, `$$`, `$!` | Plain text | The value of `NAME`, `$`, `!` |
| `!!text` | The plain text `!text` | A shell command; do not use it |
| A variable in `command`, `args`, `url` or `cwd` | Expanded | Not expanded; only a leading `~/` is expanded in `command`, `args` and `cwd` |
