# Maintenance of the memory modules

This page is for the maintainer of the kit. To choose or set up a memory, read [Choose a memory](../memory-modules.md).

## Refresh the vendored copy

This step is manual: `install.sh --upgrade` and [the kit update pipeline](../pi-update.md) do not change `packages/openviking-pi`.

The fork's `sync.mjs` also writes files for other plugins. Keep both trees in the archive. `<openviking checkout>` is a clone of the OpenViking repository and `<commit>` is the reviewed commit:

```sh
work="$(mktemp -d)"
git -C '<openviking checkout>' archive '<commit>' examples agent-plugins | tar -x -C "$work"
(cd "$work" && node examples/memory-plugin-shared/sync.mjs)
```

Then:

1. Copy `examples/pi-coding-agent-extension/` over `packages/openviking-pi/` without `node_modules/`. Remove obsolete fork files. Include all of `shared/`, including `flow/`, and all of `skills/`. Pi imports those files in place.
2. Copy `examples/LICENSE` to `packages/openviking-pi/LICENSE`.
3. Copy `examples/memory-plugin-shared/{test-home.mjs,testing/temp-home.mjs}` under `tests/` with the same relative paths. Point the imported tests at `./testing/temp-home.mjs`.
4. Keep the `README.md` and the folder `docs/` of the kit. Restore the changes that [the maintenance page](../../packages/openviking-pi/docs/maintenance.md#what-the-kit-changed) lists, and the change notice in each listed file that allows comments. Keep the exact client pin and lock file, the tool filter, the archive default, user-only recall and their test coverage:

   - **The skills.** Reapply the stop rule in `skills/ov-experience-memory/SKILL.md` and the text on the tools of a kit pane in the three other skills that the page names. In `skills/ov-memory-doctor/SKILL.md`, also restore the options of the first run and the paragraph on an install by the kit.
   - **`shared/doctor-core.mjs`, the HTTP 403 check.** Use `String(msg).toLowerCase().includes("root")` for the check of the file listing. The fork's regular expression matches a local path on the public reader's deny list.
   - **`shared/doctor-core.mjs`, the files.** Keep the same file descriptor for metadata and content in `inspectJsonFile` and `readStateFiles`. Close it in `finally`. Keep missing files distinct from unreadable files. Use the descriptor's modification time when state has no timestamp.
   - **The `--json` report.** Keep `resolved.credentialPresent` and `resolved.credentialFormat` instead of `resolved.apiKey` and `resolved.apiKeyFormat`. Keep key fragments out of the configuration, connection and environment findings too. Keep the text report unchanged. Restore the marker check in `tests/doctor.test.mjs`.
   - **The MCP tool-call timeout.** Keep `mcpToolCallTimeoutMs` and its environment name in `shared/config-schema.mjs`, its type in `config.ts`, and its runtime and declaration in `shared/mcp-proxy-config.mjs` and `shared/mcp-proxy-config.d.mts`. Pass it to `lib/mcp-bridge.mjs`, which uses a 60-second default. The user can set `plugin.pi.mcpToolCallTimeoutMs` or `OPENVIKING_MCP_TOOL_CALL_TIMEOUT_MS`. Keep the timeout tests.
   - **`shared/setup-wizard.mjs`.** Restore the private backup and atomic replacement. Keep the check for concurrent edits and its test in `tests/config.test.mjs`.
   - **`shared/workspace-config.mjs`.** Check that the resolved workspace path still names the open file. Limit the read through that same file descriptor.
5. Update [the source](../../packages/openviking-pi/docs/maintenance.md#the-source) on that page from the fork tag, `scripts/upstream-base` and `package.json`. Replace fork account links with paths in the fork. Keep the kit links, licence scope and the short section on the fork. Compare the settings in [the OpenViking facts](memory-reference.md#openviking) with `shared/config-schema.mjs`. Review the exact lines in `scripts/publish_check.py` (`PATTERN_ALLOW`) against the new source.
6. Run `npm ci --ignore-scripts` in the package directory of each clone. See [the package tests](../packages.md#install-step-and-tests) for the Pi dependencies.

## Why OpenViking loads from one file

The `pi install` line declares `<clone>/packages/openviking-pi/index.ts` as a local-file source in `packages` of `settings.json`. Pi resolves a file source directly as one extension, without directory resource discovery or filters. The package stays at its kit path, so `npm ci` installs its dependencies beside the extension.

`DefaultPackageManager.resolve()` in Pi 1.1.0 gave these results with isolated profiles:

| Form | Result | Choice |
| --- | --- | --- |
| Package directory `<clone>/packages/openviking-pi` | No extension. The package has neither a `pi` manifest nor an `extensions/` directory. | Rejected. Filters only narrow discovered resources. |
| Top-level `settings.json` `extensions` with the kit `index.ts` path | One enabled kit `index.ts`. | Rejected. It shares the top-level `extensions` list with built-in extension switches such as `-builtin:mcp`. |
| `<agentDir>/extensions/openviking.ts` linked to the kit `index.ts` | One enabled `extensions/openviking.ts`. | Rejected. It needs a link. |
| `packages` entry whose `source` is the kit `index.ts` file | One enabled kit `index.ts`. | Selected. `pi install` writes it, and the dependency location stays. |

A manifest in the vendored package would break byte equality with the fork.
The extension still adds its bundled skills through `resources_discover` at run time.

## Peers of the npm packages

`pi-hermes-memory` 0.10.0 and `@zosmaai/pi-llm-wiki` 0.12.5 and 0.13.1 list `@earendil-works/pi-tui` under `peerDependencies`, and the override script makes no change (observed). Earlier versions listed it under `dependencies`. After a `pi install` line, run `scripts/patch_extension_peers.mjs`, as in [the modules with pi install](pi-install-modules.md); see [host peer overrides](../host-peer-overrides.md).

The Hermes pin does not freeze its dependency ranges.

## Tests

The offline tests of `packages/openviking-pi` and `packages/agentcore-pi` run in the package folders; see [the in-tree packages](../packages.md). `scripts/pi_update.py qualify` runs the OpenViking tests and a resolver and factory-load check with the Pi of the qualification.

The offline Python suite does not run the vendored package tests. The qualifier uses `runtime.piVersion` in `config/manifest.json`. With its dependencies, the package tests pass, including offline SDK lifecycle tests. Its network-blocked resolver and factory-load check confirms registration without a live session.

The wiki facts come from start runs of 0.12.5 with Pi 1.1.0 and of 0.13.1 with Pi 1.9.1, with no provider key, and from tool runs with a stub model. Not verified for the wiki: a start in interactive mode, a tool run from a Pi profile, and a vault that two operating system accounts share.

Not verified:

- For `openviking`: a profile start against a live server, automatic capture and the effect of `captureToolResults` on storage.
- For `hermes`: any Pi start with the package in a profile, the `direct` or `subprocess` review against a fixture provider, upgrades of an existing store, and platforms other than Linux x64.
- The published `dependencies` of the two npm packages before peer overrides, and the peer override on a fresh install.
