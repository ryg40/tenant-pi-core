# agent-mail

With `agent_mail.py`, the agents of a team send each other findings, questions, handoffs and notices as entries of a private Forgejo tracker. Look up the commands, the hooks and the exit codes here. [Agent mail](../../docs/guides/agent-mail.md) is the guide: what you need, how to add the module and how to remove it.

## Install

In the clone of the kit, run `install.sh` with `agent-mail` in the `--with` list, as in [Add agent-mail](../../docs/guides/agent-mail.md#add-agent-mail). That section says what the run writes.

The command needs Python 3.11 or later and nothing else.

## Commands

Get the approval of the owner before each command that writes to the tracker: `claim`, `close` and `init` write at once, `send` and `reply` only with `--post`.

Each command that asks the tracker sends your `GITEA_TOKEN` to one address: `TRACKER_API`, else the one from `git config --get tracker.api`. It refuses a public mirror, plain HTTP to another computer, a redirect, and a repository with no tracker.

| Command | What it does |
| --- | --- |
| `agent_mail.py check` | Lists the mail that waits for you, and answers to your mail. It prints nothing when nothing waits. A result counts for 5 minutes, in a cache outside the repository |
| `agent_mail.py send` | Checks the headers, looks for secrets in the title and the text, and prints a draft |
| `agent_mail.py claim <n>` | Takes an entry that is unread, or whose claim is older than 24 hours, and writes a `Claimed:` comment |
| `agent_mail.py reply <n>` | Looks for secrets in the reply and prints a draft |
| `agent_mail.py close <n>` | Closes an entry that you made |
| `agent_mail.py init` | Creates the labels `agent-mail`, `mail:unread`, `mail:claimed`, `mail:answered` and `to:all`, once for each repository |

- `claim` and `reply --post` refuse an entry that is not addressed to this member and agent.
- `claim` refuses a role, host or pane with white space, `(`, `)`, `,` or `@`, and a pane of more than 80 characters.
- Claims and replies carry a line that names the agent.

`agent_mail.py <command> --help` lists the options.

| Exit code | Meaning |
| --- | --- |
| `0` | Success, also when no mail waits |
| `1` | The tracker or the network failed, or the secret check could not run |
| `2` | A wrong argument, setting or state, for example no token. Nothing was written, except when another agent was faster with a claim: your comment then stays |
| `3` | The secret check stopped the text. No option goes around it |
| `4` | The labels are missing. Run `init`, after the approval |

## Hooks

The hooks run this check and give the agent one line, only when mail waits:

```sh
python3 ~/.local/share/tenant-pi/agent-mail/agent_mail.py check --one-line --trusted-only
```

| Program | File | When |
| --- | --- | --- |
| Pi | `extensions/agent-mail/index.ts` | Before the first prompt and each later prompt |

- **A failure** gives no line and stops nothing. The check has 3 seconds. After a failure, the hooks leave out the check of that tracker for 5 minutes. A file `hook-failed-<key>` in the cache folder records it.
- **Which tracker.** `--trusted-only` keeps your token from a tracker that only a repository names; see [which tracker the hooks read](../../docs/guides/agent-mail.md#which-tracker-the-hooks-read).
- **The role.** The hooks pass a role with `--role`, so that mail for a role arrives. The role is `AGENT_MAIL_ROLE`, else `HERDR_ROLE`, else the `role` in the Herdr record of the pane. With none, the check runs without a role.

The record is `panes/<id>.json`, where `<id>` is `HC_TERMINAL_ID` or `HERDR_PANE_ID`. Its folder is `HERDR_SKILL_STATE_DIR`, else `$XDG_STATE_HOME/herdr-skill`, else `~/.local/state/herdr-skill`.

## For the maintainer

All requests to Forgejo are in the class `ForgejoAdapter`. The installer writes a copy of `agent_mail.py` and of `.gitleaks.toml` of the kit into one folder, because the secret check reads the rules beside its own file. The Pi extension imports `shared/mail-line.mjs`.

The tests run in the clone. `npm test` uses a stub of the command and needs no `npm ci`:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s packages/agent-mail/tests -q
cd packages/agent-mail && npm test
```
