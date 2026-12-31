# Commandr

The command `commandr` lists the open questions of the Herdr app, keeps your standing orders for all coordinators, watches the spaces and runs one heavy program at a time. It sends no answer to a question: it only simulates who would answer.

Commandr is also the name of a session: the one that directs the coordinators of all spaces with this command. A coordinator is the agent session that directs the work in one space of the Herdr app.

## Install and check

You need Node 24, with `node` on `PATH`, and no npm dependencies. `pass` reads the question files of the Herdr app, and uses `hc` only for space names and other machines. Most other parts need `python3` and `hc`. The kit installs neither the Herdr app nor `hc`.

1. Select `commandr` during a [kit install or upgrade](../../INSTALL.md#optional-modules). Keep your other modules in the selection. `--with all` leaves it out.
2. Run `commandr doctor`. Use `~/.local/bin/commandr` if your shell cannot find the command.
3. Correct what it names. A missing state folder is normal if the first pass can create it. A missing input folder counts as empty.

The installer links `~/.local/bin/commandr` to this clone. It starts no service, timer or mode, and reads no questions. If `node` on `PATH` is not Node 24, Commandr looks for one, or uses the one in [`COMMANDR_NODE`](docs/reference.md#variables).

`doctor` makes no changes or remote calls. It checks Node, `python3`, the package, the local folders, the settings and the locks that a pass cannot recover. It shows whether a judge (only its scheme, host and port) and a head start model are set, but does not contact them. It does not look for `hc`, `ssh` or `rsync`.

## Read questions

Warning: A pass keeps question text, options and permission details after the original records disappear. Keep the state folder private and outside the checkout.

1. Run `commandr pass`. It reads the questions of this machine and of [those that you set](docs/reference.md#settingsjson) one time, and updates the local store.
2. Run `commandr queue`. It groups the open questions by machine and space. The column `commandr` shows what Commandr would do: `would take`, `held` or `for you`. A recommendation is not an answer.
3. Answer the question where the agent asked it. `commandr queue --json` names the pane, without the text.
4. Run `commandr pass` again before the next look: `queue` and `status` only read the store.

`queue` ends with a warning for each machine whose questions can be missing or be over, with [its cause](docs/export-files.md#causes), for example `no reading` for a machine that the last pass did not read. The questions of a machine that you no longer read stay open.

`commandr status` gives the last pass, counts, read errors and store problems as JSON. When the questions cannot be listed, also before the first pass, each count is `null` and `unknown` says why. When a pass stops, see [when a pass refuses the store](docs/reference.md#when-a-pass-refuses-the-store).

`pass`, `queue` and `status` call no model. Only `dryrun` and `headstart` do, and only one whose address you set: see [Measure what Commandr would do](EVALUATION.md), which also has the recorder.

## Standing orders

`commandr order add --all "<text>"`, in your own terminal, gives one text that all coordinators of this machine follow until you end it. An order never permits a public release, a deletion of data, a payment or a change of a secret. See [Standing orders](docs/orders.md).

### Orders for other machines

With `--machine`, the order also goes to machines that you name: see [the setup](docs/orders.md#orders-for-other-machines). If a command says "is in use" each time, see [the lock files](docs/orders.md#when-a-command-says-is-in-use-each-time).

## Watch the spaces

`commandr fleet` shows the spaces, the sizes of the sessions and what is left of each account. `commandr watch` waits for the next event. Both only read. See [Watch the spaces](docs/watch.md).

## Requests to Commandr and its orders

`commandr tell` gives a request to the session that directs the others, and `commandr order-space` gives its order to one space. Neither carries a word of the owner. See [Requests to Commandr and its orders](docs/requests.md).

## Heavy programs

`commandr heavy run <kind> -- <command...>` runs one heavy program at a time, such as a build, with a time limit. See [Heavy programs](docs/heavy.md).

## A daily copy

`commandr copy run` keeps dated copies of folders of another machine, also the secrets that lie in them. [A daily copy](docs/copy.md) has the settings, the timer, the restore and the [start of Commandr from a copy](docs/copy.md#start-commandr-from-a-copy).

## Exports

`commandr export run` writes the state of the spaces, the queue and the quotas into files for other programs, without the text of a question. See [the steps and the timer](docs/export.md) and [the fields of the files](docs/export-files.md).

## Input and settings

Commandr works without settings. [Variables](docs/reference.md#variables) and [`settings.json`](docs/reference.md#settingsjson) change the folders, add other machines and set up each part.

## Data contract

The reference has [each file that Commandr keeps](docs/reference.md#the-store), [the exit codes](docs/reference.md#exit-codes) and [the tests](docs/reference.md#tests).

## Remove

The data of Commandr stays until you delete it.

Warning: Do not delete the store as a whole. It can also hold the active `/goal` records.

See [Remove Commandr](docs/remove.md).
