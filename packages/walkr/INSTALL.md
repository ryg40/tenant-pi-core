# Install Walkr

This page installs Walkr by itself, from a clone of this repository.

- For a profile of the tenant-pi kit, use `install.sh --with walkr` of the kit instead. It links the commands and installs the skills for you. See `docs/guides/walkr.md` in the clone of the kit.
- The [question list](skills/walkr-install/SKILL.md) is for an agent that installs Walkr for a user.
- The [README](README.md) explains the two modes, and names the retired modes and the last release with their code.

Words used below:

- `<clone>`: the directory of Walkr. In a clone of the tenant-pi kit, it is `<kit clone>/packages/walkr`. In a clone that holds only Walkr, it is the clone itself.
- `<bin>`: the directory for the command links. The default is `~/.local/bin`.

## Prerequisites

- Node.js 20.19.0 or newer. The `engines` field of `package.json` holds the minimum.
- Node.js 24 and npm, only for `walkr build`: the build of the optional app page. The server does not need them. Without them the install goes on and the classic page stays.
- Git, any current version.
- A browser on the same computer.
- Linux or macOS. Windows is not supported.

Check the version:

```sh
node --version
```

## Clone

1. Clone the repository where you read this page. In most cases that is the tenant-pi kit, and the `README.md` at its top has the command.
2. Go to the directory of Walkr. In a clone of the kit:

   ```sh
   cd <kit clone>/packages/walkr
   ```

Keep the clone in its place. The command links point into it.

## Run install.sh

