# Facts of the memory modules

This page is for lookup: what the code of each memory module does, with its settings and files. To choose or set up a memory, read [Choose a memory](../memory-modules.md).

`<profile>` is the folder of your Pi profile. The facts come from the source of the pinned versions. "Code" and "source reading" mean read, not run.

## Hermes

Source: `pi-hermes-memory@0.11.0`.

| Behavior | Fact |
| --- | --- |
| Local capture | `message_end` schedules live session indexing into `<agent dir>/pi-hermes-memory/sessions.db`. `session_shutdown` indexes the finished session. `session_start` schedules a backfill under `<agent dir>/sessions`, and `/memory-index-sessions` reads `PI_CODING_AGENT_SESSION_DIR` when set. Bulk discovery skips files without a session header. |
| Memory files | Memory tools write `MEMORY.md`, `USER.md`, and `projects-memory/<project>/` under the agent directory. `projectsMemoryDir` must stay a single segment there. |
| Storage scope | The agent directory is `PI_CODING_AGENT_DIR` or `~/.pi/agent`. Memory, skills, the SQLite store, and project memory all live under it, so the stores belong to one profile. |
| Memory context | At start, the markdown sync reads only the global files and the current project. The memory context goes into `appendSystemPrompt`. |
| Direct review | `reviewTransport: "direct"`, the default, uses the model registry and the login of the running Pi. When it fails, the subprocess review runs. |

**The native addon.** The package uses the native module `better-sqlite3`, which has prebuilt binaries. Only when no prebuilt binary fits the platform and the Node version, a build from source needs a compiler toolchain. npm 11 does not start that build on its own. Observed on Linux x64: the module loads from its prebuilt binary, and npm compiles nothing. The kit does not check that it loads on your computer.

### The subprocess review of Hermes

