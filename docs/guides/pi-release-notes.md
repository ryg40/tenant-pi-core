# Pi release notes for the kit

This page says what each Pi version changed for the kit, the newest first. Read the section of a version when an update brings it. The changelog of Pi has all its changes.

For Pi 1.5.2, 1.6.0, 1.8.0, 1.9.1, 1.11.0 and 1.12.0, no kit installer, settings, extension or skill migration is identified.

## Pi 1.12.0

No breaking change section. The model catalogs change too, which the changelog does not say.

Models:

- Claude Opus 5.6 and Claude Sonnet 5.6 are new in the provider `github-copilot`, so the role set of the core edition can offer `copilot/claude-opus-5.6` and `copilot/claude-sonnet-5.6`.
- The provider `amazon-bedrock` has both models with a region prefix. It no longer lists 12 model IDs without a region prefix:
  - `anthropic.claude-fable-5-1`, `anthropic.claude-fable-5-2`, `anthropic.claude-haiku-4-5-20251001-v1:0`, `anthropic.claude-opus-4-1-20250805-v1:0`, `anthropic.claude-opus-4-5-20251101-v1:0` and `anthropic.claude-sonnet-4-5-20250929-v1:0`
  - `amazon.nova-2-lite-v1:0`, `meta.llama4-maverick-17b-instruct-v1:0`, `meta.llama4-scout-17b-instruct-v1:0`, `mistral.pixtral-large-2502-v1:0`, `writer.palmyra-x4-v1:0` and `writer.palmyra-x5-v1:0`
- The providers `huggingface`, `openrouter`, `opencode`, `opencode-go` and `vercel-ai-gateway` also lose some models. In several providers, models are added or the data of a model changes. No kit file names a removed model.
- The catalogs of `anthropic`, `openai-codex` and `google-ai-ultra` are the same as in 1.11.0.

What to do after the update:

