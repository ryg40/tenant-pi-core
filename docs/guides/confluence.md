# Confluence pages

The `confluence` module lets the agent read and search Confluence pages. It is one skill and one wrapper command, `confluence-kit`, for the `confluence` command of [confluence-cli](https://github.com/pchuri/confluence-cli) (MIT). The kit ships no code of confluence-cli and installs no copy of it. See [the package README](../../packages/confluence/README.md) for the command lists and the exit codes.

Warning: pages go into the conversation, and so to the model provider.

Warning: the wrapper guards against mistakes; it is not a security boundary. An agent with a shell can set the write variable in its own command, or run `confluence` or `confluence-cli` itself. For a hard limit, give the session a Confluence account or API token that can only read.

Warning: the read commands `export`, `attachments --download`, `convert -o` and `edit -o` write local files where the caller names them, also over an existing file.

`<profile>` is the folder of your Pi profile.

## Add confluence

1. Install the command: `npm install -g confluence-cli@2.31.6`. It needs Node.js 20 or later. The kit read the source of this version.
2. Give it your account. Export `CONFLUENCE_DOMAIN`, `CONFLUENCE_AUTH_TYPE`, `CONFLUENCE_EMAIL` and `CONFLUENCE_API_TOKEN` in your shell through your own credential flow, or run `confluence init` in a terminal. Keep the token out of the files of a repository.
3. Do [add a module](modules.md#add-a-module) with `confluence` in the `--with` list. `--with all` leaves the module out. The run asks nothing about it and sends no request.
4. Start a new session.

The run adds the package and links `~/.local/bin/confluence-kit` as in [What the installation writes](optional-modules.md#what-the-installation-writes).

A run with `--with confluence` and a launcher refuses the profile names `confluence` and `confluence-kit` before its first write. Do not give another profile one of these names: `confluence` is the command of confluence-cli.

## What the wrapper refuses

The wrapper is read-only by default. It starts `confluence` with `CONFLUENCE_READ_ONLY=true`. Before the start, it refuses these commands with exit 3:

- Each command that changes or deletes Confluence data.
- `api` with a method other than `GET` or `HEAD` or with a method-override header. The read-only mode of confluence-cli 2.31.6 lets it through.
- The setup commands `init`, `profile use`, `profile add`, `profile remove` and `install-skill`, which that mode lets through too. They stay refused with writes on: you run them as `confluence ...` yourself.

## Turn confluence writes on or off

Warning: with writes on, the wrapper also runs `delete`, `versions-purge` and the other delete commands. The skill tells the agent to ask you before each write and each delete; the wrapper does not check your reply.

Run `export TENANT_CONFLUENCE_WRITES=1` in the shell in which you then start the agent program. The wrapper then passes each known command through, except the setup commands, and sets no read-only variable. Unset the variable to turn writes off again.

The skill tells the agent never to set that variable and never to call `confluence` directly.

## Remove confluence

1. Delete the `packages/confluence` entry from the `packages` list of `<profile>/settings.json`.
2. Only when no other profile uses confluence: delete `~/.local/bin/confluence-kit` when `readlink` shows a target in this clone. A file or a link of another program stays.

The `confluence` command and its config stay.
