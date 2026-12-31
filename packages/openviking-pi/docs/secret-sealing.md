# Secret sealing

With `sealSecrets` on, the model sees references in place of the secrets that your OpenViking server knows, and tools still get the real values. Both settings are off by default. Read this page before you turn one on: your text goes to the server for it.

| Setting | Variable | Effect |
| --- | --- | --- |
| `sealSecrets` | `OPENVIKING_SEAL_SECRETS` | Replaces known secrets, and stores new ones from what you type |
| `enrollToolSecrets` | `OPENVIKING_ENROLL_TOOL_SECRETS` | With `sealSecrets` on, also stores new secrets from tool results |

Set them in the section `plugin.pi` or `plugin` of `~/.openviking/ovcli.conf`, or as a variable in the shell that starts Pi. The file `.openviking/config.json` of a repository cannot change them. But it can set `bypassSessionPatterns`, and then nothing is sealed there. You need an OpenViking server 0.5.7 or newer. A development build such as `0.5.7.dev44` counts as 0.5.7.

## What goes to the server

- **What you type.** The server replaces each known secret with a reference, `{{ov_privacy:…}}`. It keeps a new secret that it recognizes, under `viking://~/privacy/auto/…` and replaces it too. Pi stores and sends the text with the references. For that turn, a note tells the model to save the new secret under a proper name. Text that starts with `/` goes out too, for example the arguments of a skill. The commands of extensions, such as `/viking`, do not.
- **Tool results.** The text of a result goes to the server, also the stored `details` and the structured content, and also with `captureToolResults` off. Not sent, and so not sealed, are image blocks, texts of fewer than 6 characters, `data:` addresses with content, and base64 text of 256 characters or more in a field `data` or `file_data`. Other encoded text goes to the server. New secrets are stored only with `enrollToolSecrets`.
- **Tool arguments.** The extension asks the server for the value of each reference that the model wrote. The tool gets the value only when the server seals it back to exactly this reference. Else, for example for an unknown reference, it gets the reference. The session of Pi keeps the reference.

These get the references as written, not the values: the tools of OpenViking, the tools `subagent` and `agent`, and each text with an `ov privacy` command.

The system prompt of each turn tells the model how references work.

## When the server cannot seal

The server is too old, does not answer, or a call fails. Then no text that needs sealing goes on:

- Your message is not sent, and Pi tells you why.
- A tool result becomes a short "withheld" text, marked as an error. The tool did run.
- A tool call with a reference is blocked, with the reason.

The message names what to do: upgrade or reach the server, or turn `sealSecrets` off. The extension asks for the version first, at `/health`. To a server that is too old or gives no version, it sends no text for sealing. It asks again the next time, so sealing goes on when the server can do it.

## What is not covered

These also reach the model without sealing:

- The system prompt and context files such as `AGENTS.md`.
- The text of skills and prompt templates.
- The memories that OpenViking adds to a prompt.
- The summaries of a compaction or a branch that Pi asks the model for.
- The part of the session from before you turned sealing on.
- Each session in a folder of [`bypassSessionPatterns`](settings.md#session-start-and-folders).

A tool of an OpenViking server that you connected in another way counts as an OpenViking tool only when its name contains `openviking`. Else it gets the real values in its arguments.
