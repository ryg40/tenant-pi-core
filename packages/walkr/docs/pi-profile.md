# Set up Walkr for a Pi profile

This gives one Pi profile the commands `/walkr`, `/walkr-compare`, `/walkr-feedback`, `/walkr-wayfinder` and `/walkr-grill-me`.

## With the kit

Follow `docs/guides/walkr.md` in the clone of the kit, section "Add walkr": run `install.sh` of the kit with `walkr` in the `--with` list. It links the commands, installs the skills and writes the prompts into the profile. You need nothing else on this page.

## With a call of your own

Use this only when you cannot use `install.sh` of the kit. It makes no command links. It writes the skills for your whole user, to `~/.codex` and `~/.agents`, and the prompts to the profile.

1. Go to the folder of Walkr, `packages/walkr` in the clone of the kit. Keep the clone in its place, because each skill holds its path.
2. Check what the call would do. Put the absolute path of your Pi profile in `piAgentDir`:

   ```sh
   node --input-type=module <<'JS'
   import os from 'node:os';
   import { installSkills } from './src/setup.js';
   console.log(installSkills(process.cwd(), {
     global: true,
     home: os.homedir(),
     piAgentDir: '/absolute/path/to/pi-profile',
     dryRun: true,
   }).join('\n'));
   JS
   ```

   `dryRun: true` runs every check, prints each action and writes nothing. A [conflict](modes.md#conflicts-and-updates) stops it with the path of the file.
3. Run the same call with `dryRun: false`.
4. Start a new Pi session with this profile, and type `/walkr`.

To remove such a setup, see [Other installs](../INSTALL.md#other-installs).