1. Run `~/.local/bin/<name> --list-models` for the profile that uses the provider, with its credential: a login, or a key in the environment. For a profile without a launcher, add `--list-models` to the command of [start without a launcher](../../INSTALL.md#start-without-a-launcher). Plain `pi` starts the default profile.
2. Compare the chat model IDs in your own settings, role sets and scripts with the list.
3. Replace a chat model ID only when its provider shows models and the ID is not among them. A provider without a credential shows no models, which does not mean that an ID is gone. The command lists chat models only, so keep role names, aliases and classifier models: their absence says nothing.

Before you log in to Google AI Ultra, read about [its usage display](providers.md#google-ai-ultra), which is on by default. To return to Pi 1.11.0, follow [the way back](../../UPDATE.md#the-way-back).

Checked, and no kit change needed:

- The sign-in errors of Google AI Ultra now say "Please sign in again" in place of "Run /login to sign in again". No kit code, test or document reads or quotes either text. The command stays `/login google-ai-ultra`.
- The time limit of the `bash` tool and the run time in its timeout message now count from the start of the shell. No kit code reads that message.
- The question before Pi adds the Radius MCP server has a new text, which no longer names the file. A status line after it names the server and the file. No kit profile configures Radius.
- `semver` 7.8.6 fixes a slow version range check. It is a dependency of Pi, and the kit does not pin it.
- The internal file `core/preferred-providers.js` moved to the package `pi-ai`. No kit code imports it.
- The columns of `pi --list-models` stay, so the herdr skill reads them as before.

Not verified: an interactive session, live MCP servers, an expired Google AI Ultra login, and a live request to a 5.6 model through Copilot or Bedrock.

## Pi 1.11.0

No breaking change section, but some defaults and tool texts change.

Models:

- Claude Opus 5.6 and Claude Sonnet 5.6 are new in the provider `anthropic`, with the efforts `low` to `max`. Their prices and limits equal those of 5.5. The Copilot catalog has no 5.6 model.
- `gpt-6.3-astra` is new in the Copilot catalog, so the role set can offer `copilot/gpt-6.3-astra`.
- `gemini-helium` is new in the provider `google-ai-ultra` and is its default. The key `google/helium` of the role set needs this model, which the catalog of Pi 1.10.0 did not have. No kit settings template names a default model.

Checked, and no kit change needed:

- A provider now lists the APIs that it implements in `chatApis`. The `codex-accounts` extension copies each member of the built-in `openai-codex` provider, so the list stays. Its account providers and its gateway provider name their `api`, and `hide-huggingface` has no models.
- `ModelRuntime.dispose()` stops the old runtime after `/new`, `/resume` or `/fork`. `google-ultra-usage` and `ops-footer` take the model registry from the context of the current session, and `tenant-pi account` makes its own runtime, so no kit code uses a retired one.
- The file tools keep a leading `@` and Unicode spaces in a path, and the `@` completion inserts plain paths. No kit extension wraps the completion or removes an `@`. The wiki reader of `memory-chain` still leaves out a page whose name holds a Unicode space other than U+0020, because an older Pi opens another file for it.
- No kit code reads the new `read` text of an image or the text "Tool X is not available as a direct tool call".
- No kit profile configures Radius, so its default model and billing label change nothing. The footer of the kit does not show that label.
- No kit file configures or works around these: the setting `markdown.showLinkUrls`, the box after a compaction, faster rendering, theme colors, the Windows shell lookup, the llama.cpp routing, the Gemini fixes of the providers `google` and `google-vertex`, and the retry of a Claude 5.6 request without strict tool schemas.

Not verified: an interactive session, live MCP servers, and a live request to a 5.6 model or to `gemini-helium`.

## Pi 1.10.0

One breaking change: the `reachesTools` of the `codemode` tool returns no tools. Codemode scripts now wait for the tools of a pending namespace, and an extension declares such a namespace with `pi.registerPendingNamespace()`.

- No kit extension reads `reachesTools` or registers a tool from a `tool_call` handler. The four `herdr-watch` tools are registered when the extension loads. `openviking-pi` registers its `openviking_*` tools after the handshake, and `before_agent_start` waits for the handshake, so the tools are there before the first turn.
- Pi now shows a connecting MCP server as a pending namespace.

GPT-6.3 Astra is new, and the kit moved to it:

- `codex/astra` of `role_set.py` and the alias `astra` of the `codex-auto/astra` gateway route are now `gpt-6.3-astra`.
- `codex/astra` offers `low` to `max`: the model refuses the efforts `none` and `minimal`, so the catalog entry has no `off` level and maps `minimal` to `low`. Its prices equal those of GPT-6.2 Astra.
- The kit removes the older Astra versions. The `codex-accounts` extension replaces the built-in `openai-codex` provider with the same provider without `gpt-6-astra` and `gpt-6.2-astra`, the account providers leave them out, and `herdr-role-set --models` leaves them out of the Copilot list.

Checked, and no kit change needed:

- The `model` section of the system prompt now follows a model switch in `before_agent_start`. The `before_agent_start` handlers of `command-rules` and `agent-mail` do not read the model and had no workaround.
- AGENTS.md through a symlink or Windows path casing is no longer added twice, a symlinked extension file loads once, and Windows file edits in different casing share one queue. No kit file has a workaround, and the kit targets Linux and macOS.
- The new thinking levels from the llama.cpp chat template apply only to the `llama.cpp` provider of Pi. The kit profiles reach llama-swap models through LiteLLM with `openai-completions`, so they are not affected unless a profile uses the `llama.cpp` provider.
- No kit file configures or works around the removed Radius startup intro, faster long-transcript rendering, faster non-ASCII text layout and fixed cache-miss notices after cache warming.
- No kit profile or extension configures the Qwen Token Plan provider, which got thinking fixes.

Not verified: an interactive session, live MCP servers, and a live request to `gpt-6.3-astra` or to the gateway route.

## Pi 1.9.1

No breaking change. It adds radius memberships and a `model` section in the system prompt, fixes the usage in the export header, and stops waiting for the close of an MCP stdio server after about 2.5 s.

The `wiki` module moves to 0.13.1 in the same update. See [the wiki facts](memory-reference.md#wiki).

Not verified: an interactive session and live MCP servers.

## Pi 1.8.0

Pi 1.8.0 has three breaking changes. The third matters only to OpenRouter users with their own entries in `models.json`: see the changelog of Pi 1.8.0. No kit template sets an OpenRouter API. The other two can matter for the kit:

- On Windows, `getShellConfig()` gives `commandTransport: "env"` for `bash.exe`, and the command goes in the variable that `SHELL_COMMAND_ENV_VAR` names. No kit file calls `getShellConfig()`. The Tenantext extensions start each program with `execFile` or `spawn` and a fixed program name.
- `SessionManager.open(path)` without `sessionDir` creates the sessions of `/new`, `/fork` and `/clone` in the default folder of the cwd, not in the folder of the opened file. No kit file calls it. The Herdr scripts read Pi sessions in `<agent dir>/sessions/<folder of the cwd>`, the default folder, and no kit launcher opens a session with `--session <path>`.

Pi now creates a session folder only at the first write of a session file. The Herdr search of a missing folder finds no file.

Not verified: Windows, an interactive session and live MCP servers with the new MCP revision 2026-07-28.

## Pi 1.7.0

Removes install reports, `enableInstallTelemetry`, its settings methods and `PI_TELEMETRY`.

- The kit drops the obsolete setting from new profiles and keeps `enableAnalytics: false`. An upgrade need not delete the old key from an existing profile.
- The qualification tool keeps the environment override for candidates older than 1.7.0.
- Terminal resume can now preserve the kit profile through `--agent-dir` and repeat tool restrictions. No launcher change is needed.
- The new provider defaults, cache changes and TUI fixes need no kit migration.

## Pi 1.6.1

One breaking change: the setting `showCacheMissNotices` becomes four settings under `notices` (`cacheMisses`, `cacheWarming`, `compactionCosts` and `reasoningDrops`), and `SettingsManager.getShowCacheMissNotices()` and `setShowCacheMissNotices()` are removed. No kit settings template, installer, extension or test names the old setting or the removed methods.

- **One kit fix.** An HTTP error of the Tenantext gateway no longer clears the selected account of the `codex-accounts` extension. The cause: `after_provider_response` now also fires for HTTP error responses and for each retried attempt of the OpenAI, Azure OpenAI, Anthropic and Google APIs. The gateway provider `litellm-codex` uses the OpenAI completions API, and its substitute response for an HTTP error had no account header. The substitute response now carries each valid account header of the real response. The fix also works with Pi 1.6.0, which fires the event only from the wrapper of the extension. The handler ignores each other provider.
- **First-time setup** now asks only about analytics, and it reports the blocked program status `kind=permission`. The settings template sets `enableAnalytics` and `theme`, and no kit file depends on the setup screen or on a program status kind.
- **New fields.** No kit file uses the new `blockedKind` option or the `fullOutputError` and `full_output_error` fields.
- **`/recall`.** Pi fixes `setEditorText()` and `pasteToEditor()`, which did not repaint the editor when a command handler called them after an `await`. The `/recall` command of the Tenantext `cross-session-recall` extension calls `setEditorText()` after it awaits `select()`, so it gets the fix and needs no change.

Outside the offline qualification: interactive first-time setup, the Herdr display of the blocked kind, the editor repaint of `/recall` and live gateway requests with errors and retries.

## Pi 1.6.0

One breaking change: `render()` of an extension component returns `readonly string[]`, and `Container` returns a cached array. No kit extension changes render output in place; the Tenantext typecheck passes.

- GPT-6.2 Sol (500K context on Codex) and GPT-6.2 Astra (272K) are new in the Pi catalog. The Codex gateway routes now take the exact catalog prices and limits and still cap each route at 272,000 tokens.
- RPC session replacement runs `session_start` handlers once, and `--mode json` keeps the events of `session_start` handlers.
- `pi.exec` reports 128 plus the signal number for a command that a signal ends.
- The `find` tool takes path patterns relative to the search directory.

Outside the offline qualification: interactive TUI behavior and live provider requests.

## Pi 1.5.2

Adds a fork choice when a session's folder no longer exists, including extension-driven session switches. It also fixes failed imports leaving copies and updates the Anthropic OAuth client version.

Outside the offline qualification: interactive session recovery and native-provider authentication.
