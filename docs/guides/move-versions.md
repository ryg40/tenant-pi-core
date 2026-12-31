# Move a version of the kit

These steps are for the maintainer of the kit or of a fork. They move the tested version of Pi, of an npm module, of the AWS rows or of computer-use. A user who only updates the kit follows [UPDATE.md](../../UPDATE.md): the upgrade installs the versions that the kit names.

Each version has one home, `config/manifest.json`. The pin is the exact version there.

## The Pi version

The tested Pi version is `runtime.piVersion` in `config/manifest.json`. `runtime.piAcceptedRange` beside it is the range of an installed Pi that the checks accept.

To move to a new Pi version, for example `1.4.0`:

1. Move the pin from the repository root. The command changes only `config/manifest.json`.

   ```sh
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/pi_update.py pin --version 1.4.0
   ```

2. Qualify the version in an isolated work directory with a short path. The JSON has `passed: true` when each step passed. See [Pi update checks](../pi-update.md) for the range rule and the report.

   ```sh
   Q=$(mktemp -d /tmp/qpin.XXXXXX)
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/pi_update.py qualify --version 1.4.0 --workdir "$Q/run" > "$Q/qualify.json"
   ```

3. Install that Pi version, then run the checks. `git diff --stat` shows the one changed file.
4. Commit the file.

## The module versions

Each npm module of the kit has an exact version in `source.spec` of `config/manifest.json`: `hermes`, `wiki`, `questions`, `computer-use` and `computer-use-macos`. `pi update --extensions` does not move an exact `npm:` spec.

**When a kit update moves a version**, the upgrade of [Refresh installed copies](../../UPDATE.md#refresh-installed-copies) installs it. You run nothing here. The installer uses the manifest versions for the selected npm modules and `questions`. The npm install replaces an older range in the profile, even one major version behind.

### Move an npm module

1. Review the new version.
2. Change its `source.spec` in `config/manifest.json`.
3. Change each line of the documentation that names the old version.

`computer-use` has [its own steps](#the-computer-use-version).

### Move the AWS rows

The six rows (`aws-core`, `aws-agents`, `aws-data-analytics`, `aws-agents-for-devsecops`, `aws-startup-advisor` and `aws-emulator`) have the same `git` source: one URL and one full commit in `source.commit`.

1. Read the upstream diff from the old commit: the skill lists, the hooks, the MCP entries and the proxy version.
2. Set the new commit in the six rows.
3. Change each known gap in the manifest and each line of the documentation that names the old commit or the old proxy version.
4. Upgrade a profile. First check [the conditions of an upgrade](optional-modules.md#before-an-upgrade). Name each row that you want to keep, because the upgrade turns off the others. Then `install.sh --upgrade <name> --with <the AWS rows>` checks out the new commit in the AWS clone.

See [Agent Toolkit for AWS](aws-agent-toolkit.md#turn-a-row-off-or-move-the-pin).

## The computer-use version

`/tenantext-doctor` reports the installed version of a profile against the kit pin. `pi update --extensions` skips a pinned npm version (from a source reading of the Pi package manager).

After a kit update, the upgrade of [Refresh installed copies](../../UPDATE.md#refresh-installed-copies) did step 2 already, when you selected `computer-use`. Steps 1 and 2 are for the maintainer who moves the version.

Warning: `install.sh --upgrade` turns off kit AWS rows that `--with` leaves out. Name the rows that you want to keep.

1. Move the version in the kit:
   1. Change `source.spec` of `computer-use` in `config/manifest.json` to the new exact version.
   2. Change each known gap in the manifest and each line of the documentation that names the old version.
   3. Run the qualification of the kit pin, as in step 2 of [the Pi version](#the-pi-version). Its `profile-load` step installs the new version and loads its extension and skill.
2. Update each Pi profile. Before each run, check [the conditions of an upgrade](optional-modules.md#before-an-upgrade).
   1. Run `install.sh --upgrade <name> --with computer-use`. It uses the version of the manifest. The `computer-use` line of [the `pi install` page](pi-install-modules.md#before-you-run-a-line) with the new version does the same. Pi replaces the old line of the profile settings, because the package name is the same. The postinstall script downloads the program of the new version.
   2. Type `/reload` in Pi.

### The macOS package

Review the npm archive, including the helper, settings and tool names. Update the manifest, the Herdr read-role exclusions and the documentation together. The `profile-load` check loads this extension only on macOS, without a session.
