# Start agents with the secrets of a project

When this computer has `credsync`, each start of an agent by the kit goes through it. `credsync` then does two things:

- It adds the secrets that the owner approved for the repository.
- It writes one line about the start into its record: the repository, the program, and the names of the secrets, never a value. `credsync log` shows the record.

`credsync` and the store tool `fnox` are optional command-line tools. This kit does not ship or install them. On a computer where `credsync` was never set up, a start prints nothing and works as without this part.

Warning: `credsync` provides no secret isolation. The agent, and each program that it starts, can read each approved secret. The session also still holds every secret of the shell that starts it, including the provider credentials of the wrapper. An installed login file stays readable for an agent program that runs as the same user.

## Give a project its secrets

You need `credsync`, set up on this computer, and `fnox`. The kit has no steps for their setup.

1. Create `.credsync.json` in the main folder of the repository. A portable copy of the kit has none. This example names one secret, the store that holds it, and a host:

   ```json
   {
     "secrets": {
       "GITEA_TOKEN": {"store": "bw", "hosts": ["forgejo.example.test"]}
     }
   }
   ```

   Replace the name, the store, and the example host with your own. In these starts, `hosts` limits nothing: the program gets the value itself. Do not write a secret value into the file.
2. Review the file. Then approve it yourself with `credsync allow`, in the main folder and in your own terminal. It needs root, shows the list, and asks you to type the line that it prints, `allow` with a checksum. The approval gives the listed secrets to each later start in this repository. [The command rules of the kit](core-components.md) deny this command to an agent.
3. Start the agent in the repository with [a command that uses `credsync`](#which-commands-use-it).
4. Run `credsync log`. The line of the start holds the names of the secrets.

After a change of the key list, review and approve the file again. When `credsync` can add no secrets, it prints one line, and the session starts without them.

## Which commands use it

- **Pi:** the launcher of each profile, such as `tenant-pi`, and `pi` and `pi-core`. `install.sh` writes them. A launcher that an older kit version than that of 30 December 2026 wrote uses `credsync` only in a folder with `.credsync.json`, until the next upgrade of its profile.
- **Herdr:** each agent that the scripts of the `herdr` skill start, in herdr-core and in Herdr 1. In Herdr 1, a new pane needs a POSIX shell. In another shell, such as fish, the agent starts without `credsync`.

For a start without the kit, the kit adds no secrets and records no line. The program still gets the variables of the shell. Such a start is `pi`, when the name leads to the program itself and not to a launcher of the kit.

A model call without tools, as Travelr makes it, is no start of an agent. The kit does not send it through `credsync`. Such a call leaves a line only when its `pi` is a launcher of the kit.

## What a launcher does

All launchers use one script, `packages/tenantext/skills/herdr/scripts/credsync-launch.sh`. No launcher decides by itself whether a start needs it.

1. When `credsync` is not on `PATH`, the session starts unchanged. A notice shows only when the folder `~/.config/tenant-credsync` exists (`$XDG_CONFIG_HOME/tenant-credsync` when that variable is set). The setup of `credsync` makes this folder, and it stays when the program goes.
2. It runs `credsync check`, which only reads. When that gives no answer, one notice shows and the session starts unchanged.
3. It runs `credsync run --fallback --keep-ambient --`. `credsync` finds the repository itself, also from a subfolder and from a worktree. A start without an approval gets its line too.
   - Before it reads a store, it prints a progress line. It limits the whole read to 30 seconds.
   - When it can add no secrets, it prints one line, and the session starts unchanged. The causes are: no approval of the project file, no `fnox`, or no answer of a store.
   - In a repository with no `.credsync.json` and no approval, it prints nothing, and the session starts unchanged.
   - One exception: when the key list of a repository changed after its approval, the session does not keep the project keys that the shell hook of `credsync` loaded for the older list.
   - The exit of the session never triggers a second start.

With `--keep-ambient`, the session keeps the whole environment, so model, MCP, and memory credentials stay available. `credsync` adds only the secrets that the owner approved. They replace variables with the same names. The mode needs no `CREDSYNC_PASS` list and does not change approval checks and store reads. A later release can drop `--keep-ambient` from this one script, for all launchers. A plain `credsync run` keeps its own limits and filtered environment.

One start gives one line, also when one launcher runs another one. An agent that starts another agent makes a second start. `--help`, `-h`, `--version`, `-v`, and `--list-models` as the first argument are no start. Such a call gets no line, and `credsync` adds no secrets to it. What the shell already holds stays.

## Use credsync only in folders with a project file

In kit versions before 30 December 2026, only a start in a folder that holds `.credsync.json` used `credsync`. To go back to that rule on one computer, add this key to [the machine file](../../packages/tenantext/skills/herdr/SPAWN.md#2a-resources-tools-and-skills-with-their-locations) `~/.config/herdr-skill/resources.json`:

```json
{
  "launch": {
    "credsync_every_start": false
  }
}
```

When the file already exists, add the key to what is there. Keep the key and its value on one line. The next start of an agent follows it. Remove the key to record each start again.