- The child is a second Pi: `pi -p --no-session --model <override> --thinking <level> --no-extensions` with the extension itself, `childExtensionPaths` and the detected login adapters.
- On Linux and macOS, it calls plain `pi`. A kit launcher puts the default `pi` first on `PATH`, and that launcher sets its own `PI_CODING_AGENT_DIR`. So the child can use the default profile and its memory, not yours.
- With the switches of [the config file](memory-hermes.md#the-hermes-config-file) off, no automatic child starts.
- The child gets only the three memory write tools (`memory_add`, `memory_replace`, `memory_remove`) and no MCP tool.
- `--no-extensions` also drops built-in extensions. A `llama.cpp` memory model needs `builtin:llama.cpp` in `childExtensionPaths`. A `litellm-codex`, gateway or `openai-codex-2` model needs the absolute path of the Tenantext `codex-accounts` extension of the clone. The kit does not check what the path names.

## Wiki

Source: `@zosmaai/pi-llm-wiki` 0.13.1, paths relative to `extensions/llm-wiki/`. The settings are on [the setup page](memory-wiki.md#the-wiki-settings).

### What a session start does to a vault

A doubled vault moves first, as [the vault check](memory-wiki.md#the-vault-check) says. Then:

| Vault | `ambientPersonalVault: true` | `false`, no project vault and no `WIKI_HOME` |
| --- | --- | --- |
| No vault | Makes the vault | Makes nothing; only `wiki_bootstrap` makes a vault |
| `meta/registry.json` exists, and no page under `wiki/` is newer | Changes no existing file. Makes `meta/qmd/` when that directory is absent, and makes and removes a lock below it | Writes nothing |
| From 0.13.1: a page is newer than `meta/registry.json`, for example after a hand edit or a `git pull`, or the file does not exist, for example in a vault made by hand or by a sync tool | Rebuilds the metadata and starts a reindex. The check runs again before each prompt | Writes nothing |

With embeddings off, the extension reads `meta/embeddings.json` and never writes it.

### Files that the wiki writes in an existing vault

The extension, not the kit, writes these at the given trigger. Paths are relative to `.llm-wiki/`. "Stub" means tool runs with a stub model. "Code" means not verified: the code only.

| Path | Action | Trigger | Setting | Proof |
| --- | --- | --- | --- | --- |
| `meta/qmd/`, `meta/qmd/index.lock/owner.json` | Make the directory; make and remove the lock | Session start | The ambient gate is open: `ambientPersonalVault: true`, a project vault, or `WIKI_HOME` | Start runs |
| `meta/qmd/current`, `previous`, `staging-*`, `swap.json` | Rename, remove | A session start with a swap journal; each reindex | The ambient gate is open; each write tool | Code (`lib/qmd-indexing.ts`) |
| Inner `.llm-wiki/*` | Move one level up, remove the inner directory | Session start | Each | Code (`lib/utils.ts`) |
| `wiki/sources/obs-<date>-<slug>.md` | Make a new page | `wiki_observe` | Each | Stub |
| Other new pages, `raw/sources/SRC-*/` | Make | `wiki_retro`, `wiki_ensure_page`, `wiki_ingest`, `wiki_capture_source` | Each; `taskModel` selects the ingest model | Code (`lib/retro.ts`, `lib/tools.ts`, `lib/source-packet.ts`) |
| `meta/events.jsonl` | Add one line | Each write tool, `wiki_log_event` | Each | Stub |
| `meta/registry.json`, `meta/backlinks.json`, `meta/index.md`, `meta/log.md` | Write the whole file again (temporary file, then rename) | The reindex after each write tool or page edit; `wiki_rebuild_meta`; `wiki_lint`; from 0.13.1 a session start or a prompt when a page is newer than `meta/registry.json` or when `meta/registry.json` does not exist | Each; the start and prompt trigger only with the ambient gate open | Stub; a start run at 0.13.1 |
| `wiki/index.md`, `wiki/log.md`, `wiki/<folder>/index.md` | Write again or make; remove the `index.md` of a folder with no page | The same reindex | Only a vault with `knowledge_format: "okf-0.2"` | Stub |
| `config.json` | Write again one time, to add `vault_id` | The first reindex of a vault with no `vault_id` | Each | Stub |
| `config.json`, `WIKI_SCHEMA.md` | Write again | `wiki_bootstrap` on the vault | Each | Code (`lib/bootstrap.ts`) |
| `meta/qmd/manifest.json`, `meta/qmd/current/index.sqlite`, `index-state.json`, `meta/qmd/documents/**` | Make, update | The same reindex | Each | Stub |
| `meta/embeddings.json` | Write the whole file again; the write is not atomic | The reindex after a write tool; `wiki_ingest`; `wiki_reindex_embeddings` | Only with `embeddingProvider` and a key | Stub |
| `.discoveries/gaps.json`, a report in `outputs/`, repaired pages with backups | Make, write again | `wiki_lint`; a repair only with `auto_fix=true` | Each | Code (`lib/lint.ts`, `lib/legacy-repair.ts`) |
| `raw/trajectories/**`, `wiki/skills`, `wiki/cases` | Make | The trajectory tools | Only `trajectories: true`; off by default | Code |
| `meta/background-reports.md` | Add a section | Each report of a background action (from 0.13.1) | Each | Code (`lib/runtime.ts`, `persistReport`) |
| The topic map page, `meta/map-plan.json` | Make, write again | `wiki_topics_generate`; an ingest that adds pages to a vault with a topic map (from 0.13.1) | Each | Code (`lib/topic-map.ts`) |

A session end, a compaction and the read tools `wiki_recall`, `wiki_search` and `wiki_status` write nothing; the first two wait for pending background tasks. Each prompt with an open ambient gate reads `meta/registry.json`, the pages and the whole `meta/embeddings.json`.

Outside the vault: `/wiki-model` and `/wiki-trajectories` write `.pi/settings.json` of the working directory, and `/wiki-settings` can write the `settings.json` of the agent directory again. Not verified: no run; the code only (`lib/task-config.ts`).

### The embedding keys of the wiki

| Source | Verified fact | Note |
| --- | --- | --- |
| `lib/task-config.ts`, `readNamespacedConfig` | The five keys are `embeddingProvider`, `embeddingModel`, `embeddingBaseUrl`, `embeddingApiKey`, and `embeddingApiKeyEnv`. The reader accepts trimmed nonempty strings under `llm-wiki`. Project settings override global settings. | None |
| `lib/embeddings.ts`, `resolveEmbedder` | Only `openai` and `openai-compatible` resolve. An absent provider disables embeddings despite ambient credentials. | Use `openai-compatible` for a local or gateway endpoint. |
| The same | Direct key wins, then the named variable, defaulting to `OPENAI_API_KEY`. An empty result silently disables embeddings. | Prefer `embeddingApiKeyEnv` with the name of a variable. Write no key value into the settings. |
| The same | Missing model defaults to `text-embedding-3-small`. Missing base URL uses `OPENAI_BASE_URL`, then `https://api.openai.com`. | Set both keys to avoid these fallbacks. |
| `lib/embeddings.ts`, `createOpenAIEmbedFn` | Every request sends `Authorization: Bearer <key>`. | For an endpoint with no authentication, `embeddingApiKey: "no-auth-required"` is a fixed value, not a secret. It does not remove the header. |
| `lib/embeddings.ts`, `embeddingsRequestPath` | Root becomes `/v1/embeddings`. A path ending in `/v1` gains `/embeddings`; other prefixes gain `/v1/embeddings`. One trailing slash is removed first. | You need not append `/v1`. Query parameters are not forwarded by this upstream request builder. |
| `lib/embeddings.ts`, `embeddingStorePath` | The function fixes storage at `meta/embeddings.json`. Requests contain only `model` and `input`. | No store path, request path, or dimension setting exists. |

### The resources of the wiki package

A plain `pi install` line loads each resource that the package declares: the extension, the skill, the `/wiki-*` prompt commands and the MCP server declaration. To load only `extensions/llm-wiki/index.ts`, replace the package entry of `settings.json` with an object that has the filters `"extensions": ["extensions/llm-wiki/index.ts"]`, `"skills": []` and `"prompts": []`. With the reviewed Pi 1.1.0, a filter entry that names the directory `extensions` loads no extension of this package. From 0.13.1 the package also has `extensions/llm-wiki/omp.ts`, the entry of oh-my-pi (`omp.extensions` of its `package.json`); Pi 1.9.1 loads `index.ts`, not `omp.ts` (observed).

**Known vulnerabilities.** The dependency tree of the package has them. The kit reviewed the package, not its dependency tree. Observed with 0.13.1: `npm audit` in `<profile>/npm` reports 6 vulnerabilities, 1 high and 5 moderate. The count changes with the versions in the registry.

Warning: do not run `npm audit fix` in the profile; see [the modules with pi install](pi-install-modules.md).

The `npm warn install-scripts` line names the packages whose install scripts npm did not run, also `better-sqlite3`. Not verified: a function of the package that needs one of these install scripts.

## OpenViking

Source: `packages/openviking-pi`, vendored from a fork of OpenViking's `examples/pi-coding-agent-extension`. [The maintenance page of the package](../../packages/openviking-pi/docs/maintenance.md) records the fork commit, merge base, version, changes and licence scope. The kit copies nothing from outside `examples/`.

| Behavior | Source fact | Note |
| --- | --- | --- |
| Settings | `loadConfig()` reads no file beside the extension. `shared/config-schema.mjs` declares each setting and resolves it in this order: an `OPENVIKING_*` variable, the workspace file `.openviking/config.json`, the `plugin.pi` section of `~/.openviking/ovcli.conf`, its `plugin` section, the default. | A variable is the first layer, so it wins over each file. For one start, put it in front of the start line, for example `OPENVIKING_CAPTURE_TOOL_RESULTS=true` or `OPENVIKING_RECALL_CONTEXT_TIMEOUT_MS=<n>`. |
| Capture | With `autoCapture` (default on), the extension sends each turn to the server session. Tool result output is sent only when `captureToolResults` is `true` (default `false`). Credential fields and bearer values in tool inputs and outputs are redacted in both states (`lib/capture-utils-local.mjs`). An `s` rule of `captureFilters` also rewrites tool inputs and outputs. The default mode also sends short confirmations, slash commands and long text without the old `captureMaxLength` limit. | None |
| Commits | With takeover off, the plugin commits on compaction and session end. It sends the auto-commit policy to the server with `PATCH /api/v1/sessions/<id>/config` (server v0.4.14 or later). | The defaults are `commitTokenThreshold` 100000 and `commitIdleSeconds` 1800. Idle commits require server support and activation. The schema no longer has `commitKeepRecentCount` or `commitTurnThreshold`. |
| Recall | Before each user prompt the extension asks the server for memories of the caller through `viking://~/memories` and `viking://~/skills` and adds the result to the prompt. | `recallContextTimeoutMs` is an integer from 0 to 600000; 0 keeps the built-in default. `recallEventsDecayProtection` defaults to `30d`. |
| Resume | `loadLocalConfig()` keeps `resumeArchiveInject` on unless a settings layer or `OPENVIKING_RESUME_ARCHIVE_INJECT` sets it. With takeover off, the newest archive overview is added to the prompt after a resume or a compaction. | The fork default is off. `sessionHistoryPointer` also adds a note about the session history by default when capture and MCP are on. |
| Context takeover | `loadLocalConfig()` keeps takeover off unless a settings layer or `OPENVIKING_TAKEOVER` turns it on. Takeover trims history only when the server confirms Working Memory for the commit (`effective_enable_working_memory`). | The kit sets nothing for it. OpenViking server v0.5.0 and later send the confirmation; with an older server, Pi compaction stays. |
| Credentials | The address comes from `OPENVIKING_URL`, then `OPENVIKING_BASE_URL`, then `url` in `~/.openviking/ovcli.conf`, then `server.url` in `~/.openviking/ov.conf`, then `server.host` and `server.port` there, by default `http://127.0.0.1:1933`. `OPENVIKING_MCP_URL` moves only the tools. The key and the identity also come from variables first, then from the files. `OPENVIKING_CREDENTIAL_SOURCE=env` ignores the addresses and credentials of the files. `cli` ignores the connection variables, but not `OPENVIKING_AUTH_MODE`. `OPENVIKING_CLI_CONFIG_FILE` and `OPENVIKING_CONFIG_FILE` move the two files (`shared/credentials.mjs`). | To connect without `ovcli.conf`, export `OPENVIKING_URL` and `OPENVIKING_API_KEY` in the shell that starts Pi. |
| Local state | The pending queue (one folder for each destination below `~/.openviking/pending/`, see [text that waits](memory-openviking.md#text-that-waits-for-openviking)), the recall ledger (`~/.openviking/pi-recall-ledger/`), the workspace registry and the logs are under `~/.openviking/`. | Not under the agent directory. Each profile of one user shares this state. |
| Tools | The extension registers the MCP tools of the server as `openviking_*` tools after a handshake. A failed handshake does not stop the start. OpenViking rejects root keys on `/mcp` (HTTP 403 since v0.5.2). | A pane that the kit starts has only some of the tools on purpose: see [smaller session starts](../../packages/tenantext/skills/herdr/SPAWN.md#smaller-session-starts). Do not add the same server to `mcp.json`: the tools would appear twice. |
| Sealing | `sealSecrets` and `enrollToolSecrets` default to off. Sealing sends input and tool text to the server to replace detected secrets with references. | Sealing needs server v0.5.7 or later. See [secret sealing](../../packages/openviking-pi/docs/secret-sealing.md) before enabling it. |

The kit installer runs no file of `packages/openviking-pi/scripts/`. `e2e-live.mjs` and `e2e-live.sh` need a live server, a Pi and a model. The wizard `setup.mjs` writes credentials to `~/.openviking/`. The fork doctor expects a standalone extension, so its install check does not detect the kit file source.
