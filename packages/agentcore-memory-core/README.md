# AgentCore memory core

This package is the one core of the shared AgentCore Memory for several people. It reads the config of a person, recalls and proposes records, and lets a maintainer review proposals. This page is a reference for a developer who uses or changes it, and for a maintainer who uses [the review command](#the-cli).

The Pi extension, the review command and [the registry script](../agentcore-memory-admin/README.md) use the core.

[The security of the shared memory](../../docs/shared-memory-security.md) says who may do what, and which rules the core keeps. [The interactions](../../docs/shared-memory-interactions.md) show each step of a person.

## The contract

`src/types.ts` is the contract. It has only types and signatures, and `src/index.mjs` implements it. Every program above is built against it. A change of this file changes the contract and needs the coordinator's word.

| Part | Functions | Rule |
| --- | --- | --- |
| Config | `loadConfig`, `validateConfig` | One file for every program, without a key |
| Ids | `validateId` | `[a-z0-9][a-z0-9-]{0,63}`, so no wildcard |
| Namespaces | `namespaces` | Every namespace comes from this builder. Recall never names one of proposals or rejected records |
| Project | `resolveProject` | See [the project](#the-project) |
| Recall | `recall`, `formatContext` | One query for each namespace. A failure is reported, and the turn goes on. One block of text for all programs |
| Propose | `propose` | One record into the proposals of the person in the project, only after the question says yes |
| Review | `listProposals`, `showProposal`, `approve`, `reject` | Only for a maintainer. See [the review](#the-review) |
| Registry | `validateRegistry`, `personScope`, `submitScope`, `workerScope`, `renderPersonConfig` | The only place that decides what an identity may `read`, `write` and `move`. None may delete. The policies in IAM come from it |

| File | Holds |
| --- | --- |
| `src/index.mjs` | The config, the namespaces, the project, the AWS client, recall, propose and review. It exports every function of the contract |
| `src/registry.mjs` | The check of the registry, and the scope of each identity |
| `src/ledger.mjs` | [The review ledger](#the-review-ledger) |
| `src/cli.mjs`, `bin/agentcore-memory.mjs` | `main(argv, deps)` of the command, which the tests call with invented parts, and its entry |
| `tests/` | The tests. `tests/fixtures/registry.example.json` has their people |

## The config

The core takes the first of these:

1. `AGENTCORE_MEMORY_CONFIG`, the config as JSON text
2. The file in `AGENTCORE_MEMORY_CONFIG_FILE`
3. `~/.config/agentcore-memory/config.json`, or below `XDG_CONFIG_HOME` when it is set

`AGENTCORE_MEMORY_DISABLE=1` goes before all of them and gives no config. It stops only the calls of this core. An unknown field, bad JSON or a missing file that a variable names fails with the code `config`. The error never holds a value of the config.

## The project

`resolveProject` takes the first match:

1. `AGENTCORE_PROJECT`. A project that is not in the config gives no project, and the search ends.
2. The Git remote `origin` of the folder, compared with the `remotes` of the config. Both are first made equal: without scheme, user, `.git` and a slash at the end, and with the host in lower case. So `git@host:path` and `ssh://git@host/path` are the same. The port and the case of the path count.
3. The folder, compared with the `directories` by their real paths. The longest one wins.

Without a match, recall asks only for the global and the private records, and a proposal is refused.

## Recall and propose

- **The AWS client** starts at the first call, with the `profile` of the config, else with the default login of the AWS software. It has four methods: `retrieve`, `list`, `batchCreate` and `batchUpdate`. It has none for a delete, and it never repeats a call by itself.
- **Time limits.** `recallTimeoutMs` holds for each query of a recall. `writeTimeoutMs` holds for a proposal, a move, and each page of a list of proposals. The time for the client and the login counts too.
- **Recall** sends its queries at the same time. A failed or late one is named in `failed` and logs `AgentCore Memory: recall failed (<code>); turn continues`. The code is `aws_denied`, `aws_failed` or `timeout`.
- **The block of text** has one line of JSON for each record. A line break in a record stays inside its JSON text, so a record cannot add a line of its own.
- **A proposal** has at most 16,000 characters, counted in Unicode code points. Its `requestIdentifier` is the SHA-256 of the person, the project, the text and the time. The `clientToken` is the SHA-256 of the request without the token, as JSON with sorted keys.

## The review

Approve moves a proposal to the shared namespace of the project. Reject moves it to the rejected namespace of its person. Each is one `BatchUpdateMemoryRecords` call. The core copies and deletes nothing.

- **The proposer is needed.** Show, approve and reject take the `actorId` of the proposer, look only into `/project/<projectId>/proposals/<actorId>/`, and find the record id there. The id alone is not enough, because [the store lists one exact namespace](../../docs/shared-memory-live-proof.md#a-list-matches-one-exact-namespace). Another proposer gives `proposal_missing`. An id outside the rule gives `config` before any call.
- **The list** has 100 records on a page and at most 10 pages. It keeps a record only when its one namespace is that of a proposal, and with an `actorId`, of that person. `listProposals` without an `actorId` asks for `/project/<projectId>/proposals/`, and the live store answers with no record. Only `proposals list` without `--actor` does that. The config has no list of the members, so the maintainer names each one.
- **The move** sends the id, the time, `sourceNamespaces`, `namespaces` and all metadata, but no `content`. The metadata are the seven keys of the proposal and the keys of the review. `actorId` and `projectId` come from the namespace, not from what the proposer wrote. Each other key is dropped.

### The review ledger

The ledger is a private file of the maintainer with the text of each reviewed record. The default is `~/.local/state/agentcore-memory/review-ledger.jsonl`, or below `XDG_STATE_HOME` when it is set. `ledgerPath` in the config names another file.

- It has one line of JSON for each entry, and the core only adds lines. The file has mode 0600, in a folder that the core makes with 0700.
- Choose a path outside every repository. The core refuses only two Git work trees, that of the current folder and that of this package, except below `.local/` at their top.
- A move writes a line before the call (`approve` or `reject`) and one after it (`approve-done` or `reject-done`). Both have `sourceNamespace` and `targetNamespace`.
- When the first line fails, nothing moves. When the second one fails, the move is done, and the core logs it. A later move of the same record logs that the second line is missing.
- A broken line fails with the code `ledger`.

## The CLI

Run it in the root of the clone, with Node `>=24.0.0 <25`. The commands that call AWS need the AWS package, so install it first:

```sh
npm --prefix packages/agentcore-memory-core ci --ignore-scripts
node packages/agentcore-memory-core/bin/agentcore-memory.mjs --help
node packages/agentcore-memory-core/bin/agentcore-memory.mjs scope --registry packages/agentcore-memory-core/tests/fixtures/registry.example.json --person bruno
```

| Command | What it does |
| --- | --- |
| `resolve-project [--cwd <dir>]` | Prints the project as JSON |
| `recall --query <text> [--project <id>]` | Prints the block of text, or nothing without a record. It sends the query to AWS |
| `propose (--text <text> \| --file <path>) [--project <id>]` | Shows the preview, asks, writes, and prints the result as JSON |
| `proposals list --project <id> [--actor <id>]` | Prints one line of JSON for each proposal of the member `--actor`. Without `--actor`, the live store gives none |
| `proposals show --project <id> --actor <id> --id <recordId>` | Prints one proposal |
| `proposals approve --project <id> --actor <id> --id <recordId> [--reason <text>]` | Shows the preview with both namespaces, asks, and moves the record to the shared namespace |
| `proposals reject --project <id> --actor <id> --id <recordId> --reason <text>` | The same, into the rejected namespace of the proposer |
| `scope --registry <file> --person <actorId>` | Prints the scope and the config of a person as JSON. It needs no config and calls no AWS |

- `--actor` names the proposer, the `actorId` in a line of `proposals list`. `--config <file>` names the config for one run.
- **The question** `y/N` reads one line from the terminal. Without a terminal the answer is no, and no flag skips the question. So an agent cannot confirm through a pipe.
- The preview and the question go to standard error, the result to standard output. An error prints one line `agentcore-memory: <code>` and ends with 1. Wrong use ends with 2.

## The live store

### The lag of the list index

A new proposal is missing in the list for some minutes. Show, approve and reject then print `agentcore-memory: proposal_missing`. After a move, the old list still has the record for a while, and the new one does not have it yet. Wait and run the command again. [The live proof](../../docs/shared-memory-live-proof.md#the-lag-of-the-list-index) has the measured times.

### The store keys

The store adds [keys of its own](../../docs/shared-memory-live-proof.md#the-store-keys) to the metadata of each record, for example `x-amz-agentcore-memory-recordType`. The core keeps each value of type text. So two of them show in the recall, in the lines of `proposals list`, in the preview of a review, and in the first ledger line. A move does not send them, and the store keeps its own.

## Tests and dependencies

`package.json` pins `@aws-sdk/client-bedrock-agentcore` to one exact version, also for the Pi extension, which has no AWS package of its own. After the install step of [the CLI](#the-cli), run:

```sh
node --test packages/agentcore-memory-core/tests/
```

The tests use invented clients, and need no login and no network. [The live proof](../../docs/shared-memory-live-proof.md) ran recall, propose, show, approve and reject on the real store, and lists what is not verified.

The tests use [the example people](../../docs/shared-memory-interactions.md#the-example-people).
