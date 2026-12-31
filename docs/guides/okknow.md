# okknow

The `okknow` module is the skill `okknow` and its command for your OpenKnowledge (OK) server. The skill uses MCP first, then the command. The kit installs no OK server.

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- Know the origin of your OK server: `https://<host>[:port]`, or `http://127.0.0.1:<port>` for a server on the same computer. For an install without a terminal, set it in `OKKNOW_ORIGIN`.
- Keep `OPENKNOWLEDGE_USERNAME` and `OPENKNOWLEDGE_PASSWORD` in the environment of the shell that starts the agent, for example in its startup file or from a password manager. The CLI reads them at run time. The kit writes no credential.

## Add okknow

Do [add a module](modules.md#add-a-module) with `okknow` in the `--with` list. The installer does this:

1. It adds the package and links `~/.local/bin/okknow` as in [What the installation writes](optional-modules.md#what-the-installation-writes).
2. It sets the origin:
   - With `OKKNOW_ORIGIN` set, it runs `okknow setup --origin "$OKKNOW_ORIGIN" --yes`. That run sends no credential (the installer does not pass `--probe-auth`) and keeps every key of an existing config. When the config has a different origin, the installer stops before its first write; run `okknow setup --origin <url> --yes --replace-origin` to replace it.
   - When a user config exists and `OKKNOW_ORIGIN` is not set, it keeps that config.
   - Else it runs [the setup wizard](#the-okknow-setup-wizard) in the terminal. Without a terminal, `OKKNOW_ORIGIN` or a config, it stops before its first write.

   The plan of the installer prints the origin.
3. It adds the server `okknow` to `<profile>/mcp.json`. Pi runs `!<home>/.local/bin/okknow auth-header` for the `Authorization` header when it connects. An existing `okknow` entry with another header stays.

## The okknow setup wizard

`okknow setup` asks for the origin and probes it without credentials. It sends your credentials for a check only after you say yes to its question, and it asks before it writes `~/.config/okknow/config.json` (mode 0600). It keeps every other key of an existing config. A failed probe does not stop the write; run `okknow doctor` later.

With `--yes`, it sends the credentials only with `--probe-auth`, and it refuses an origin that differs from the saved origin unless `--replace-origin` is given. `okknow setup --check` prints the state of the saved origin in words and sends no credential. See [the setup steps](../../packages/okknow/skills/okknow/references/details.md#setup).

The CLI talks only to the configured origin. It refuses redirects and another origin from `--origin`, `OKKNOW_ORIGIN` or `OPENKNOWLEDGE_ORIGIN`, and ignores proxy variables. With no origin configured, each command exits 4 before any request.

Only on the computer that runs the OK server, also run `okknow setup --volume <dir>` with the content directory of the server; see [the server host](../../packages/okknow/skills/okknow/references/details.md#server-host).

## Remove okknow

1. Delete the `packages/okknow` entry from the `packages` list of `<profile>/settings.json`.
2. Delete the `okknow` entry of `<profile>/mcp.json`.
3. Only when no other profile uses okknow: delete the link `~/.local/bin/okknow` when `readlink` shows a target in the clone.
