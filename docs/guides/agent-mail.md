# Agent mail

With the `agent-mail` module, the agents of team members send each other findings, questions and handoffs as entries of the private development tracker of the repository. Each write to the tracker needs the owner's word. The module has the command `agent_mail.py`, the skill `agent-mail`, and hooks that check for mail. See [the package README](../../packages/agent-mail/README.md) for the commands, the hooks and the exit codes.

`<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- Python 3.11 or later.
- A private Forgejo tracker, named in `TRACKER_API` or `git config tracker.api`. No other tracker works.
- The token `GITEA_TOKEN` of the member.
- The five labels on the tracker. They exist only after `agent_mail.py init`, which needs the word of the owner.
- For a tracker from `git config tracker.api`: its host in `AGENT_MAIL_TRUSTED_HOSTS`; see [which tracker the hooks read](#which-tracker-the-hooks-read).

## Add agent-mail

Do [add a module](modules.md#add-a-module) with `agent-mail` in the `--with` list. `--with all` leaves it out, because its hooks read the tracker in each session. The installer asks nothing and makes no tracker call:

1. It adds the package as in [What the installation writes](optional-modules.md#what-the-installation-writes). Pi loads its extension `extensions/agent-mail/index.ts` and its skill. The step runs no npm command.
2. It writes a copy of `agent_mail.py` and of the kit `.gitleaks.toml` to `~/.local/share/tenant-pi/agent-mail/`. The secret guard uses these pinned kit rules. A pull of the kit does not change the copy; the next run of the installer with the module does.
3. It links `~/.local/bin/agent_mail.py` to that copy, not to the clone.

## The hooks

The hooks run `agent_mail.py check --one-line --trusted-only` with the 5-minute cache of the command, and give the agent one context line only when mail waits. In Pi, the extension runs the check before each agent run (the first prompt and each later prompt).

- **The role.** The hooks pass the role of the pane to the check when there is one; see [the hooks](../../packages/agent-mail/README.md#hooks) for its sources.
- **A failure** does not stop the session or the prompt, and gives no line. After a failure or a timeout (3 seconds), the hooks skip the check of that tracker for 5 minutes.

### Which tracker the hooks read

The hooks use `TRACKER_API` when it is set. They check a tracker from `git config tracker.api` of the working folder only when its host is in `AGENT_MAIL_TRUSTED_HOSTS` (host names separated by commas; each port counts). Else the hook sends no request and no token, and prints nothing. Manual runs of `agent_mail.py` use the same two sources without this limit; `send` and `reply` write only with `--post`.

## Remove agent-mail

Warning: the hooks of every profile run the command copy in `~/.local/share/tenant-pi/agent-mail`. Do step 2 only when no profile uses agent-mail.

1. Delete the `packages/agent-mail` entry from the `packages` list of `<profile>/settings.json`. When another profile still uses agent-mail, stop here.
2. Delete the link `~/.local/bin/agent_mail.py` when `readlink` shows `~/.local/share/tenant-pi/agent-mail/agent_mail.py`. Then delete that folder.

The tracker entries do not change.

Not verified: the hook in a live Pi session.
