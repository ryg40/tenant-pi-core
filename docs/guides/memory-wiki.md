# Set up the wiki

The wiki (`wiki`) keeps pages in a vault, the folder `.llm-wiki` with a `config.json`. All profiles of your account share the personal vault `~/.llm-wiki/`, or `$WIKI_HOME/.llm-wiki/`.

Warning: with the default settings, text of the vault goes into each prompt and so to the model provider.

`<profile>` is the folder of your Pi profile.

For a new profile, do step 3 before step 2, and step 2 before the first start of Pi: `--new` refuses a profile folder that exists.

To set up the wiki:

1. Do [the vault check](#the-vault-check).
2. Write [the wiki settings](#the-wiki-settings).
3. Do [add a module](modules.md#add-a-module) with `wiki` in the `--with` list.

## Which vault a session uses

The first match wins:

1. The directory where you start Pi, when it has a `.llm-wiki/` (or the older `.wiki/`), also with `WIKI_HOME` set.
2. `WIKI_HOME`, when it is set and not empty.
3. The nearest parent directory with a vault, except the personal vault.
4. The personal vault in the home directory.

Warning: in another directory, the same profile can read, write or send the pages of another vault. Do [the vault check](#the-vault-check) there before you start Pi.

Warning: when `WIKI_HOME` decides and has no vault, the first session start makes a second vault there, with each value of `ambientPersonalVault`. The existing vault stays unchanged and unused. When the shell exports the variable and you want the vault of the home directory, start Pi without it in a directory with no project vault in it or above it, for example `env -u WIKI_HOME "$HOME/.local/bin/main"` for the profile `main`.

Warning: the tool `wiki_bootstrap` with no `root` makes a project vault in the working directory. On an existing vault it rewrites `config.json` and `WIKI_SCHEMA.md`. Not verified: from the code only.

## The vault check

Before the first start with the module, find the vault. Run the commands in the shell and the directory where you will start Pi. They open no file:

```sh
w="$(printenv WIKI_HOME)"
d="$(pwd -P)"
if [ -e "$d/.llm-wiki" ] || [ -e "$d/.wiki" ]; then root="$d"
elif [ -n "$w" ]; then root="$w"
else
  root="$HOME"
  while [ "$d" != / ]; do
    d="$(dirname "$d")"
    if [ "$d" -ef "$HOME" ]; then continue; fi
    if [ -e "$d/.llm-wiki" ] || [ -e "$d/.wiki" ]; then root="$d"; break; fi
  done
fi
echo "vault root: $root"
ls -d "$root/.llm-wiki" "$root/.wiki"
ls -d "${w:-$HOME}/.llm-wiki/.llm-wiki/config.json"
```

- **The vault root** is the directory of the active vault of a session here. When both paths of the first `ls` are missing, it has no vault yet. The tool `wiki_recall` also searches the personal vault.
- **A doubled vault.** When the last path exists, the personal vault is doubled. Back it up before you start Pi: each start, in any directory and with each setting, moves the inner vault one level up (`lib/utils.ts`, `migrateDoubledPersonalVault`; the code only).

After an install or an update of the package, check what the first start changed. In the shell of the check, list the vault before and after the start and compare the two lists. On Linux: `find -L "$root/.llm-wiki" -printf '%p %s %T@\n' | sort`. For an older `.wiki/` vault, list `$root` instead.

## The wiki settings

For a new profile, first [add the module](modules.md#add-a-module), because `--new` refuses a profile folder that exists. The wiki reads the `llm-wiki` section of `<profile>/settings.json`. First do [the vault check](#the-vault-check).

With `ambientPersonalVault: true`, the package default, the first session start creates the personal vault, and each prompt to the model provider gets recall from it, in each working directory.

A trusted project can set these keys above your profile, in its `.pi/settings.json`. Project trust is a choice at the start; `--no-approve` does not grant it.

### A quiet setup for an existing vault

This setup has the smallest number of writes. Use no `taskModel`, no `WIKI_HOME` and no embedding settings. First do [the vault check](#the-vault-check): each start, also a quiet one, moves a doubled vault one level up.

```json
{"llm-wiki": {"ambientPersonalVault": false, "trajectories": false}}
```

Then a session start with no doubled or project vault writes nothing, and nothing in the wiki writes without a tool call of the agent. The wiki tools use the vault. The switch stops only the start notice, the reminder and the recall injection. A project vault or a trusted project settings file turns them on again.

### The keys

| Key | Effect |
| --- | --- |
| `taskModel` | Selects the model for ingest and synthesis; unset means the session model. Set it only when you accept background model calls. |
| `trajectories` | Off unless `true`; the capture tools are not registered when off. |
| `autoRecall` | With `false`, the extension injects no recall before a prompt. Without the key, recall is on when the ambient gate is open. |
| `verificationStaleDays` (from 0.13.1) | The age in days after which `wiki_lint` reports a page as not verified; default 90. Lint only reports it. |
| `taskThinkingLevel` | None: the reviewed package version does not read it. |
| `taskModelApiKey`, `embeddingApiKey` and their base URLs | Credentials. Write no key value into the settings. For embeddings, use an environment reference or a fixed non-secret placeholder; see [wiki embeddings](#turn-wiki-embeddings-on). |

Other keys of the section: `notices`, `semanticWeight`, `recallLinksThreshold`, `recallSkillInlineMax`, `synthesisLanguage`, `synthesisMaxTokens`, `wikilinkValidation`, `customTypes`, `taskModelBaseUrl` and `taskModelApiKeyEnv`.

## Turn wiki embeddings on

Warning: embeddings with a model label other than the label in `meta/embeddings.json` make the next write tool send each page to the endpoint again and overwrite each stored vector. The write of the store is not atomic. To keep a store, leave the embedding settings off, or give the exact model label of the store.

Warning: HTTP sends page content, queries, and the bearer header without transport encryption. Trust the selected service before you set an endpoint, and check [which vault](#the-vault-check) the session uses: its pages go there. A local endpoint can still forward content to another service. Trusted project settings can override the endpoint and other wiki settings at a start.

Set the provider, the exact model, the base URL, and exactly one authentication key. Use the model name exactly as the gateway names its route, not the upstream model name. An example `llm-wiki` section for a gateway embedding route:

```json
{
  "llm-wiki": {
    "ambientPersonalVault": false,
    "trajectories": false,
    "embeddingProvider": "openai-compatible",
    "embeddingBaseUrl": "https://embeddings.example.invalid/v1",
    "embeddingModel": "example-embedding-route",
    "embeddingApiKeyEnv": "EXAMPLE_EMBEDDING_KEY"
  }
}
```

For a local listener that runs already, for example Qwen3 on llama-swap, use these keys. Replace `8080` with the listener port and `qwen3-embedding` with its configured Qwen3 route name. Use `no-auth-required` only when the listener accepts this fixed bearer placeholder:

```json
{
  "embeddingProvider": "openai-compatible",
  "embeddingBaseUrl": "http://127.0.0.1:8080/v1",
  "embeddingModel": "qwen3-embedding",
  "embeddingApiKey": "no-auth-required"
}
```

**What the wiki then sends:**

- Write-time requests can send page titles, metadata, and up to 8000 body characters (`lib/embeddings.ts`, `buildEmbeddingText`).
- Query-time requests can send search queries when stored vectors exist (`lib/recall.ts`, `searchWikiHybrid`). Repeated queries use a cache. Without vectors or authentication, or after a failure, keyword search stays.
- Backfill needs a call of the upstream tool `wiki_reindex_embeddings`. It can send all existing pages and cost money.

[The embedding keys](memory-reference.md#the-embedding-keys-of-the-wiki) has the exact rules for the address and the key. Not verified: endpoint compatibility, dimensions, input limits, backfill and retrieval quality.

## Turn wiki embeddings off

Wiki embeddings can compete with OpenViking for the same local embedding listener. The doctor warns when both use the same host and port, or when wiki embeddings run beside the enabled `openviking` module. Different URL paths can be one service.

Do not delete the vault or its metadata. The vector store `.llm-wiki/meta/embeddings.json` can stay for later.

1. Back up the profile's `settings.json` and the project's `.pi/settings.json` before editing them.
2. Remove these four settings from the `llm-wiki` section in both files. A blank or `null` project value does not erase a nonempty global value:

   - `embeddingProvider`
   - `embeddingBaseUrl`
   - `embeddingModel`
   - `embeddingApiKey` or `embeddingApiKeyEnv`; remove both if both exist.

3. Keep the other `llm-wiki` settings unchanged.
4. Restart running Pi sessions. The edit alone does not stop current requests: until the restart, sessions can keep old settings and in-flight work. The 0.12.5 and 0.13.1 packages also reload settings at some operation boundaries (source reading).
5. Run `/tenantext-doctor` in the restarted session. Both `wiki_embeddings_on` and `wiki_embeddings_shared_endpoint` should be absent.

Without `embeddingProvider`, the wiki uses keyword search, also with stored vectors, and makes no embedding requests (source reading of 0.12.5 and 0.13.1). Trusted project settings can enable embeddings again; review those settings before a start. The kit never opens or deletes wiki pages or `meta/embeddings.json`.

**What the doctor can tell.** It only reads configuration: no credential field, no authentication test, no embedding request, no fix. An info line means a provider is configured, not that it works. The doctor compares every readable OV endpoint, including the server URL and `embedding.dense.api_base` when available. A client without readable server configuration cannot prove that the services use separate embedding endpoints.

To remove the wiki, see [Remove a memory](../memory-modules.md#remove-a-memory). The vault stays.
