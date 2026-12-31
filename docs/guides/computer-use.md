# Computer use on Linux

The `computer-use` module gives Pi native tools and a skill for the desktop on Linux. The tools read the AT-SPI accessibility tree, the list of windows and controls that a desktop gives to other programs. They also take screenshots, list windows, and send clicks, keys and text to your desktop. For a Mac, see [computer use on a Mac](computer-use-macos.md).

Warning: screenshots and accessibility trees that a tool returns go into the conversation, and so to the model provider.

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- Linux on x64 or arm64. On another platform, `install.sh` stops before its first write, and npm refuses the package.
- A graphical session with the AT-SPI accessibility bridge, and [an input backend](#input-backends). The kit does not install these backends.
- Network access: the install downloads the program of the same version from GitHub and checks each file against its published `.sha256` file.

## Add computer-use

The module is agent-sh `computer-use-linux` 0.7.64, the npm package `@agent-sh/computer-use-linux`.

1. Do [add a module](modules.md#add-a-module) with `computer-use` in the `--with` list. The `computer-use` line of [the `pi install` page](pi-install-modules.md#before-you-run-a-line) does the same. Both use the exact version, so `pi update --extensions` does not move it. An `npm warn install-scripts` line that names `npm/install.js` is expected.
2. Type `/reload` in the Pi session. Pi loads the loader tool `computer_use_linux_tools`.
3. Run `/tenantext-doctor`. It reports the installed version against the kit pin, the binary, and the blockers and warnings of the doctor of the package. It changes no desktop setting.

   Or ask the agent to load and call the doctor tool: `computer_use_linux_tools({ tools: ["doctor"] })`, then `computer_use_linux_doctor({})`. The `readiness` block of the reply names each blocker.

The setup tools of the package can turn on AT-SPI and install a GNOME Shell extension. They change your desktop settings.

## Get a missing binary again

When the binary is missing, the extension looks for `COMPUTER_USE_LINUX_BIN`, then for `computer-use-linux` on `PATH`. To get the binary again:

1. Remove the package from the profile. The command is for the profile `main`. For another profile, change the launcher path as [after the install](../../POST_INSTALL.md#after-the-install) says.

   ```sh
   "$HOME/.local/bin/main" remove npm:@agent-sh/computer-use-linux
   ```
2. Do the `computer-use` line of [the `pi install` page](pi-install-modules.md#before-you-run-a-line) for the same profile.

## Input backends

These facts are from the README and the release notes of the package, not run.

- **Keys.** When `ydotool` is absent and the session bus answers that it has no RemoteDesktop portal, as on wlroots compositors such as Sway, labwc, river or cage, `wtype` sends `press_key` chords.
- **Pointer.** A coordinate pointer action on Wayland needs `/dev/uinput` or the RemoteDesktop portal.
- **Scroll.** Targeted scrolling sends movement and wheel events through the same uinput device, without `ydotool`. `ydotool` remains an untargeted-scroll route.

## Herdr panes

Each new Pi pane of a profile with the module has the desktop tools.
The Herdr skill removes them from the read roles: `spawn.py` starts a `researcher`, `scout` or `reviewer` pane without them. A `coordinator` or `worker` pane keeps them. The screen content of a desktop tool goes to the model provider. [Start an agent](../../packages/tenantext/skills/herdr/SPAWN.md) gives the options and the way to keep the tools for one task.

## Limits of the tools

These are upstream source facts, not desktop test results.

- **Snapshots.** Tree results include `snapshot_id`. Pass it with tree-based actions and `get_tree_page` to reject a replaced snapshot before input. Without it, indices refer to the latest tree. Full capture-space coordinates and direct AT-SPI identifiers do not use this check.
- **Batches.** The default tool `run_batch` runs up to 100 desktop tool calls in one call. It cannot call `run_shell` or `js`.
- **The `js` tool.** It runs JavaScript on the host as the user of the MCP server. It starts only with `COMPUTER_USE_LINUX_ENABLE_REPL=1` or `COMPUTER_USE_LINUX_REPL_ONLY=1`, on stdio only, and the kit sets neither.
- **Text by paste.** `type_text` has the option `paste_fallback` on GNOME Wayland, off by default. A clipboard paste confirms dispatch, not the contents of the field.

Warning: `mcp --listen` exposes desktop tools over plain HTTP. The kit does not enable it: the Pi extension starts stdio MCP, not HTTP.

The HTTP listener requires a bearer token, checks `Host`, rejects `Origin`, and refuses shell-enabled mode. It needs TLS before it crosses a trust boundary.

## Remove computer-use

Run the `remove` line of [Get a missing binary again](#get-a-missing-binary-again) with the launcher of your profile.

Not verified: a tool on a desktop. The qualification of the kit installs the pinned version without its install script and loads the extension and the skill in a profile. To move the version, the maintainer follows [the computer-use version](move-versions.md#the-computer-use-version).
