# In-tree packages

This page is for a person who changes the kit: what each folder in `packages/` holds, how you test it, and which limits a change must respect. To choose and add a module, read [the module guide](guides/modules.md).

## The packages

Run each `npm` command of the table in the folder of the package, or in its `app/` folder where the row says so. The other commands run at the root of the clone, unless the row says "in the folder". "No npm step" means that the tests need no `npm ci`.

| Package | What it holds | Tests |
| --- | --- | --- |
| `tenantext` | The Pi package that the core install loads: extensions, skills and prompts | [The steps](#tests), with links to Pi |
| `memory-chain` | [The memory chain](#memory-chain-packagesmemory-chain), module `memory-search` | `npm test`, no npm step |
| `openviking-pi` | [The vendored OpenViking extension](#openviking-extension-packagesopenviking-pi), module `openviking` | [`scripts/pi_update.py qualify`](#install-step-and-tests) |
| `agentcore-pi` | The Pi extension of [the shared memory](#shared-memory-packagesagentcore-), module `agentcore` | `node --test packages/agentcore-pi/tests/`, no npm step |
| `agentcore-memory-core` | The library and the review command of the shared memory | `npm ci --ignore-scripts`, then `npm test` |
| `agentcore-memory-admin` | The registry script of the shared memory, a tool of the owner | `npm ci --ignore-scripts`, then `npm test` |
| `memory` | [The memory viewer](guides/memory-viewer.md), a section of servr. It is no Pi package | `npm ci --ignore-scripts`, then `npm test`. 2 live tests are always skipped |
| `servr` | [The local server](../packages/servr/README.md) with artifactr. `app/` holds the SvelteKit pages | The modules `tests/test_servr*.py`. In `app/`: `npm ci --ignore-scripts`, `npm test` and `npm run typecheck` |
| `walkr` | [Walkr](../packages/walkr/README.md), Compare and Feedback. `app/` holds the SvelteKit pages | `npm ci --ignore-scripts`, then `npm test`. 2 tests need `HUMAN_REVIEW_TEST_PI_PACKAGE` and are else skipped. In `app/`: `npm ci --ignore-scripts`, `npm test` and `npm run typecheck` |
| `agent-mail` | [Agent mail](../packages/agent-mail/README.md): the command `agent_mail.py`, a skill and a Pi extension | `npm test`, no npm step. Then `python3 -m unittest discover -s tests` in the folder |
| `commandr` | [Commandr](../packages/commandr/README.md), a command for Node 24. It is no Pi package | `npm test`, no npm step. Then `python3 -B -m unittest discover -s heavy/tests` in the folder, and the same with `watch/tests` (also `commandr fleet`) and `copy/tests` |
| `okknow` | [The skill and command for an OpenKnowledge server](../packages/okknow/README.md) | `python3 -m unittest tests.test_okknow` |
| `heliumpublic` | [The skill and command for a remote Helium browser](../packages/heliumpublic/README.md) | `python3 -m unittest tests.test_heliumpublic` |
| `confluence` | [The skill and wrapper for `confluence-cli`](../packages/confluence/README.md), which you install | `python3 -m unittest tests.test_confluence` |

- No package test needs the network or a real account. `npm ci` and the qualification install from the public npm registry.
- [`python3 scripts/check.py`](guides/full-check.md) runs the suites of each package that you changed, except the suite of `openviking-pi`, which has no `test` script. `--all` runs the suites of all packages.
- Where a `package.json` has `engines`, that is the Node range of the package. Most use the range of the kit, `runtime.nodeRange` in `config/manifest.json`. `openviking-pi`, `memory` and `walkr` accept more, Walkr from Node 20.19.
- The repository MIT license covers our own packages. `openviking-pi`, `tenantext` and `walkr` have a license file of their own.
- [The publish set](guides/add-a-public-file.md) takes each tracked file of these folders except installed dependencies and build output.

## Kit components

Each extension and each skill that the kit installs is part of one component in `config/manifest.json`. The entry holds the path, the resources, the requirements, the variables that it reads (`env`), the status and the gaps: the facts that no test proves. [The core components](guides/core-components.md#the-manifest) explains the entry, and [the status labels](guides/modules.md#status-labels) the status.

- **Source.** An in-tree component has the source kind `tree`: `{"kind": "tree", "path": "packages/<name>"}`. The components `coordinator-skills` and `knowledge-skills` each hold several skills. `questions` is no in-tree package: its source is an npm package at the exact version of `source.spec`, and the settings template of the core install declares it.
- **Load.** The core install loads every component of `packages/tenantext`, because `install.sh` names the package folder in the profile settings. A profile declares each package once in `settings.packages`: `tenantext` with the absolute path of its folder, `openviking-pi` and `agentcore-pi` with their `index.ts`. An entry with filters loads [only the named resources](../packages/tenantext/README.md#one-extension).
- **Place.** The profile depends on the place of the clone. After you move the clone, change the paths of `settings.packages`.
- **Dependencies at load time.** The extensions of `packages/tenantext` need no `node_modules/`. OpenViking and AgentCore need `npm ci --ignore-scripts` before their first start: see [the memory modules](memory-modules.md).
- **Not in the kit.** The Herdr application is a program of the computer. The components `herdr` (a skill) and `herdr-watch` need it, with Python 3. See [Herdr and the question tool](herdr-setup.md).
- **Proof.** `scripts/pi_update.py qualify` resolves and loads each extension and skill of `packages/tenantext` in a profile of `install.sh`, with no session and no `node_modules` of the package. No other test loads them with the kit pin (the gap `pi_line_unqualified`). Not verified: a clean client, and a live session with `herdr-watch` in a Herdr pane.

### Imports between extensions

`ops-footer` and `doctor` import files of other extensions. Such an import does not need the other component to be on.

- `ops-footer` uses code of `context-meter` (`service.ts`, `bar.ts` and `next-move.ts`) at run time, and only types of the usage meters.
- `ops-footer` and `context-meter` exchange events: who owns the display, and one shared next-move request for each run.
- The manifest keeps `context-meter` as a requirement of `ops-footer`. This is a safe choice, not a proven need.

Not verified: how `ops-footer` and `doctor` behave when the other extensions are off.

### Decision-server credential

`context-meter` reads the variable that `nextMoveKeyEnv` names, by default `TENANTEXT_NEXT_MOVE_KEY`. When `nextMoveUrl` is set, each POST goes to that address, with the key as a Bearer header. Without a key it goes out without this header. The default address is empty. The request also holds session counters and the last 300 characters of your last message, counted after both ends were trimmed and each run of white space became one space: [the privacy page](guides/privacy-meters.md) has all of it. Not verified: these requests in a Pi profile.

## Tenantext (`packages/tenantext`)

Read [the README](../packages/tenantext/README.md) to use the package, and [its development page](../packages/tenantext/docs/development.md) for its layout. The license is `packages/tenantext/LICENSE`. The notices for the parts of others are in `THIRD_PARTY_NOTICES.md` and `licenses/` beside it. `@types/node` is pinned to a version of the Node line of the kit.

`PATTERN_ALLOW` in `scripts/publish_check.py` holds the exact text of reviewed package lines that match a token pattern of the publish check and hold no secret, for example a line that names a variable. Each entry counts for one file, so a changed line or the same line in another file is a new finding.

### Tests

1. Go to the package and install the dependencies of the lock file. `npm ci` deletes the links of step 2, so run it first:

   ```sh
   cd packages/tenantext
   npm ci --ignore-scripts
   ```

2. Link the three Pi packages that the tests and the type check import. They are optional peer dependencies, and the lock file does not install them. `G` is the `@earendil-works` folder of the global Node modules. Change its line when your Pi is in another place:

   ```sh
   G="$(npm root -g)/@earendil-works"
   mkdir -p node_modules/@earendil-works
   ln -sfn "$G/pi-coding-agent" node_modules/@earendil-works/pi-coding-agent
   ln -sfn "$G/pi-coding-agent/node_modules/@earendil-works/pi-ai" node_modules/@earendil-works/pi-ai
   ln -sfn "$G/pi-coding-agent/node_modules/@earendil-works/pi-tui" node_modules/@earendil-works/pi-tui
   ```

   A Pi from `npm install --prefix <dir>` without `--global` has the three packages side by side in `<dir>/node_modules/@earendil-works`. Link each one from there.
3. Read the version of the linked Pi. The links decide which Pi the tests use, and a computer can have more than one:

   ```sh
   node -p "require('./node_modules/@earendil-works/pi-coding-agent/package.json').version"
   ```

   Two tests of the MCP override in `test/resources-inventory.test.ts` and `test/resources-writers.test.ts` fail with a Pi older than `1.0.1`. Link a later Pi. Do not change the tests.
4. Run the tests:

   ```sh
   npm test
   npm run typecheck
   python3 -m unittest discover -s skills/herdr/tests
   python3 -m unittest discover -s tracker/tests -t .
   python3 -m unittest discover -s skills/coordinator-skills/skill-doctor/tests
   ```

`python3 scripts/check.py` runs all of them. Without the dependencies or the links, it fails with a line that names this page. `node_modules/` can stay, because the publish check ignores it. A tracked file below a `node_modules/` folder fails that check with `tracked_in_node_modules`.

## Shared memory (`packages/agentcore-*`)

These packages connect agents to one AgentCore Memory in AWS that several people share. They change no local memory store. [The guide](guides/memory-agentcore.md) has the setup, [the security document](shared-memory-security.md) the design, and the README of each package its own facts.

- **The core**, `agentcore-memory-core`, is a library and not a component: no manifest entry names it. `src/types.ts` is the contract and `src/index.mjs` implements it. The other packages import it by a relative path, so the folders must stay side by side. Its lock file installs the AWS SDK for them, at an exact version. It calls `RetrieveMemoryRecords`, `ListMemoryRecords`, `BatchCreateMemoryRecords` and `BatchUpdateMemoryRecords`, and has no delete action.
- **The Pi extension**, `agentcore-pi`, recalls before each typed prompt. Its tool `agentcore_propose` writes only after the person confirms. It captures nothing else. OpenViking stays the primary memory. The start line of Pi names the person config in `AGENTCORE_MEMORY_CONFIG_FILE` and removes an inherited `AGENTCORE_MEMORY_CONFIG`. The credentials come from the AWS profile of that config, else from the default chain of the AWS SDK. One test loads the real core in a process of its own and sends no AWS request.
- **The admin script**, `agentcore-memory-admin/bin/registry.mjs`, is a tool of the owner that no profile loads. A dry run is the default and changes nothing. Only the coordinator runs the apply step (`--apply --profile <admin>`), with the admin login of the owner, after a dry run and the word of the owner. The tracked `registry.example.json` holds invented people. Keep the real registry outside every repository.

The tests use fake clients or a fake core, and need no AWS login. [The live proof](shared-memory-live-proof.md) says what ran on AWS, [the reference of the admin script](../packages/agentcore-memory-admin/docs/reference.md#not-verified) which apply steps, and the README of each package what is not verified.

## Memory chain (`packages/memory-chain`)

The package has a search on demand and a shadow run. Its [README](../packages/memory-chain/README.md) has the stores, the limits, what each part sends, and the commands of the owner. [Memory search](guides/memory-search.md) is the page for users.

- **On demand.** The tool `memory_find` in Pi, and `node <clone>/packages/memory-chain/scripts/search.mjs -- '<query>'` in any shell. They work in each mode of the switch.
- **Shadow run.** One read-only search before each eligible prompt. It writes one record line and adds nothing to the prompt. The switch is `mode` (`off` or `shadow`) in `${XDG_CONFIG_HOME:-~/.config}/tenant-pi/memory-chain/settings.json`. No file means `off`.
- **Load.** Only in place from the clone, because it imports `packages/openviking-pi/shared/` by a relative path: `install.sh --with memory-search`, or `pi -e packages/memory-chain/index.ts` for one session.

It has no dependencies. The tests use stores of their own and a fake OpenViking server. Not verified: a live session with the switch on.

## OpenViking extension (`packages/openviking-pi`)

A vendored copy of the OpenViking memory extension for Pi. It sends the turns of a session to an OpenViking server and adds memories from there to each prompt. [The setup](guides/memory-openviking.md) and [the fields](guides/memory-reference.md#openviking) have guides. `DESIGN.md` in the package describes its modules.

- **Origin.** It comes from `examples/pi-coding-agent-extension` of a fork of OpenViking. [The maintenance page](../packages/openviking-pi/docs/maintenance.md) records the fork commit, the upstream base, and the changes of the fork and of the kit. Take a new version only with [the refresh steps](guides/memory-maintenance.md#refresh-the-vendored-copy).
- **License.** Apache-2.0, from `examples/LICENSE`. The root of the OpenViking repository uses AGPL-3.0.
- **`shared/` is source, not build output.** `sync.mjs` of the fork copies it from `examples/agent-hook-plugin/lib/`, with `flow/`, at the same commit.
- **Dependency.** `@modelcontextprotocol/client` at the exact version of `package.json`.

### Install step and tests

Install the one dependency in the clone before the first start of a profile with the package:

```sh
cd packages/openviking-pi
npm ci --ignore-scripts
```

`package.json` has no `test` script. [`scripts/pi_update.py qualify`](pi-update.md#qualify) runs every test in `tests/`, with a candidate Pi in a folder of its own. The lifecycle tests need that Pi, not only the dependency above. The qualification also checks, without the network, that Pi resolves and loads `index.ts`, and that it refuses the folder in place of the file.

Warning: `scripts/setup.mjs` is no test. It writes credentials to `~/.openviking/`. `e2e-live.mjs` and `e2e-live.sh` beside it need a live server, a Pi and a model.

A strict type check of the whole package still reports known errors: missing declarations of JavaScript files, the recall options and the MCP schemas.

Not verified: capture, recall and tools with a live server, and `npm ci` on a clean client.
