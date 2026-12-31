# Leave the old MCP adapter

Earlier versions of the kit used the package `pi-mcp-adapter` to connect Pi to servers of the Model Context Protocol (MCP). Pi now has its own MCP client. Every upgrade of a profile switches it from the adapter to that client.

`<profile>` is the folder of your Pi profile. Run the commands in the clone of the kit. The examples use the profile `codemode`.

## Review the servers first

**Before every upgrade of a profile that still has the adapter, review its servers**, whatever `--with` names. The profile has the adapter when its `settings.json` names `pi-mcp-adapter`, or when it has `mcp-adapter.json` and no `mcp.json`.

Warning: If `mcp-adapter.json` is missing, the upgrade still removes the adapter. It cannot convert servers from other files.

Warning: The switch leaves two kinds of unsafe server enabled, and Pi connects to them at the next session start. A stdio server with `inheritEnv: false` then gets the environment of Pi, with its secrets. A value in `env` or `headers` that starts with `!!` runs as a shell command.

1. In the clone, print the plan for the profile that you will upgrade, with its name in place of `codemode`. This changes nothing:

   ```sh
   python3 scripts/mcp_to_native.py --profile "$HOME/.pi/profiles/codemode" --dry-run
   ```

2. For each line `dropped inheritEnv false` or `a leading !! runs a shell command in Pi`, repair the server in `mcp-adapter.json`, or set `"disabled": true` there. Then print the plan again: a disabled server shows `enabled: false`. For the other lines, see [the printed lines](mcp-adapter-reference.md#the-printed-lines).
3. Go back to the step that sent you here: it runs the upgrade. Only to switch without an upgrade, run this for the same profile:

   ```sh
   python3 scripts/mcp_to_native.py --profile "$HOME/.pi/profiles/codemode"
   ```

The upgrade checks the conversion before approval. A refusal stops it without a change of the profile; see [when the script refuses](mcp-adapter-reference.md#when-the-script-refuses).

## After the switch

1. Check the servers with the `mcp list` command of [MCP with codemode](mcp-codemode.md#check-the-servers).
2. To turn on a server with `"enabled": false`, first repair it in `<profile>/mcp.json`: after the switch, Pi reads only that file. Then set `"enabled": true` there, or enable it in `/mcp` in a Pi session. After a hand edit, the tool refuses a second switch of the profile.

## When the switch stops in the middle

The switch writes `mcp.json`, then `kit-aws.json`, then `settings.json`. When it stops between these writes, the adapter stays selected beside the new `mcp.json`. Run the same `--profile` command again, or [the restore](#go-back-to-the-adapter): each one repairs the profile. A temporary file `.<name>.mcp-native-<number>` can stay in the profile folder; move it aside.

## Go back to the adapter

The restore returns the state of the moment of the backup. Before you run it:

- A later change, for example a module that you installed after the switch, is not in the restored files. The tool keeps each current file that differs from its saved copy in the backup folder as `after-<name>` (mode 0600) before it puts the saved copy back, so nothing is lost. Copy a later change back from there by hand.
- The restore does not reinstall the adapter. The next upgrade converts the profile again, so follow [Review the servers first](#review-the-servers-first) before it.

Run it in the clone, with the backup folder that the switch printed:

```sh
python3 scripts/mcp_to_native.py --restore "$HOME/.pi/profiles/codemode/backups/mcp-native-<UTC time>"
```

It puts back each saved file with its old bytes and mode: the adapter file, the settings with the adapter package and `-builtin:mcp`, `mcp-onboarding.json` and `kit-aws.json`. A file that was `absent`, for example the new `mcp.json`, moves into the backup folder as `after-mcp.json`; the tool deletes no file. The adapter then does not import it.

The tool refuses, and changes no file, when an `after-<name>` file exists already. It also refuses a folder that it restored before, or a saved file whose SHA-256 differs from `backup.json`.

## Copy the servers only

This command copies the servers of one adapter file, here of `main`, into a new file, here of `codemode`, with no backup and no settings change. It refuses a target that exists. Close Pi in the target profile, and review the printed lines as for the switch before you start it again:

```sh
python3 scripts/mcp_to_native.py --from "$HOME/.pi/profiles/main/mcp-adapter.json" --to "$HOME/.pi/profiles/codemode/mcp.json"
```