Run the script in the directory of Walkr. When it cannot run, follow [the manual steps](#manual-install).

The script asks where the skills go, then asks for approval. Answer `g` to use Walkr in each project: Enter chooses only the folder of Walkr.

```sh
./install.sh
```

The script does these steps, in this order:

1. It checks Node.js. It stops when Node.js is too old.
2. It links three commands into `<bin>`: `walkr`, `walkr-compare` and `walkr-feedback`.
3. It removes a link of this clone for a retired command (`walkr-core`, `walkr-double`, `walkr-coinflip`, `walkr-trainer`). A file or a link of another owner with such a name stays.
4. It installs the Walkr agent skills with `walkr setup`.
5. It builds the app page with `walkr build --if-needed`. This step is optional; see [The app page](#the-app-page-optional).

The script never uses `sudo`. It writes only into your home directory, `<bin>` and the clone. It stops before the first write when a link name is occupied by another target.

### Options

| Option | Effect |
| --- | --- |
| `--bin-dir <dir>` | Link the commands into `<dir>` in place of `~/.local/bin`. |
| `--project <dir>` | Install the skills into the project `<dir>`. The directory must be inside your home directory or inside the clone. |
| `--global` | Install the skills for your user. See [Where the skills go](#where-the-skills-go). |
| `--skip-setup` | Link the commands only. Install no skills. |
| `--skip-build` | Do not build the app page. The classic page stays. |
| `--dry-run` | Print each action. Change nothing. |
| `--uninstall` | Remove the command links that the script made. See [Uninstall](#uninstall). |
| `--yes` | Do not ask. Without `--project` or `--global`, the skills go into the current directory. |
| `--help` | Show the options. |

Without a terminal, give `--yes` and one of `--project`, `--global` or `--skip-setup`.

The script refuses a home, clone, bin or project path that contains a newline or another control character. This includes a path that gets such a character through a symbolic link.

Examples:

```sh
./install.sh --dry-run --global
./install.sh --global --yes
./install.sh --project ~/code/my-site --bin-dir ~/bin
```

### Where the skills go

`walkr setup` installs five skills: `walkr`, `walkr-compare`, `walkr-feedback`, `walkr-wayfinder` and `walkr-grill-me`. It also removes the skills and the Pi prompts of the retired modes, when an earlier setup wrote them and they are unchanged. See [Commands and skills](docs/modes.md#conflicts-and-updates).

- Project: `<project>/.agents/skills`, Pi prompt aliases in `<project>/.pi/prompts`, and a short block in `<project>/AGENTS.md`.
- Global: `~/.codex/skills` and `~/.agents/skills`. Global setup installs no Pi prompt aliases.

Setup stops with a conflict message when a target file is a link or was changed by hand. It changes no file in that case. Setup also stops if a same-name skill folder holds other files. Only you decide whether to move that folder outside the skill roots before running setup again.

### The app page (optional)

`install.sh` runs `walkr build --if-needed` as its last step. The option `--if-needed` does nothing when the current build matches the source.

- The command looks for Node.js 24 in `WALKR_NODE`, the `node` on `PATH`, nvm, fnm, volta, asdf and Homebrew `node@24`. It reads no shell startup file.
- It runs `npm ci` in `app/` only when the installed dependencies do not match the lock.
- It writes the build to `app/build/`.

The step never fails the install:

| Result of `walkr build` | What the installer does |
| --- | --- |
| Exit 0 | Prints the build folder, or `up to date`. |
| Exit 4: no Node.js 24 or no npm | Prints one line that ends with `keeping the classic page`. |
| Another exit | Prints the output of the build and a warning. |

In each case the server serves the classic page until the switch is on and a valid build exists. To build again later, with `<bin>` on `PATH`, run:

```sh
walkr build
```

The build alone does not change the page. The switch of the app page and the fallback to the classic page are in [The app page](docs/server.md#turn-the-app-page-on-or-off).

## First comparison

1. Make sure that `<bin>` is on `PATH`; see [`walkr: command not found`](#walkr-command-not-found).
2. In an agent with the skills, ask for a comparison, or type `/walkr compare cfn options`.

The agent prepares the options and gives you the private URL of the page. `walkr-compare --help` lists the commands; [Compare](docs/compare.md) explains the page and the request format.

## Uninstall

You can have more than one Walkr install. Choose the install to remove by the way that you made it:

- **You ran the installer of the kit** (`install.sh --with walkr`). Follow `docs/guides/modules.md` in the clone of the kit, section "Remove walkr". Use none of the steps below.
- **You ran the `install.sh` of Walkr.** Use the steps below.
- **You used `--skip-setup`, followed the manual steps, or a program called the setup.** Read [Other installs](#other-installs) first.

If you do not know, look for the file `.walkr-setup.json`. A project install has it in `.pi` of the project. The kit writes it into the Pi profile, and a program can do the same. The file is a hint, not a proof.

When another install stays, keep the command links, the skills and the clone that it uses. Steps 1, 4 and 5 name the condition for each.

Warning: Do not delete a clone of the tenant-pi kit to remove Walkr. Walkr is in its folder `packages/walkr`, and your Pi profiles and other links use its files.

### Steps

Each folder in these steps has its own `.walkr-setup.json`. It names the files that the setup wrote in that folder, with their SHA-256 hashes. "Delete the recorded files" means: delete each named file that still has its hash, then delete that `.walkr-setup.json`. Keep changed files and every other file.

To remove only the command links, do step 1 and stop.

1. Remove the command links, unless an install that stays uses the same `<bin>`. Run the command in `<clone>`. For `<bin>`, give the full path of the folder that has the links of this install:

   ```sh
   ./install.sh --uninstall --bin-dir <bin>
   ```

   The script removes only links that point into this clone.
2. For a project install, delete the recorded files in `.agents` and `.pi` of the project.
3. For a project install, look in the `AGENTS.md` of the project for the block from `<!-- walkr:start -->` to `<!-- walkr:end -->`. Compare the block with the texts of the setup in `<clone>/src/setup.js`: `AGENTS_BLOCK` and the older ones in `PRIOR_AGENTS_BLOCKS`.
   - The text between the markers is the same as one of them: delete the block with both marker lines.
   - The block also holds other text: delete the two marker lines and the lines that are the same as in the setup text. Keep every other line.
   - You are not sure: keep the whole block. An agent shows it to the user and asks.
4. For an install for all projects, delete the recorded files in `~/.codex` and `~/.agents`. Skip this step when another install that uses these folders stays.
5. Keep the clone of the kit. Keep any clone that an install or a changed skill that stays uses. Only a clone with `install.sh` and `src/` at its top holds Walkr alone. List your own work in such a clone:

   ```sh
   cd <clone>
   git status --short --ignored=matching --untracked-files=all
   git log --oneline HEAD --branches --not --remotes
   git stash list
   git worktree list
   ```

   The build made `app/node_modules/`, `app/build/` and `app/.svelte-kit/`. An empty `AGENTS.md` comes from the setup. The last command always names the clone itself. Every other line can be your work, for example a changed skill, a commit that you did not push, a stash or a linked worktree. In a clone with no remote, the log lists every commit. Keep the clone when you need something in the lists, when you are not sure, or when a command fails.

   Warning: Step 6 deletes everything in the clone, also changed skill files.
6. Delete the clone only when step 5 gives no reason to keep it. An agent first shows the lists and waits until the user confirms that nothing in the clone is needed.

### Other installs

| Install | Steps |
| --- | --- |
| `--skip-setup` | Do steps 1, 5 and 6. The install wrote no skills. |
| [Manual install](#manual-install) | Do steps 1, 4, 5 and 6. After step 1, or when the script cannot run, use `readlink` on `walkr`, `walkr-compare` and `walkr-feedback` in `<bin>`. The script misses a link whose path goes through a symbolic link. Under the condition of step 1, delete a link that points to the exact file that the manual steps name for this command. |
| A program called the setup, as in [Install for a Pi profile](docs/modes.md#install-for-a-pi-profile) | Skip step 1: the setup makes no command links. Find out which options the program gave. With `global: true`, do step 4 in the folder `home` in place of `~`. Without `home`, that is the home folder of the user who ran the program. With `piAgentDir`, delete the recorded files in that Pi profile, unless an install that stays uses it. Without `global: true`, do steps 2 and 3 in the project. Then do steps 5 and 6. |

## Manual install

Use these steps when `install.sh` cannot run. They install the skills for your user.

```sh
cd <clone>
mkdir -p ~/.local/bin
ln -s "$PWD/src/cli.js" ~/.local/bin/walkr
ln -s "$PWD/src/walkr-compare.js" ~/.local/bin/walkr-compare
ln -s "$PWD/src/walkr-feedback.js" ~/.local/bin/walkr-feedback
node src/cli.js setup --global
node src/cli.js build --if-needed   # optional: the app page, needs Node.js 24
```

## Troubleshooting

### Node.js is too old

`install.sh` prints `Node.js 20.19.0 or newer is required`. Install a newer Node.js, for example with your version manager. Then run `install.sh` again.

### `walkr: command not found`

`<bin>` is not on `PATH`. The installer prints a warning in that case. Add the line to your shell startup file, for example `~/.bashrc`. On macOS, use `~/.zshenv`, because each zsh reads it, also `zsh -c` and `ssh <host> <command>`:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Open a new shell, then run `walkr --help`.

### A link name is already in use

The installer stops with `exists and is not a link to this clone`. Another program uses the name, or an old clone has the link. Move the file away, or choose another directory with `--bin-dir`.

### The port is in use

Walkr chooses a free port by default. You can set a fixed port with `HUMAN_REVIEW_PORT`. When another program uses that port, the server prints `could not listen on port` and stops. Choose another port:

```sh
HUMAN_REVIEW_PORT=4802 walkr-compare open
```

### Setup reports a conflict

A skill file exists and differs from the Walkr copy, or it is a link. Setup changes nothing in that case. Move the named file away, then run `install.sh` again.
