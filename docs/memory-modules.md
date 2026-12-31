# Choose a memory

A memory module stores or sends text of your sessions. Install one only after you agree to that. This page helps you choose one and links to the setup of each.

## What each memory stores and sends

| Module | Stores | Sends | Model calls of its own |
| --- | --- | --- | --- |
| `hermes` | Session index and memory files under `<profile>` | Nothing | Yes with the package defaults; see [the Hermes config file](guides/memory-hermes.md#the-hermes-config-file) |
| `wiki` | Pages and metadata in the personal vault `~/.llm-wiki/`, or `$WIKI_HOME/.llm-wiki/` | Recall text in each prompt to the model provider; with embeddings, page text to the embedding endpoint | Only for an ingest task, with the session model or `taskModel` |
| `openviking` | [A pending queue](guides/memory-openviking.md#text-that-waits-for-openviking), one folder for each destination, and a recall ledger under `~/.openviking/` | Each turn to the OpenViking server; tool results only with `captureToolResults` | No |
| `agentcore` | Nothing | Each typed prompt to AWS for recall, and each proposal that the person confirms | No |
| `memory-search` | Nothing | The query of a `memory_find` call to the OpenViking server through `openviking_find`, and to the decision model when one is set up | No |

The table counts only what the module adds. Your prompts go to your model provider with each memory, and without one.

- **A memory for one profile, on this computer only**: take `hermes`. Each profile has its own store.
- **Notes that all your profiles share and that you can read as files**: take `wiki`. Recall puts its text into the prompt unless you use the quiet setup in [the wiki settings](guides/memory-wiki.md#the-wiki-settings).
- **Capture of each conversation on a server of your own**: take `openviking`. You run the server.
- **A memory that several people share**: take `agentcore`. It needs AWS and [the owner steps](guides/memory-agentcore.md#owner-steps).
- **One search over the memories that you have**: add `memory-search`.

The kit writes no setting of a memory module: it starts with the defaults of its package, and you change them in the profile. Not verified: live capture behavior.

## Set up a memory

Do the steps on the page of your memory. They include the install and what must be ready before the first start:

- `hermes`: [Set up Hermes](guides/memory-hermes.md). Without its config file, the module makes model calls of its own.
- `wiki`: [Set up the wiki](guides/memory-wiki.md).
- `openviking`: [Set up OpenViking](guides/memory-openviking.md). It has a check of the server that gets your text.
- `agentcore`: [Set up AgentCore Memory](guides/memory-agentcore.md).
- `memory-search`: [Memory search](guides/memory-search.md).

Pi loads `packages/openviking-pi` and `packages/agentcore-pi` from the clone of the kit, so keep the clone in place.

## Remove a memory

Run `remove` with the source of the module and [the launcher of your profile](../POST_INSTALL.md#after-the-install). It changes only that profile and deletes no stored memory. For the clone in `~/tenant-pi` and the profile `main`, use only the line of your module:

```sh
"$HOME/.local/bin/main" remove npm:pi-hermes-memory
"$HOME/.local/bin/main" remove npm:@zosmaai/pi-llm-wiki
"$HOME/.local/bin/main" remove "$HOME/tenant-pi/packages/openviking-pi/index.ts"
"$HOME/.local/bin/main" remove "$HOME/tenant-pi/packages/agentcore-pi/index.ts"
```

For `memory-search`, see [Remove memory-search](guides/memory-search.md#remove-memory-search).

## The pages of each memory

| Memory | Set up and use | Look up |
| --- | --- | --- |
| Hermes | [Set up Hermes](guides/memory-hermes.md) | [Hermes facts](guides/memory-reference.md#hermes) |
| Wiki | [Set up the wiki](guides/memory-wiki.md) | [Wiki facts](guides/memory-reference.md#wiki) |
| OpenViking | [Set up OpenViking](guides/memory-openviking.md) | [OpenViking facts](guides/memory-reference.md#openviking) |
| AgentCore | [Set up AgentCore Memory](guides/memory-agentcore.md), [send reviewed records](guides/memory-submit.md) | [The security of the shared memory](shared-memory-security.md) |
| Memory search | [Memory search](guides/memory-search.md) | [The package README](../packages/memory-chain/README.md#the-on-demand-search) |

For the maintainer of the kit: [the maintenance of the memory modules](guides/memory-maintenance.md).

### An existing vault

A new profile of the same account uses an existing wiki `~/.llm-wiki/` with no extra setting. Read [which vault a session uses](guides/memory-wiki.md#which-vault-a-session-uses) before the first start.

### Wiki embeddings

They are off until you set a provider. With them on, page text goes to the embedding endpoint. See [Turn wiki embeddings on](guides/memory-wiki.md#turn-wiki-embeddings-on).

### Switch wiki embeddings off

Follow [Turn wiki embeddings off](guides/memory-wiki.md#turn-wiki-embeddings-off). Do not delete the vault or its metadata.

### AgentCore Memory

`agentcore` connects Pi to the shared AgentCore Memory of several people. See [Set up AgentCore Memory](guides/memory-agentcore.md).

## Sections that moved

Older versions of the kit link to these headings on this page.

| Section | New place |
| --- | --- |
| <a id="hermes-what-the-pinned-source-does"></a><a id="the-hermes-config-file"></a>Hermes | [Set up Hermes](guides/memory-hermes.md) |
| <a id="wiki-what-the-pinned-source-does"></a><a id="the-wiki-settings"></a><a id="the-vault-check"></a>Wiki | [Set up the wiki](guides/memory-wiki.md) |
| <a id="openviking-what-the-vendored-source-does"></a><a id="before-you-start-openviking"></a><a id="text-that-waits-for-openviking"></a>OpenViking | [Set up OpenViking](guides/memory-openviking.md) |
| <a id="start-and-setup"></a><a id="one-memory-for-each-stage"></a><a id="owner-steps"></a>AgentCore: start and setup, one memory for each stage, owner steps | [Set up AgentCore Memory](guides/memory-agentcore.md) |
| <a id="distill-review-and-submit"></a><a id="submit-reviewed-records"></a>Distill, review and submit | [Send reviewed records](guides/memory-submit.md) |
| <a id="refresh-the-vendored-copy"></a><a id="the-load-path"></a><a id="test-coverage"></a>Refresh the vendored copy, the load path, test coverage | [Maintenance of the memory modules](guides/memory-maintenance.md) |
