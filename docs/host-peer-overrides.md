# Host-provided peer overrides for Pi extension packages

Read this page when Pi shows this warning at the start:

```text
Warning: Extension package ".../package.json": Host-provided extension packages must be declared in
peerDependencies with a "*" range, not dependencies: typebox.
```

A package lists a module as its own that Pi supplies itself. Pi still loads the package, but the package can bring a second copy of the module. The kit has a script that corrects the list in the installed package.

With the versions that the kit pins now, no npm package of the kit needs it. So the warning means an older version, a package without a fixed version, or a package that you added yourself.

`<agent-dir>` is the folder of your Pi profile, for example `~/.pi/profiles/main`. A profile of the kit does not load files from `~/.pi/agent`. `<clone>` is the folder of the kit.

## Remove the warning

1. Read the name of the package in the path of the warning.
2. When it is `pi-hermes-memory`, `@juicesharp/rpiv-ask-user-question`, or `@zosmaai/pi-llm-wiki`, run the script for the profile that shows the warning:

   ```sh
   PI_CODING_AGENT_DIR=<agent-dir> node <clone>/scripts/patch_extension_peers.mjs
   ```

   It prints one line for each package that it corrects. It prints nothing when there is nothing to correct, also when the package is not installed.
3. For any other package, the script does nothing. Look for a newer version, and report the fault to its author. Do not add a name to the script yourself: that needs a review.
4. Start Pi again. The proof is a start without the warning.

An install or an update of such a package writes the old list again, and the warning comes back. Then run the script again, or [let Pi do it](#reapply-it-automatically-after-each-extension-update). An [upgrade of the profile](../UPDATE.md) always brings the pinned version of `@juicesharp/rpiv-ask-user-question`, and that of a module only when you select it. Name your AWS rows there too, or they go off.

## What the script does

It changes only `package.json` of the three packages above: it takes the module out of `dependencies`, and sets it to `"*"` in `peerDependencies`. It changes no code, no lockfile, and no other package, and does not remove a second copy that npm installed. It needs Node 18 or later and no network, and you can run it again at any time. Without the variable, it takes `~/.pi/agent`. A path as an argument names an npm folder directly: `node <clone>/scripts/patch_extension_peers.mjs /path/to/npm`.

A start of Pi installs a missing package of `settings.json` without this correction (seen with Pi 1.1.0). To avoid that, do [the steps for `pi install`](guides/pi-install-modules.md#before-you-run-a-line) before the first start of a profile. `pi update --extensions` does not install or change a package with an exact version.

## Reapply it automatically after each extension update

You need this only for a package that keeps the fault. The setting `npmCommand` of Pi names the command that installs packages. `scripts/pi_npm_wrapper.sh` runs the real command, and then the script when packages were installed, updated, or removed. It keeps the exit status of the command, and needs no root and no service.

1. Copy both files into the profile. The commands replace files of the same name there:

   ```sh
   mkdir -p <agent-dir>/local-overrides
   install -m 0644 <clone>/scripts/patch_extension_peers.mjs <agent-dir>/local-overrides/patch-extension-peers.mjs
   install -m 0755 <clone>/scripts/pi_npm_wrapper.sh <agent-dir>/local-overrides/pi-npm-wrapper.sh
   ```

2. Add this key to `<agent-dir>/settings.json`, with the absolute path of the wrapper. When you have an `npmCommand` already, put its parts after `"--"` in place of `"npm"`:

   ```json
   {
     "npmCommand": ["/ABSOLUTE/AGENT/DIR/local-overrides/pi-npm-wrapper.sh", "--", "npm"]
   }
   ```

An update of the kit does not change these copies. The wrapper covers only installs that Pi runs, not an `npm` command that you or another program runs in the folder. A `postinstall` script in `<agent-dir>/npm/package.json` does not help: npm runs it only for `npm install` without a package name.

### Alternative: a systemd path unit

On Linux with systemd, a path unit also covers the other `npm` commands. It needs root, and it was not tested. The service waits for npm, then runs the script:

```ini
# /etc/systemd/system/pi-extension-peers.service
[Unit]
Description=Reapply host-provided peer declarations to Pi extension manifests
[Service]
Type=oneshot
ExecStartPre=/bin/sleep 5
ExecStart=/usr/bin/node /ABSOLUTE/PATH/TO/patch-extension-peers.mjs /ABSOLUTE/AGENT/DIR/npm

# /etc/systemd/system/pi-extension-peers.path
[Unit]
Description=Watch the Pi extension npm tree for installs and updates
[Path]
PathChanged=/ABSOLUTE/AGENT/DIR/npm/package-lock.json
PathChanged=/ABSOLUTE/AGENT/DIR/npm/node_modules/.package-lock.json
Unit=pi-extension-peers.service
[Install]
WantedBy=multi-user.target
```

Write the two files with your paths, then run as root:

```sh
systemctl daemon-reload
systemctl enable --now pi-extension-peers.path
```

## Startup reminder

`extensions/peer-override-reminder.ts` is a Pi extension. When a package needs the correction, it shows one alert after the start of Pi, and names each package that the script does not cover. It changes nothing. Set up [the wrapper](#reapply-it-automatically-after-each-extension-update) first, because the reminder also warns each time when the wrapper or the copy of the script is missing. Then copy it into the profile:

```sh
mkdir -p <agent-dir>/extensions
install -m 0644 <clone>/extensions/peer-override-reminder.ts <agent-dir>/extensions/peer-override-reminder.ts
```

## What was checked

- The check is in Pi since version 0.99.0, and still in 1.12.0 (`dist/core/resource-loader.js`).
- These versions had the fault: `pi-hermes-memory` 0.9.9 and `@zosmaai/pi-llm-wiki` 0.12.4 (`@earendil-works/pi-tui`, the second also `typebox`), and `@juicesharp/rpiv-ask-user-question` 2.11.0 (`typebox`). The script keeps the three names, because a later version can have it again.
- The five npm packages in `config/manifest.json` do not have it, by their manifests.
- Not verified: the alert on the screen, and a start of Pi with all pinned packages.
- Pi points the imports of an extension to its own copy. An installed second copy counts only when a dependency loads it directly, so the risk is small.
