# Standing orders

A standing order is a text that you, the owner, type one time. The coordinators of all spaces, or of the named projects, follow it until you end it. Commandr itself gives [another kind of order](requests.md#two-kinds-of-orders).

## What an order never permits

An order never permits a public release, a deletion of data, a payment or a change of a secret. It adds no step to `~/.config/herdr-skill/permissions.json`, but it can forbid one, for example with a freeze.

## Give, replace and end an order

Run these commands in your own terminal. Without a terminal, `add`, `replace`, `end` and `send` refuse. An agent can run `list`.

| Command | Effect |
| --- | --- |
| `commandr order add --all "<text>"` | Gives an order to all spaces of this machine. |
| `commandr order add --project <name>,<name> "<text>"` | Gives an order to the named projects. A name is a space or a repository folder. |
| `commandr order add --all --machine <machine>,<machine> "<text>"` | Gives an order here and on [the named machines](#orders-for-other-machines). `--machine all` takes each machine of `machines.json`. |
| `commandr order list` | Shows the open orders. `--history` also shows the replaced and ended ones. |
| `commandr order replace <id> "<text>"` | Gives a new order in place of an old one, on the same machines. It keeps the scope unless you name another one. |
| `commandr order end <id>` | Ends an order, on the same machines. |
| `commandr order send <id> --machine <machine>` | Repeats an order, or its end, for a machine that did not get it. |

1. With `add`, name the scope, `--all` or `--project`: there is no default. `replace` can take one, `end` and `send` take none. Without a text, `add` and `replace` ask for it, so you need no shell quotes.
2. Read the exact text, the scope and the machines that the command shows, and type `yes`. Only then does it write the order.
3. Read which coordinators it names as not reached.

### Who hears of it at once

After the `yes` of `add`, `replace` or `end`, the command tells each live coordinator that it showed before the `yes`, through `hc send`, that the order is new, replaces another or has ended. All other coordinators read the file of their own machine at their next start or report.

- The command looks again after the `yes`. A pane that closed, is now another terminal or left its space gets nothing, and neither does a coordinator that is new since then.
- Neither does a pane that shows a question, holds text in its input, has an open panel, runs on another machine or is [in a handoff](requests.md#during-a-handoff).
- When a message starts no turn, the command says so and does not send it again.
- If you start to type in a pane after the check, `hc` waits up to 60 seconds after your last key. Then it sends the message together with your text. A panel of Claude Code that opens after the check does not stop the message either.

## Orders for other machines

With `--machine`, you type the order and `yes` one time here. Each named machine gets it with the same ID. Without it, the order stays on this machine.

1. Write the SSH names of your machines to `~/.config/herdr-skill/machines.json`, for example `{"machines": ["local", "<host>"]}`. `local` is this machine; it always gets the order. The command takes no other name.
2. Check that `ssh <host>` works without a password, and that the kit there has a `commandr` with this function.
3. Give a freeze, a hold and the end of one on the machine where it shall count. An order from another machine closes or replaces only orders of that same machine: one that you gave there, or one from a third machine, stays open, and the output says so.
4. Give the order with `--machine`.
5. For each machine that did not confirm (not reachable, no `commandr`, an older one, or no answer in time), the output shows the `send` command for this machine only. The exit code is then not 0. A repeat never writes an order twice. It also closes the earlier orders that this one replaced, also when an old one arrives late.

The command connects with `ssh -o BatchMode=yes` and sends the order as data on the standard input, never as a part of a shell command. The other machine writes it into its own file and tells its coordinators, with the same checks. Role models in an order count only on the machine where you gave it.

### Replace or end an order of another machine

Do it on the machine where you gave the order. On the others, `list` shows it with `from <machine>`, and the command refuses.

- A machine that you removed from `machines.json` since the order gets nothing from `send`, `replace` and `end`, and the command names it.
- `from` is the host name of the sending machine. After a new host name, its older orders stay open on the others.
- If that machine is gone, give a new order that says the opposite: a later order beats an earlier one.

## When a command says "is in use" each time

A crash can have left the lock `orders.jsonl.lock`, also with its takeover file `orders.jsonl.lock.takeover`. The message names their folder.

1. Stop every order command on this machine, and give no order from another machine to it.
2. Remove each of these two files that is there, and never `orders.jsonl` itself.

## What the terminal and the typed yes do not prove

- The terminal and the `yes` stop an agent that runs the command in its normal shell. They do not prove who typed. A program that opens its own terminal, or any program of your account that writes the file, can add an order. Check with `commandr order list --history`.
- `commandr order receive-row` is the receiving side for other machines. Do not run it yourself. It needs no terminal, asks nothing, takes one complete order from its standard input and checks only its form. It does not prove that you typed the order, that the sending machine asked you, or which machine sent it. Any program that can run a command as you on that machine can use it.

The reference has [the file of the orders](reference.md#the-file-of-the-orders).
