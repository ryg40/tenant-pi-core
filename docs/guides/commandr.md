# Commandr

The `commandr` module is the command `commandr`: it reads the questions of the Herdr app and shows what Commandr would decide. It sends no answers.

Warning: `commandr pass` copies question and permission text into its store. The store keeps that text after the Herdr app removes the original files.

## Add commandr

You need Node 24 and the Herdr app with its question files. The command needs `node` on `PATH`. If that Node version is not 24, Commandr looks for Node 24 in [the usual places](../../packages/commandr/docs/reference.md#variables). Set `COMMANDR_NODE` to the path of a Node 24 executable to replace this search.

Do [add a module](modules.md#add-a-module) with `commandr` in the `--with` list. `--with all` leaves it out. The installer links `~/.local/bin/commandr` to `packages/commandr/commandr.mjs`. It replaces a broken link or a link into this clone, and keeps any other command. The link adds no Pi package, hook, timer or service. The mode stays off.

## See the questions

1. Run `commandr doctor`. It checks Node, `python3`, the files of the package, local folders, settings and locks without making changes.
2. Run `commandr pass` to copy the current questions. Each pass updates the local store once.
3. Run `commandr queue` to see the open questions.
4. Run `commandr status` for the last pass and counts.

## Other commands

| To do this | Use | Read |
| --- | --- | --- |
| Give the state of the spaces, the queue and the quotas to other programs, as six files with no text of a question | `commandr export run`. You turn on its user service yourself. | [exports](../../packages/commandr/docs/export.md) |
| Measure how good the decisions are. `dryrun` and `headstart` send question text to a model, but only to the address that you set. `dryrun` and `record loop` run in the foreground until you stop them. | `dryrun`, `dryrun-report`, `headstart`, `record` | [the evaluation guide](../../packages/commandr/EVALUATION.md) |
| Give one order to all coordinators of this machine. With `--machine`, the order also goes to those of your other machines. | `commandr order add` in your own terminal | [standing orders](../../packages/commandr/docs/orders.md) |
| Run only one build, test suite, browser run or measurement at a time, each with a time limit | `commandr heavy run` | [heavy programs](../../packages/commandr/docs/heavy.md) |
| Wait for the next event in the spaces of the Herdr app. It only reads. | `commandr watch` | [watch the spaces](../../packages/commandr/docs/watch.md) |
| See the sizes of the sessions and what is left of each account. It only reads. | `commandr fleet` | [watch the spaces](../../packages/commandr/docs/watch.md) |
| Give a request to the coordinator session that directs the others, or its order to the coordinator of one space. Neither carries a word of the owner. Set the space of that session first. | `commandr tell`, `commandr order-space` | [requests and orders](../../packages/commandr/docs/requests.md) |
| Keep dated copies of folders of another machine here. A copy also holds the secrets that lie in these folders. It needs `rsync` 3 on both machines. You turn on its daily timer yourself. | `commandr copy run`, after you set `copy` in the settings | [a daily copy](../../packages/commandr/docs/copy.md) |

See [the store](../../packages/commandr/docs/reference.md#the-store) for the files and [`settings.json`](../../packages/commandr/docs/reference.md#settingsjson) for other machines.

## Remove commandr

Warning: Do not delete the whole folder `~/.local/state/commandr/`. Its folder `goals/` belongs to the module `goal` and holds the active goals.

The command serves every profile and gives the standing orders of this machine. Delete `~/.local/bin/commandr` only when nobody uses it and `readlink` shows a target in this clone. The store stays in place. To delete the stored text too, follow [the removal steps](../../packages/commandr/docs/remove.md).
