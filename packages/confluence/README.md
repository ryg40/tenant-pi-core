# confluence

This optional kit module lets an agent read and search Confluence pages. It has one skill and one wrapper command, `confluence-kit`. The wrapper runs the command `confluence` of [confluence-cli](https://github.com/pchuri/confluence-cli) (the work of pchuri, MIT license), which you install yourself. Without your opt-in, the wrapper changes nothing in Confluence.

Warning: the pages that an agent reads go into the conversation, and so to the model provider.

## Read your first page

1. Install the command. It needs Node.js 20 or later. The kit read the source of this version:

   ```sh
   npm install -g confluence-cli@2.31.6
   ```

2. Connect your account: run `confluence init` in a terminal, or export the `CONFLUENCE_*` variables that [Add confluence](../../docs/guides/confluence.md#add-confluence) names. `read -rs CONFLUENCE_API_TOKEN && export CONFLUENCE_API_TOKEN` keeps the token out of the shell history. Each program of that shell can read it. Keep it out of the files of a repository.
3. Add the module to your profile, with `confluence` in the `--with` list of `install.sh`, as in the same section. The run links `~/.local/bin/confluence-kit`.
4. Read a page, with its id or its address:

   ```sh
   confluence-kit read <page id or URL> --format markdown
   ```

   To find a page, run `confluence-kit search "<text>" --limit 10`.

For an agent, start a new session, from the same shell when you exported the variables. Then ask for the page. The skill `confluence` tells the agent which command to run.

[The guide](../../docs/guides/confluence.md) also says [how to turn writes on](../../docs/guides/confluence.md#turn-confluence-writes-on-or-off) and how to remove the module.

## What the wrapper does

`confluence-kit <arguments>` checks the arguments and then becomes `confluence <arguments>`.

- **Without the opt-in**, it refuses each command that changes or deletes Confluence data. It starts each other command with `CONFLUENCE_READ_ONLY=true`.
- **With `TENANT_CONFLUENCE_WRITES=1`** in its environment, it lets each known command through and sets no read-only variable.
- **Always refused**: the setup commands `init`, `profile use`, `profile add`, `profile remove` and `install-skill`, a command that confluence-cli 2.31.6 does not have, and an option before the command or in `api` that the wrapper does not know.
- **The usage counter** of confluence-cli stays off: the wrapper sets `CONFLUENCE_CLI_ANALYTICS=false` unless you set the variable.

Warning: the opt-in guards against mistakes. It is not a security boundary. The skill tells the agent never to set the variable and never to call `confluence` directly, but an agent with a shell can do both. For a hard limit, use a Confluence account or API token that can only read.

Warning: `export`, `attachments --download`, `convert -o` and `edit -o` write local files where the caller names them, also over an existing file.

| Kind | Commands |
| --- | --- |
| Reads | `read`, `info`, `search`, `spaces`, `space-lookup`, `find`, `children`, `versions`, `comments`, `comment-lookup`, `attachments`, `attachment-lookup`, `property-list`, `property-get`, `export`, `edit`, `convert`, `stats`, `help`, `profile list`, `api` with `GET` or `HEAD` |
| Changes | `create`, `create-child`, `update`, `move`, `copy-tree`, `comment`, `comment-resolve`, `property-set`, `attachment-upload`, `api` with another method, a field or an input file (a POST), or a header that overrides the method |
| Deletes | `delete`, `comment-delete`, `attachment-delete`, `property-delete`, `version-delete`, `versions-purge`, `api -X DELETE` |

`edit` only reads, but the read-only mode of confluence-cli blocks it. Use `read --format storage` in its place. The wrapper also refuses [what that mode lets through](../../docs/guides/confluence.md#what-the-wrapper-refuses).

## Exit codes

| Code | Meaning |
| --- | --- |
| `3` | The wrapper refused the command. `confluence` did not start |
| `4` | There is no `confluence` on `PATH`, or it is the wrapper itself. Nothing started. The message has the install line |
| Another code | The exit code of `confluence` |

## Your login

The wrapper reads no login, no config file of confluence-cli and no `~/.netrc`, and prints none of your arguments. `confluence` gets the whole environment of the wrapper. It reads the `CONFLUENCE_*` variables, else its `config.json` in `$CONFLUENCE_CONFIG_DIR`, `~/.confluence-cli` or `~/.config/confluence-cli`. For a profile without a token, it reads the macOS Keychain, then `~/.netrc` or `$NETRC`.

## For the maintainer

The command lists come from the npm package 2.31.6 (tarball sha1 `170c30c50fc89e75681614210a23964946a919c5`). It is also a Pi package with a skill and an extension of its own. This module does not use them.

This package is separate from `packages/tenantext`, because Pi loads every skill of a package. So a profile without `confluence` does not get the skill. The wrapper is `skills/confluence/scripts/confluence-kit`, in Python 3 with the standard library only.
