# OpenViking for Pi

This extension connects Pi to an OpenViking server. It sends each turn of a session to the server, and it adds matching memories from the server to your prompts. In the kit, it is the module `openviking`.

Warning: the module sends text of your sessions to a server. Read [what it sends](#what-it-sends) before you install it.

`<clone>` is the folder of the kit repository. The commands use the clone `~/tenant-pi` and the profile `main`. Replace both when yours have other names.

## Install it in a Pi profile

You need:

- **A server** that supports the `viking://~` home alias. The kit starts none. Newer servers refuse the older form `viking://user/memories`.
- **A user or admin key.** With a root key, Pi gets no OpenViking tool. A local server can run without a key.
- **Node.js 24** or later, and npm.
- **A Pi profile with a launcher**. For a profile without one, read [before you run a line](../../docs/guides/pi-install-modules.md#before-you-run-a-line).

Do not run the installer of the OpenViking project (`openviking.ai/install`), and do not copy the folder. Pi loads the package from the clone, so keep the clone in its place.

1. Install the one dependency:

   ```sh
   cd "$HOME/tenant-pi/packages/openviking-pi" && npm ci --ignore-scripts
   ```

2. Add the module to the profile. Do not start Pi yet:

   ```sh
   "$HOME/.local/bin/main" install "$HOME/tenant-pi/packages/openviking-pi/index.ts"
   ```

3. Name your server in `~/.openviking/ovcli.conf`. Other OpenViking programs of your user read this file too. When it exists, change only these keys, and only when the same server is right for all of them. The file holds your key, so set its mode to `0600`:

   ```json
   {
     "url": "http://127.0.0.1:1933",
     "api_key": "your-api-key-here"
   }
   ```

   Port `1933` is the default of the server. For a local server without a login, leave `api_key` out. In place of the file, export `OPENVIKING_URL` in the shell that starts Pi, and run `read -rs OPENVIKING_API_KEY && export OPENVIKING_API_KEY`, which keeps the key out of the shell history. Each program of that shell can read it. These variables win over the file, except with `OPENVIKING_CREDENTIAL_SOURCE=cli`.

4. Check who gets your text and your key, with step 2 of [Add openviking](../../docs/guides/memory-openviking.md#add-openviking). It sends nothing. At the start of a session, Pi sends your key to both printed addresses. When one is not your server, do not start Pi.

   Warning: when you continue or fork a conversation, the capture also sends its earlier messages. Start a new session.
5. Start Pi with the launcher of the profile, and type one prompt. Then type `/viking`: it shows the session and the number of tools. The footer names OpenViking too.

## What it sends

The list and the calls of the `openviking_*` tools go to the `tools` address of step 4, everything else to the `turns` address. Both get your key by default.

| When | What goes out | Switch |
| --- | --- | --- |
| A new search for a prompt, by default of 3 characters or more after `recallQueryFilters` | The filtered prompt | `autoRecall` |
| Each turn | Your text, the answer of the model, and the inputs of its tools. Common credential fields are removed from the inputs, but not from your text and the answer | `autoCapture` |
| Each turn, only with `captureToolResults` on | The output of the tools too, with common credential fields removed | `captureToolResults`, default off |
| A call of an `openviking_*` tool | The arguments, to the `tools` address: `/mcp` of the server, or `OPENVIKING_MCP_URL` when you set it | `mcpEnabled` |
| The start of a session | The session id, and requests for your profile and the tools. With capture on, also text that waits on your disk | `enabled` |
| Only with `sealSecrets` on | What you type and the tool results, to [replace secrets](docs/secret-sealing.md) | `sealSecrets`, default off |

The switches are settings of `~/.openviking/ovcli.conf`. [Where a setting goes](docs/settings.md#where-a-setting-goes) shows the form. Each request can also name your account, your user and an id of the project. The removal of credentials is best effort: a secret in another form goes out.

What comes back goes into the prompt, and so to your model provider.

On your disk, `~/.openviking/` keeps [text that waits](../../docs/guides/memory-openviking.md#text-that-waits-for-openviking) for a server that does not answer, the memories that were added to each session, and the state of the capture. All profiles of your user share it.

## Switch it off

Text that is already on the server stays there. Text that waits on the disk goes out at a later start with capture on.

Warning: do not continue or fork a private conversation with capture on. Its earlier messages then go out too.

- **For a private run**, put this variable before the start line. It wins over every file, and the extension then does nothing and sends nothing:

  ```sh
  OPENVIKING_MEMORY_ENABLED=0 "$HOME/.local/bin/main"
  ```

- **For all profiles**, add `"plugin": {"pi": {"enabled": false}}` to `~/.openviking/ovcli.conf`, keep the rest of the file, and start Pi again. An exported `OPENVIKING_MEMORY_ENABLED=1` wins over the file.
- **For a folder, or only a part**, use the variables. A file in a repository, `.openviking/config.json` or `config.local.json`, wins over `ovcli.conf` without a question, but not over a variable. `OPENVIKING_BYPASS_SESSION_PATTERNS='/work/a**,/work/b**'` names folders, separated by a comma, in the form of [`bypassSessionPatterns`](docs/settings.md#session-start-and-folders). There, `/viking` shows `bypassed in this directory`. `OPENVIKING_AUTO_CAPTURE=0` stops the capture, and `OPENVIKING_AUTO_RECALL=0` the search. After one of these two, the other rows of the table still apply. The model can still send text with `openviking_remember` or another tool, unless you also set `mcpEnabled` to `false` in `ovcli.conf`.
- **For good**, [remove the module](../../docs/memory-modules.md#remove-a-memory) from the profile.

## When it does not work

A failed connection to the tools never stops the start of Pi. The rest keeps working, and the extension tries again at the next prompt.

| What you see | Cause | What to do |
| --- | --- | --- |
| Pi reports an error when it loads the extension | The dependency is missing | Do step 1 of the install |
| Pi has no command `/viking` | `enabled` is `false`, or `OPENVIKING_MEMORY_ENABLED` is off | Set it to `true` |
| `OpenViking: failed to create session`, `/viking` says `not started`, or no memories come | The server does not run, or the address or the key is wrong | `curl http://localhost:1933/health`, with your address |
| `/viking` shows `tools: none` | The connection to `/mcp` failed | Read the error beside it. With `403`, use a user or admin key in place of the root key. In a pane that the kit starts, [fewer tools](docs/settings.md#tools) are normal |
| The server stores no memories | The models of the server | Check `embedding` and `vlm` in its configuration |
| The [context takeover](docs/settings.md#context-takeover) never advances | A message of the session waits, a commit failed, or the server makes no summary because its Working Memory is off | Start Pi with `OPENVIKING_DEBUG_LOG=/tmp/ov-pi.log`, then type `/viking commit` |
| `/viking commit` says `nothing new to archive … (all_within_keep_window)` | The server already has all but the newest turns | Nothing. After `archive_NNN failed on the server`, look for a Working Memory error in the log of the server |

### Run the doctor

The doctor checks the settings and the connection. It reads the settings of the folder in which you run it, so go to the project that has the problem. Use the same environment as Pi: the same `OPENVIKING_*` variables and the same `PI_CODING_AGENT_DIR`.

```sh
node <clone>/packages/openviking-pi/scripts/ov-memory-doctor.mjs --json --offline
```

- Keep `--json`. The text report prints parts of the API keys.
- `--offline` sends nothing. Leave it out only when this report shows no cause and you want to test the connection and the key: the doctor then sends the key to the configured server. `--timeout <ms>` limits each test.
- One failure is expected in the kit: `the extension is not installed where pi discovers it`. Do not run the installer that it names.

In a session, the skill `ov-memory-doctor` runs the same check.

## Secret sealing

With `sealSecrets`, off by default, the server replaces the secrets that it knows with references. [Secret sealing](docs/secret-sealing.md) says what goes to the server and what still reaches the model.

## The other pages

- [The settings and the tools](docs/settings.md)
- [Maintain the copy](docs/maintenance.md): the source, the changes of the kit and the upstream installer
- [The design](DESIGN.md), a page of the OpenViking project with changes of the kit

[Apache-2.0](LICENSE) covers this package.
