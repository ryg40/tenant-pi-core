# Computer use on a Mac

The module `computer-use-macos` gives Pi eleven tools for the desktop and a browser on a Mac. It pins `@injaneity/pi-computer-use@0.5.1` (MIT): one Pi extension, no skill, and a Swift helper app.

Warning: Screenshots, interface text, typed text and browser results can reach the model provider.

Warning: The extension registers all eleven tools without per-action confirmation. Browser tools can open pages and run JavaScript.

`<profile>` is the folder of your Pi profile.

## What you need

- macOS 14 or later on Apple silicon or Intel. The kit refuses this module on Linux.
- Your decision: the name in `--with` approves desktop control. `--with all` does not select this module. Interactive selection asks first.

## Add computer-use-macos

Before you start:

- Check each project where you start Pi for `.pi/computer-use.json`, and your shell for the variables in [the settings](#the-settings). Both override the settings of the profile.
- Check `PI_COMPUTER_USE_HELPER_APP_PATH`.

  Warning: Setup can replace the entire helper app `pi-computer-use.app` at its destination, at the installation or at a start of Pi.
- For observation only, use the command of [Start Pi for observation only](#start-pi-for-observation-only) at step 2 and at each later start.
- If the profile has the old package `@amaster.ai/pi-computer-use`, do [replace the macOS desktop package](one-time-update-steps.md#2026-12-20-replace-the-macos-desktop-package) in place of step 1, but not its last step, the start of Pi. Then go on here with step 2.

Steps:

1. Run `install.sh` in zsh. Do not use `pi install` for this module: it keeps the previous desktop package and skips the more restrictive settings of the kit. For another profile, replace `main` in the command.
   - For a new profile `main`:

     ```zsh
     ./install.sh --new main --shell zsh --with computer-use-macos --yes
     ```

   - For the existing profile `main`, first check [the conditions of an upgrade](optional-modules.md#before-an-upgrade).

     Warning: the upgrade turns off each AWS row that you leave out of `--with`. Name the rows that you want to keep.

     ```zsh
     ./install.sh --upgrade main --shell zsh --with computer-use-macos
     ```

   The installer starts no helper and asks for no grant.
2. Start Pi in a graphical session when you are ready for the permission prompts.
3. Check the app identity before you grant Accessibility and Screen Recording in System Settings under Privacy & Security. The intended app is `pi-computer-use.app` (`com.injaneity.pi-computer-use`), not your terminal.
4. Choose Recheck after you change the grants. This restarts the helper.
5. Type `/computer-use` to check the effective settings and their sources.
6. Run `/tenantext-doctor` to check the package version, helper file and profile settings. The doctor itself never starts the helper or checks grants.

## Start Pi for observation only

Neither `browser_use` nor `headless` disables a tool. For observation only with this extension, exclude `act_ui` and the three browser tools when you start Pi. Excluding tools does not stop the startup check or restrict other Pi tools. Keep all exclusions in one list: a later `--exclude-tools` replaces the earlier list. The command is for the profile `main`. For another profile, change the launcher path as [after the install](../../POST_INSTALL.md#after-the-install) says.

```sh
"$HOME/.local/bin/main" --exclude-tools act_ui,launch_browser,navigate_browser,evaluate_browser
```

## Helper and grants

The npm `postinstall` script installs and registers a prebuilt, signed `pi-computer-use.app`. A normal install does not compile or start the helper and requests no macOS grant.

- **Place.** The default is `~/Applications/pi-computer-use.app`. Setup reuses an existing `/Applications/pi-computer-use.app` if it can write to `/Applications`. `PI_COMPUTER_USE_HELPER_APP_PATH` overrides both paths. The installer accepts only an absolute path ending in `pi-computer-use.app`.
- **Signature.** Setup checks a changed bundle with `codesign` before copying it. The bundled certificate is self-signed. A setup failure can leave npm reporting success.
- **Start.** The extension checks the helper at startup and after `/reload` in Pi's terminal interface and remote procedure call (RPC) mode. An RPC client can start Pi without a terminal. In both modes, the extension can retry setup, start the helper and request grants **before the first tool call**. Print and JSON modes skip the startup check. In every mode, tool calls check readiness and can retry setup or start the helper.
- **End.** The helper uses a local socket. It can continue running after Pi exits. A removal of the module leaves the app and its grants in place. The helper app and its grants serve every profile of the Mac.

## The settings

The installer sets missing or invalid `browser_use` and `headless` values in `<profile>/extensions/pi-computer-use.json`. It keeps valid values and uses the nested `computer_use` object if present. It backs up the file before changing it.

```json
{
  "browser_use": false,
  "headless": true
}
```

- `browser_use: false` limits access to known native browser windows. It does not disable the managed browser tools.
- `headless: true` blocks retries in the foreground and hides the helper's cursor overlay. The helper can still send key presses and mouse clicks directly to the target app. It still checks the grants.
- Upstream defaults are `browser_use: true`, `headless: false`, `cursor_overlay: true` and `managed_browser: "chrome"`. The other browser choice is `"helium"`.
- The project file `.pi/computer-use.json` overrides the profile. The environment variables `PI_COMPUTER_USE_BROWSER_USE`, `PI_COMPUTER_USE_HEADLESS`, `PI_COMPUTER_USE_CURSOR_OVERLAY` and `PI_COMPUTER_USE_MANAGED_BROWSER` override both. The extension can ignore an invalid file and use upstream defaults.

## The tools

| Purpose | Tools |
| --- | --- |
| Find windows and inspect controls | `find_roots`, `observe_ui`, `search_ui`, `expand_ui`, `inspect_ui` |
| Read text, act and wait | `read_text`, `act_ui`, `wait_for` |
| Control a browser | `launch_browser`, `navigate_browser`, `evaluate_browser` |

[The Herdr skill](computer-use.md#herdr-panes) excludes all eleven tool names from read roles on macOS. This does not disable the session startup hook.

## Network access

- If the prebuilt files are missing, setup can fetch checksums and an app archive from GitHub. A local signing fallback can add a certificate to the login Keychain.
- Browser control uses local HTTP and WebSockets through the Chrome DevTools Protocol. `launch_browser` starts a browser with a temporary profile. `PI_COMPUTER_USE_CDP_PORT` can connect Pi to an existing browser. Browser requests can reach the network.
- No telemetry sender was found in the reviewed setup, extension or Swift source. Not verified: runtime network traffic or whether the binary matches that source.

## Remove computer-use-macos

Run `remove npm:@injaneity/pi-computer-use` through the launcher of the profile, as in [add or remove an optional module](../../POST_INSTALL.md#add-or-remove-an-optional-module). The app and its grants stay.

## What was checked

- Checked on a Mac with version 0.5.1: the installation, a valid self-signed signature (`codesign --verify`) and the loading of the extension with its eleven tools in Pi. `spctl` rejects the self-signed app.
- Not verified on a Mac: a start of the helper, grants, input, screenshots, display scope and desktop control over SSH.
