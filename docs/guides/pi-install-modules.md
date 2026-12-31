# Add a module with `pi install`

Use these steps for `openviking` and `agentcore`, which `install.sh` does not offer. `hermes`, `wiki` and `computer-use` have a line here too, but `install.sh --with` does the same for them.

- `openviking` sends session content to an OpenViking server that you set up, and recalls it. See [OpenViking](memory-openviking.md).
- `agentcore` recalls and proposes memories in AWS AgentCore Memory. It needs the AWS resources of the owner.

The commands use the profile `main` and the clone `~/tenant-pi`. `<clone>` is the folder of the kit repository, and `<profile>` is the folder of your Pi profile.

## Before you run a line

1. The profile must exist: for a new one, first do [the install](../../INSTALL.md#run-installsh). Check which profile the line changes. The lines call the launcher of `main`, so they change only `main`. Do not use plain `pi` in its place: it is the launcher of the default profile, and a kit launcher overrides an inherited `PI_CODING_AGENT_DIR`.
   - For another profile with a launcher, use `~/.local/bin/<name> install <spec>`.
   - For a profile of `--shell none`, name its folder in `PI_CODING_AGENT_DIR`, and use the absolute path of the Pi program itself in place of the launcher path.
2. Prepare the module:
   - `hermes`, `wiki` and `computer-use`: read [hermes](memory-hermes.md), [wiki](memory-wiki.md) or [computer-use](computer-use.md). Run the `computer-use-linux` line on Linux only.
   - `openviking`: run `npm ci --ignore-scripts` in `<clone>/packages/openviking-pi`.
   - `agentcore`: run `npm ci --ignore-scripts` in `<clone>/packages/agentcore-memory-core`.

## Install the module

First do [the two steps above](#before-you-run-a-line). They choose the profile and prepare the module.

Warning: do not run `npm audit fix` in the profile. It changes the installed packages, and it can undo the correction of step 2.

1. Run only the lines of the modules that you want:

   ```sh
   "$HOME/.local/bin/main" install npm:pi-hermes-memory@0.11.0
   "$HOME/.local/bin/main" install npm:@zosmaai/pi-llm-wiki@0.13.1
   "$HOME/.local/bin/main" install npm:@agent-sh/computer-use-linux@0.7.64
   "$HOME/.local/bin/main" install "$HOME/tenant-pi/packages/openviking-pi/index.ts"
   "$HOME/.local/bin/main" install "$HOME/tenant-pi/packages/agentcore-pi/index.ts"
   ```

   The `wiki` line prints an `npm warn install-scripts` line. That is expected.

2. After an `npm:` line, correct the host-provided peers: modules that Pi supplies itself and that the package lists as its own. Name the folder of the same profile:

   ```sh
   PI_CODING_AGENT_DIR="$HOME/.pi/profiles/main" node "$HOME/tenant-pi/scripts/patch_extension_peers.mjs"
   ```

   The script prints one line for each manifest that it corrects, and nothing when no manifest needs a correction. See [host peer overrides](../host-peer-overrides.md).

3. For `openviking`, do step 2 of [add openviking](memory-openviking.md#add-openviking) before you start Pi. It shows which server gets your text.

4. For `agentcore`, start Pi only with steps 1 and 3 of [start and setup](memory-agentcore.md#start-and-setup). Its warning says what goes to AWS.

Keep the clone and the profile in their places. Observed with Pi 1.3.0: `pi install` of a local path writes the path relative to `<profile>` into `settings.json`.

## What the lines install

- Each `npm:` line has the exact version that the kit reviewed, the `source.spec` of the module in `config/manifest.json`. `install.sh` installs the same version. The question extension of the core install has an exact version too. `pi update --extensions` does not move an exact version. See [the module versions](move-versions.md#the-module-versions).
- A `pi install` line loads each resource that the package declares.
- Observed with Pi 1.9.1: `pi install` runs npm with `--no-audit` and prints no audit summary.
