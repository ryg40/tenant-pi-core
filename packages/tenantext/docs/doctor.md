# The doctor

The doctor checks what this machine has: packages, logins, meters, memory settings and the desktop modules. It can write the matching settings. Run it once on a new machine.

## Run it

Like the meters, the doctor sends the token of a Copilot or Anthropic login to the usage endpoint of its provider. See [meters and logins](../../../docs/guides/core-components.md#meters-and-logins).

In Pi:

1. Run `/tenantext-doctor`. Each line starts with `✓`, `·`, `⚠` or `✗`.
2. Run `/tenantext-doctor fix` to write what it detected. It copies an existing file to `<file>.bak` first and never prints a credential.
3. Run `/reload`.

In a shell, the doctor also checks the package entry, duplicate local copies of Tenantext and the peer packages. It reads the Pi folder in `PI_CODING_AGENT_DIR`, else `~/.pi/agent`. For a profile of the kit, name its folder, here `main`. From the root of the clone:

```sh
cd packages/tenantext
PI_CODING_AGENT_DIR="$HOME/.pi/profiles/main" npm run doctor
```

To write the settings, add `-- --fix` to the last line. `fix` writes only the Pi package entry, the peer package links, the Codex account list and the Copilot source order.

## Which meters show

| Meter | Shown when |
| --- | --- |
| Codex | An `openai-codex` or `openai-codex-N` login exists in Pi's `auth.json` |
| Copilot | Pi has a Copilot provider: a `github-copilot` login, `COPILOT_GITHUB_TOKEN`, or a `github-copilot` default provider or enabled model (see [Copilot usage](copilot-usage.md)) |
| Google | Pi has a `google-ai-ultra` login (see [Google AI Ultra usage](google-ultra-usage.md)) |
| Claude | Pi has an active `anthropic` OAuth login of a subscription (see [Anthropic usage](anthropic-usage.md)) |
| Health (OK, OV) | A health URL is set in the footer settings or the environment |
| Codex automatic routing | `TENANTEXT_LITELLM_BASE_URL` is set |

## The language rules

The row `rules-pi` says whether the plain language block that Pi loads is current and on. `fix` does not change it.

## The wiki

| Diagnostic | Level | Meaning |
| --- | --- | --- |
| `wiki_embeddings_on` | info | `embeddingProvider` is set. The line names the model and the host only, not the login or the health of the endpoint. |
| `wiki_embeddings_shared_endpoint` | warn | The wiki embeddings share a host and port with a readable OpenViking endpoint, or the `openviking` module is enabled. |

Neither line appears without `embeddingProvider`. An endpoint of its own without the module gives only the info line. [Switch wiki embeddings off](../../../docs/guides/memory-wiki.md#turn-wiki-embeddings-off) has the keys to remove and the check after the restart.

- The doctor reads the global `settings.json` and `.pi/settings.json` of the project. Embedding settings of the project win when they are not empty.
- It reads only the endpoint fields of `OPENVIKING_URL`, `OPENVIKING_BASE_URL`, `OPENVIKING_MCP_URL` and the OpenViking files. The paths come from `OPENVIKING_CLI_CONFIG_FILE`, `OPENVIKING_CONFIG_FILE` and `~/.openviking/{ovcli.conf,ov.conf}`. A missing or unreadable file gives no endpoint.
- It compares the host and the port, not the path. For the module, it uses the package entries and filters of the profile, also those of the project.

## Computer use

These checks run only when the profile lists the package.

On Linux, for `npm:@agent-sh/computer-use-linux`:

- `computer-use-version`: the installed version in `<profile>/npm` against the pin of `config/manifest.json`. Without that file, the version of the profile line counts.
- `computer-use-binary`: the program that the extension starts, in its order: `COMPUTER_USE_LINUX_BIN`, the binary of the package, then `computer-use-linux` on `PATH`.
- `computer-use-readiness`: the blockers and warnings of the `readiness` block of `computer-use-linux doctor`. That command reads the desktop state. The doctor never runs the setup commands of the package, so it changes no desktop setting.

On macOS, for `npm:@injaneity/pi-computer-use`. These checks make no network request, read no credential and offer no fix:

- `computer-use-macos-version`: the installed version against the pin.
- `computer-use-macos-helper`: the program in `pi-computer-use.app`, unless `PI_CU_SOCKET_PATH` selects another socket. Leave this variable unset for the default socket, because an empty value gives a warning.
- `computer-use-macos-settings`: a warning when `extensions/pi-computer-use.json` lacks `browser_use: false` or `headless: true`, or when other settings can win. `/computer-use` shows the settings that count.
- `computer-use-macos-readiness`: the doctor starts no helper and checks no grants. Pi can ask for Accessibility and Screen Recording at startup in terminal UI and RPC modes.

An older package entry gives a warning to upgrade. On another platform, one warning replaces the checks.
