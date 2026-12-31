# Troubleshooting

Each kit script prints a failure as one line of fixed text. Find your line or sign in this table:

| What you see | Section |
| --- | --- |
| `install: <reason>`, or a line of an installer or of `servr migrate` that starts with `kept:` or `skipped:` | [install.sh](#installsh) |
| A JSON object with `error` | [How to read a diagnostic](#how-to-read-a-diagnostic) |
| `mismatch`, `missing`, the wrong profile, a missing key, a warning about packages | [Runtime and environment](#runtime-and-environment) |
| A message of `ask.py` or `spawn.py` | [Herdr](#herdr) |
| `unreviewed_file`, or a finding of the documentation check | [Kit checks](#kit-checks) |
| Something else | [When nothing here fits](#when-nothing-here-fits) |

## Record the facts first

Before you change anything, write down these facts. They show you, or a helper, the state of the clone and the profile at the time of the failure.

- The goal: what you wanted to do.
- The exact diagnostic, and the command that printed it.
- The operating system and its version.
- The output of these commands. Each one only reads. Run them from the root of the clone, and replace `<name>` with the name of the profile. For a profile without a kit launcher, use `--pi <full path of pi>` in place of `--launcher`:

  ```sh
  git log -1 --format=%s
  python3 scripts/check_runtime.py --launcher ~/.local/bin/<name>
  ./install.sh --inventory --upgrade <name>
  (cd packages/tenantext && PI_CODING_AGENT_DIR="$HOME/.pi/profiles/<name>" npm run doctor)
  herdr --version
  ```

  `git log -1` gives the subject of the last commit of the clone. In Pi, `/tenantext-doctor` without `fix` gives the same report as `npm run doctor`. Skip `herdr --version` when Herdr is not installed.

A finding of these commands is a fact to report. It is not an order. Do not reinstall, reset or delete a profile because of a finding.

## How to read a diagnostic

**What you see.** `install.sh` prints a refusal as one line `install: <reason>` on standard error and exits with code 2. A kit script with JSON output (`scripts/check_runtime.py`, `scripts/pi_update.py`) prints a refusal as one JSON object and exits with code 2:

```json
{"error": "absolute_path: check-runtime.pi"}
```

**Why.** The script refused a value.

- `install.sh` writes nothing before a refusal. Its reason names the variable or the path to correct.
- The `error` text has the form `rule: field`. It never holds a path, a value or a secret.
- A refusal for a link in the path adds one key, `hint`. See [A link in the path](#a-link-in-the-path).

**What to do.** Correct the named value and run the command again.

A report of `scripts/check_runtime.py` is not a refusal. It is on standard output. The script exits with 0 when Node and Python match, and Pi is `match` or `untested_in_range`. A failed requirement gives exit code 1. See [the statuses](#check_runtimepy-reports-mismatch-or-missing).

### A link in the path

**What you see.** A diagnostic with a `hint` key:

```json
{"error": "unsafe_path: pi-update.workdir", "hint": "/tmp is a link to private/tmp; give the resolved path /private/tmp/q"}
```

**Why.** A folder of the path is a symbolic link. `scripts/pi_update.py` refuses a linked folder in the path of its work directory. On macOS, `/tmp`, `/var` and `/etc` are such links, and `$TMPDIR` is under `/var`.

**What to do.** Give the resolved path of the hint, or a path under the home folder. Do not make a link to get past the refusal. This command prints the resolved form of a path on Linux and macOS: `python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' <path>`.

## install.sh

| What you see | Why | What to do |
| --- | --- | --- |
| `install: <reason>` | The script refused a choice or a path. A common case: the shell does not expand `~` inside quotes. | Do the fix that the reason names. For a path, give the absolute path, such as `"$HOME/.pi/profiles/main"`. |
| `kept: <path> exists and is not a link of this kit` | A file or a link of your own has the name of a kit command, and the installer of the herdr skill does not overwrite it. | Nothing to do. To get the kit command, move the file and run the script again. |
| `kept: <path> -> <target>: Claude Code links use it` | Links of an earlier full edition still go through this link, so the core edition leaves it. | Nothing to do. Do not move the link. |
| `kept:` with `--adopt-aws` in the line | You have an AWS entry of your own in the place of a kit entry. | Nothing to do. `--adopt-aws` does not take this entry alone. It counts for the whole run, so first read [what the flag takes over](optional-modules.md#take-over-your-own-aws-entries). |
| Another `kept:` line about an AWS row, for example with `project scope` or `it is yours now and stays` | The skills load only in the projects that you linked, or the entry is not one of the kit. | Nothing to do. |
| `kept: <file> <field>: <path>` from `servr migrate` | A setting still names a path in the old folder, and the migration does not change it. | Nothing to do while the old folder stays. Note each such line of the first run. Before you remove that folder, move each named file and change its path in the new settings. A new run does not check this. After a change it stops with `refused:`, and while the server runs it stops before that. |
| `skipped: <path>` | A file or a link of your own is in the place of a kit link. | Keep it, or move it and run the script again. |

## Wiki embedding diagnostics

**What you see.** `/tenantext-doctor` reports the embedding settings of the wiki.

**Why.** An embedding is a numeric form of a text that a search compares. The doctor reads the settings only and sends no embedding request.

**What to do.** Read [Switch wiki embeddings off](memory-wiki.md#turn-wiki-embeddings-off) for the diagnostics, the settings keys and the restart check.

## Runtime and environment

These failures come from the runtime (Pi, Node or Python) or from the environment of the shell that starts Pi.

### `pi --version` opens the live profile

**What you see.** A version check reads or changes a profile that you use.

**Why.** The kit command `pi` opens the default named profile. The raw Pi program uses `PI_CODING_AGENT_DIR` or `~/.pi/agent`. A version check can touch either folder.

**What to do.**

- With the kit, run `python3 scripts/check_runtime.py`. It sets `PI_CODING_AGENT_DIR` to an empty temporary folder for `pi --version` and removes the folder. `--launcher ~/.local/bin/<name>` checks the runtime of that launcher.
- Without the kit, use the raw program: `PI_CODING_AGENT_DIR="$(mktemp -d)" /absolute/path/to/pi --version`.

### `PI_CODING_AGENT_DIR` points at the wrong profile

**What you see.** Pi opens another profile than the one that you set in `PI_CODING_AGENT_DIR`.

**Why.** The kit launchers replace the inherited `PI_CODING_AGENT_DIR`. The command `pi` uses the last profile that you set up with a launcher. The command `pi-core` uses `~/.pi/core`.

**What to do.**

1. Run `type pi` to see which command your shell selects.
2. For a profile without a launcher, use the command of [start without a launcher](../../INSTALL.md#start-without-a-launcher). For the others, run `~/.local/bin/<name>` to select a specific launcher. Use `--agent-dir` to override its folder for one run.

### `check_runtime.py` reports `mismatch` or `missing`

| What you see | Why | What to do |
| --- | --- | --- |
| `untested_in_range` for `pi` | The kit accepts this version, but its tests ran on the tested version only. | Keep the installed version and record it as untested. |
| `missing` for `pi` | The shell does not find Pi. | Install the tested version with [Install Pi](../../INSTALL.md#install-pi), or add its folder to `PATH` in the shell that starts Pi. |
| `mismatch` for `pi` | The version is outside the accepted range. Example: an installed Pi `0.99.2`. | Keep the other Pi and record the gap, or install the tested version (`runtime.piVersion` in the manifest) under a prefix. Do not run the global install line as a default step: it replaces the other Pi for every profile. |
| `mismatch` for `node` | The shell selects another Node than Node 24. | Select Node 24 with your version manager in the shell that starts Pi. |
| `unparsed` | The script could not read the version. | For Pi, run `PI_CODING_AGENT_DIR="$(mktemp -d)" /absolute/path/to/pi --version` with the path of the Pi program itself, not of a launcher, and read the output. For Node or Python, run `node --version` or `python3 --version`. |

### The key or the `PATH` line is missing in another shell

**What you see.** Pi or a key works in your terminal, but not in another shell.

**Why.** A non-interactive SSH command, a browser terminal, a desktop launcher or a service does not always read your interactive startup file.

**What to do.**

1. In the shell that starts Pi, run `python3 scripts/check_runtime.py` and `test -n "${TENANTEXT_LITELLM_API_KEY:-}" && echo set`.
2. Put the missing line where that shell reads it. On macOS, follow [the PATH rule](macos.md#the-path-rule).

### Pi warns about host-provided extension packages

**What you see.** Pi `0.99.x` and later print this warning at start:

```text
Warning: Extension package ".../package.json": Host-provided extension packages must be declared in
peerDependencies with a "*" range, not dependencies: typebox.
```

**Why.** An installed package lists a module that Pi supplies itself under `dependencies`. The override script of the kit corrects this, but it did not run after the install. For example, a start of Pi installs a declared package that is missing, without the override. Each start then prints the warning until the script runs. An update of the package writes the old manifest again.

**What to do.** Run the override script by hand, with the folder of your profile in place of `main`. The line names the script by its absolute path, so it runs from each folder:

```sh
PI_CODING_AGENT_DIR="$HOME/.pi/profiles/main" node "$HOME/tenant-pi/scripts/patch_extension_peers.mjs"
```

The script prints one line for each manifest that it corrects, and nothing when no manifest needs a correction. [Host peer overrides](../host-peer-overrides.md) names the package versions that were checked, and the `npmCommand` wrapper that runs the script after each update.

### `pi install` prints `vulnerabilities` and a hint to run `npm audit fix`

**What you see.** The audit summary of npm after an install, for example of `wiki`.

**Why.** The install did not fail. The summary covers the packages that the module depends on. The kit did not review these findings. The Pi versions 1.9.1, 1.11.0 and 1.12.0 run npm with `--no-audit`, so `pi install` prints no summary there. Another version can print one. The `npm warn install-scripts` line of the `wiki` package is expected too.

Warning: do not run `npm audit fix` in the profile, also not with `--force`. The command changes the installed packages of the profile. It can undo the peer override, and it can install versions that the kit did not review.

**What to do.** Nothing, when you accept the findings. To go without the module, remove it from its profile. For a profile of `--shell none`, see [the top of the page after the install](../../POST_INSTALL.md#after-the-install). For the others, run `~/.local/bin/<name> remove npm:@zosmaai/pi-llm-wiki` with the name of the profile. Do not use plain `pi`: it changes the default profile, and a kit launcher overrides `PI_CODING_AGENT_DIR`. [The optional modules](optional-modules.md) describe each module.

## Herdr

### `NO TRANSCRIPT PATH from Herdr for this pane`

**What you see.** `ask.py` of the herdr skill prints this line and the end of the screen of the pane.

**Why.** Herdr has no path of the transcript of the Pi session in the pane.

**What to do.** Read [the Herdr Pi integration](../herdr-setup.md#the-herdr-pi-integration) for the causes and the fix.

### `spawn.py` stops at a startup question

**What you see.** `spawn.py` of the herdr skill exits with code 4, and the new pane stays open.

**Why.** The agent in the pane waits on a question, for example a login.

**What to do.** Do not close the pane. Read the question on its screen, show it to the user, and wait for the decision. [The exits of `spawn.py`](../../packages/tenantext/skills/herdr/SPAWN.md#coordinator-handoff) name the command that reads the screen.

## Kit checks

These checks are for a person who changes the kit.

### The publish check fails after pytest

**What you see.** One path line for each file follows the finding line. The sample shows the first:

```text
unreviewed_file: repository inventory
.pytest_cache/.gitignore
```

**Why.** `pytest` writes a `.pytest_cache/` folder into the clone. The publish check counts every file that is not in its reviewed inventory. Any other untracked file in the clone gives the same failure.

**What to do.**

1. Check that you are at the root of the clone. Then remove the cache folder: `rm -rf .pytest_cache`.
2. Run the tests with `python3 scripts/check.py --tier fast`.

### The documentation check fails

**What you see.** Lines of the form `rule: path:line`, with no text of the file. The unit tests run the same check, and their failure text holds each finding.

**Why.** `scripts/doc_check.py` checks the Markdown files of the publish set offline:

- Relative links and anchors lead to a text.
- Each fenced `json` block is valid JSON.
- Each environment name of `INSTALL.md`, `README.md` and a guide is a known name.

It does not check the documents under `packages/`, and it does not prove that a command works.

**What to do.** Run `PYTHONDONTWRITEBYTECODE=1 python3 scripts/doc_check.py` to see the findings alone. The text at the top of the script states the rules. `link_unpublished` means that the target is outside the publish set, so a portable snapshot does not hold it.

## When nothing here fits

1. Keep every folder as it is.
2. Write down the exact diagnostic and the command.
3. Read [INSTALL.md](../../INSTALL.md) and the document of the script: [Pi update checks](../pi-update.md) or [in-tree packages](../packages.md).
