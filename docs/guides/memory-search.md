# Memory search

The `memory-search` module gives Pi the tool `memory_find` and the short skill `memory-search`. One call of the tool searches the memory stores of the profile in parallel, can rank the hits with a decision model, and returns at most 4 excerpts and 6 pointers. Its package is `packages/memory-chain`. [The package README](../../packages/memory-chain/README.md#the-on-demand-search) has the first search, and [the search reference](../../packages/memory-chain/docs/search-reference.md) the stores and the limits.

The tool stores nothing. It sends the query to the OpenViking server through `openviking_find` and to the decision model; see [what leaves the computer](../../packages/memory-chain/README.md#what-leaves-the-computer).

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- **One or more stores.** The module installs none:

  | Store | How the tool searches it |
  | --- | --- |
  | OpenViking, with the module `openviking` and its own server | `openviking_find` |
  | Hermes, with the module `hermes` | `memory_search` |
  | The personal wiki `~/.llm-wiki/wiki/` | Its own reader, which needs Node 24 for `node:sqlite`. Under an older Node, `wiki_recall` of the module `wiki`. |

  A store whose tool is not active is `unavailable` in the result. The other stores still answer.
- **Room in the prompt.** The five guidelines of the tool go into each system prompt of the profile while the tool is active, also with no store.
- **The clone in its place**, with `packages/openviking-pi` beside the package, because the package imports `../openviking-pi/shared/` by a relative path.
- **Optional: a decision model** on a loopback address with a key, to rank the hits. Without a key, the result holds the first three hits and `fallback: true`. The module installs no decision model.

## Set the key of the decision model

For each question, the ranker takes the key from the first of these:

1. An explicit key option.
2. The private key file `~/.config/owner-popup/decider.key` (under `XDG_CONFIG_HOME` when it is an absolute path).
3. `DECISION_API_KEY` in the environment of Pi. The ranker also uses it when the file is invalid or unreadable.

See [the decider ranker](../../packages/memory-chain/README.md#the-decider-ranker).

## Add memory-search

Do [add a module](modules.md#add-a-module) with `memory-search` in the `--with` list. `--with all` leaves it out. The installer asks nothing more and runs no npm command. It adds `<clone>/packages/memory-chain` to the `packages` list of the profile settings. Pi loads the extension `index.ts` and the skill folder `pi-skills`.

The shadow search of the package stays off until you write its switch file; see [the switch](../../packages/memory-chain/README.md#the-switch).

## Remove memory-search

Delete the `packages/memory-chain` entry from the `packages` list of `<profile>/settings.json`. The memory stores do not change.

Not verified: a live Pi session of a profile of `install.sh --with memory-search` with live stores.
