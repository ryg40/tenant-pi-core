# The memory viewer

The `memory` module is a read-only web page for the memories of several agent memory systems: OpenViking, OpenKnowledge (okknow), llm-wiki, hermes-memory and AgentCore memory. It is the section `/memory/` of servr, the local server of the [`servr` module](servr.md). [Add a source](../../packages/memory/docs/add-a-source.md) has the settings file and the page of each memory system.

Warning: with a settings file, the page shows private memory. It is behind the login of the local server, and on Linux the Memory pass also accepts only a client socket that belongs to your user.

The viewer sends no memory to another computer. But your search text goes to the server of each source that you search, which can be another computer. The viewer changes no memory, with one exception: the review of an AgentCore source with a `review` setting moves one proposed record. See [the privacy guide](privacy-memory.md#memory).

## Add the memory viewer

You need the `servr` module, Node 24 or later, and `npm` with network access when a dependency is missing.

Do [add a module](modules.md#add-a-module) with both names in the `--with` list: `servr,memory`. The installer checks that Node can load the two dependencies of the package, the AWS SDK of the AgentCore source. When one is missing, it runs `npm ci --ignore-scripts --omit=dev` in the package and checks again. It links no command, writes no skill and changes no profile.

## Use the memory viewer

1. To see your own memory, do steps 1 to 4 of [Add a source](../../packages/memory/docs/add-a-source.md#add-a-source). They make the settings file, which the installer does not write. Without it, the viewer shows synthetic sample data and says so on the page.
2. Before the first start of servr, choose the store of its login key: `servr setup --key-store keychain|bitwarden|vault|file`; see [the login](servr-reference.md#the-login-of-servr).
3. As a user service, servr needs [other commands](../../packages/servr/docs/user-service.md#stop-and-restart-the-service) in steps 3 and 4. When servr runs already, run `servr off --keep-walkr`: a running server keeps the old settings. A plain `servr off` also stops the live Walkr server.
4. Run `servr start`. It also starts the viewer as a child process of the local server, on `127.0.0.1` with a free port. `servr off` stops it.
5. Open the section `/memory/`. When Node 24 or the dependencies are absent, the local server still starts, and the page says in one sentence what is missing.

The viewer has no sign-in of its own: it answers only its parent server; see [how the module runs](../../packages/memory/README.md#how-the-module-runs).

## Remove the memory viewer

The viewer serves every profile, so remove it only when no profile needs it.

1. Run `servr off --keep-walkr`.
2. Delete `memory-sources.json` in `$XDG_CONFIG_HOME/tenant-servr/`, or without this variable in `~/.config/tenant-servr/`. After a later `servr start`, `/memory/` shows sample data only.
3. To show no data at all, also delete `<clone>/packages/memory/node_modules`, where `<clone>` is the folder of the kit repository. The page then names the missing dependencies.

The memory systems do not change.

Not verified: a read of a live source through the settings file in the kit, the page in the web view of Sheprd, and macOS.
