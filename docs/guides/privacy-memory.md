# What memory, knowledge and session tools read, send and keep

[The privacy guide](privacy.md) has the other components. An agent that uses one of these tools sends the text that it finds to its model provider.

`<profile>` is the folder of your Pi profile.

## cross-session-recall

Warning: every install has this part, and it stores a credential that you paste into Pi in clear text.

- **Reads:** each prompt that you type in the terminal interface of Pi. It leaves out commands of Pi and of extensions, shell commands with `!`, and texts with the form of a task or a result of another agent.
- **Sends:** nothing.
- **Keeps:** the text, its time, the working folder and the session file in one store for all your profiles, `~/.local/share/tenant-pi/cross-session-recall/history.sqlite3` (mode `0600`), with no limit of age or number. Two variables [move it](../../packages/tenantext/docs/cross-session-recall.md#the-store).
- **Switch off:** first run `/recall-clear`, because this command goes away with the part. After your yes, it deletes the stored texts for every profile that shares the store, but not [a store at another place or of an earlier version](core-components.md#reports-and-typed-text). [Other copies of a prompt](../../packages/tenantext/docs/cross-session-recall.md#delete-your-prompts) stay, for example in the session file. Then switch the part off with `/resources`.

## Memory modules

The core install has none of them. Install one only after you agree to what it stores and sends. [Choose a memory](../memory-modules.md#what-each-memory-stores-and-sends) compares them and names their model calls.

- **`hermes`** keeps an index of your sessions and memory files below `<profile>`. By default, [its reviews](memory-hermes.md) send session text to a model.
- **`wiki`** keeps pages in [a vault in your home folder](memory-wiki.md#which-vault-a-session-uses). The extension writes there when the agent uses a wiki tool. With [embeddings](memory-wiki.md#turn-wiki-embeddings-on), page text and searches go to the address that you set, else `OPENAI_BASE_URL` or `https://api.openai.com`.
- **`openviking`** sends each turn of the conversation, with the inputs of its tools, and a search with each prompt, to the OpenViking server that you set. A file in a repository can switch both on again, so [use the variable](../../packages/openviking-pi/README.md#switch-it-off) for a private run. [Two settings](memory-reference.md#openviking) change that: with `OPENVIKING_MCP_URL`, the text and the login of each tool call go to that address, and with `sealSecrets`, your input and the tool results also go to the server, to replace secrets. When the server does not answer, [the text waits on the disk](memory-openviking.md#text-that-waits-for-openviking).
- **`agentcore`** sends each typed prompt to AWS, and each proposal that a person confirms, with the names of project, agent and computer.

Warning: with `ambientPersonalVault: true`, the default of the package, the wiki also adds text from the vault to each prompt in each folder. That text goes to the model provider of the session.

## memory

The memory viewer is a page of [servr](privacy-services.md#servr), behind its login.

- **Reads:** without a settings file, only its own sample data. With `~/.config/tenant-servr/memory-sources.json` (mode `0600`), the memory that this file names:
  - OpenViking and OpenKnowledge, with a login from a file of mode `0600`, never from a variable
  - the files of a wiki vault and of Hermes
  - records of AgentCore, with the sign-in profile of your AWS configuration that the file names
- **Sends:** the login of a source only to the server of that source, with your search text. That server can be another computer, or AWS. Without a settings file, it sends nothing.
- **Keeps:** no file of its own. servr writes the path of each request into [`server.log`](privacy-services.md#servr), without your search text and without the IDs of the entries that you open. The viewer changes no memory, with one exception: the review of an AgentCore source with a `review` setting moves one proposed record.

## memory-search

This is the Pi tool `memory_find`.

- **Reads:** the wiki `~/.llm-wiki/wiki/` as files, Hermes through `memory_search`, and for its key `~/.config/owner-popup/decider.key` (under `XDG_CONFIG_HOME` when it is an absolute path), then `DECISION_API_KEY`.
- **Sends:**
  - The query to the OpenViking server, through `openviking_find` of the module `openviking`.
  - The query to a remote embedder of the wiki, only when `wiki_recall` replaces its own reader and the wiki has such an embedder.
  - With a valid key file or `DECISION_API_KEY`: the key, the query and at most 200 characters of each hit, without the ID fields, to [a decision model](../../packages/memory-chain/README.md#the-decider-ranker) on a loopback address. When you forward that address, [the text goes to another computer](../../packages/memory-chain/README.md#what-leaves-the-computer).
- **Keeps:** a search on demand writes no file and changes no memory text. Hermes updates its usage counters for the hits.
- **The measuring mode** is off until you write [its switch file](../../packages/memory-chain/README.md#the-switch). It sends each prompt to OpenViking by itself, and with a key its last 2,000 characters to the decision model. It keeps a line without text for each prompt in `tenant-pi/memory-chain/shadow-<date>.jsonl` below `~/.local/state` or `XDG_STATE_HOME`. Nothing removes these files. Delete the switch file to stop the mode.
- **Switch off:** without a key, the decision model gets nothing.

The command [`usage-report.mjs`](../../packages/memory-chain/README.md#the-usage-ledger) reads your session files when you start it. With `--hindsight-url`, it sends `HINDSIGHT_API_KEY` to that address.

## okknow

- **Reads:** `OPENKNOWLEDGE_USERNAME` and `OPENKNOWLEDGE_PASSWORD`.
- **Sends:** both as HTTP Basic login only to the server that you configured: MCP requests to `/mcp` and GET requests to `/api/document`. It refuses another address and a redirect, and uses no proxy. Its setup also [checks the server](privacy-installer.md#requests-during-the-install).
- **Keeps:** the address in `~/.config/okknow/config.json`, and a copy of a page below `~/.cache/okknow/backups/` before it replaces that page.
- **Limits:** `auth-header` prints the login header only to a pipe, for MCP.

## confluence

The wrapper `confluence-kit` starts the command `confluence` of confluence-cli, which you install yourself.

- **Reads:** the wrapper reads only its two switches and `PATH`, and no login. `confluence` reads the `CONFLUENCE_*` variables, else its `config.json` in `$CONFLUENCE_CONFIG_DIR`, `~/.confluence-cli` or `~/.config/confluence-cli`. Without a token there, it reads the macOS Keychain, then `~/.netrc` or `$NETRC`.
- **Sends:** `confluence` sends the login and the requests only to your Confluence site. The wrapper gives `confluence` its whole environment, also the token.
- **Keeps:** the wrapper writes no file. With `CONFLUENCE_CLI_ANALYTICS` set, `confluence` counts its commands in a local `stats.json`. `export`, `attachments --download`, `edit -o` and `convert -o` write files where the caller says, also over an existing file.
- **Limits:** by default, the wrapper refuses each command that changes or deletes data in Confluence, and sets `CONFLUENCE_READ_ONLY=true`. With `TENANT_CONFLUENCE_WRITES=1`, `confluence` can also create, change and delete there. The skill asks you before each one.

## tracker-site

This skill writes a short restart brief of a repository.

- **Reads:** the repository, and issues with `GITEA_TOKEN`, another variable or a token file that you configure. To find OpenKnowledge, it reads `~/.pi/agent/mcp.json`, but it writes nothing to that server.
- **Sends:** the issue token in GET requests to `issues.api` or `TRACKER_ISSUES_API`; without such an address, nothing. Only on your command to publish, it sends the HTML in a POST or PUT request, with the token of a file that you name. An update also sends the edit token. Then it opens the link to check it.
- **Keeps:** the brief in the repository, and by default its state in `~/.pi/agent/tracker-state/<repo-slug>/` and receipts with edit tokens in `~/.pi/agent/tracker-publications/`. Both folders are in the live profile, not in the one of `PI_CODING_AGENT_DIR`.

## Skills that read your sessions

These skills run only when you ask for them.

Warning: their files hold text of your sessions. Share one only on purpose.

### skill-doctor

- **Reads:** by default, the sessions of Pi from the OpenViking server that `OPENVIKING_*`, `~/.openviking/ovcli.conf` or `~/.openviking/ov.conf` names, and the sessions of your other agent programs (Codex, Grok, ZCode, Warp and Hermes) from their files. With `OPENVIKING_CREDENTIAL_SOURCE=env`, only the variables count. It also reads the skill files, and runs `git` for the repositories and their `origin`.
  Without a configured server, when it does not answer or reports that it is not healthy, or with `--source local`, it reads all sessions from the files. A refused login ends the run without a local read.
- **Sends:** only GET requests to that server, with the API key, the account and the user in headers. It uses no proxy and follows no redirect.
- **Keeps:** the collected sessions, `report.json` and `report.html` in a new temporary folder. When you run its collector `collect_sessions.py` yourself without `--out`, it writes to `./skill-doctor-report`, also in a repository.

### bash-to-skills

- **Reads:** the session files of Pi (`PI_CODING_AGENT_DIR`, `~/.pi/agent` and each folder of `~/.pi/profiles`), and the file names in `~/.local/share/tenant-pi/scripts` or under `XDG_DATA_HOME`.
- **Sends:** nothing.
- **Keeps:** `report.md` and `report.json` in a new temporary folder or the one of `--out`: shapes of commands, counts, names of folders and paths of session files. A shape leaves out the values of arguments. A part that looks like a credential becomes `<redacted>`, or the whole shape is left out.

Warning: this can miss a secret. It does not see a value with no password word before it, for example `mysql -pX` or `curl -u me:X`, or a name and its value apart, for example in a table. Keep the report on this computer.

### workflow-from-chats

- **Reads:** the script reads the session files of Pi, in the same folders as `bash-to-skills`. The agent reads its result, your rules and memories, but opens no session file.
- **Sends:** the script sends nothing. The agent sends what it reads to its model provider.
- **Keeps:** `words.jsonl` (mode `0600`) in a new private temporary folder, until you delete it: the full text of what you typed and chose, and paths of session files. It removes credentials by the rules of `bash-to-skills`.

Warning: like `bash-to-skills`, it can miss a secret.
