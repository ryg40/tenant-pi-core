# Layout and names

The scripts apply these rules. You do not set tabs, panes or names by hand. Herdr 1 is the backend with the command `herdr`. herdr-core is the one of the Herdr app, with the command `hc`.

## Names

| Thing | Pattern | Example |
| --- | --- | --- |
| Workspace | The project. The user sets it. | `Example-Workspace-2026` |
| Tab | `<role>` | `coordinator`, `researcher`, `scout`, `worker`, `reviewer` |
| Agent name | `<project>-<role>-<n>` | `example-workspace-scout-2` |
| Pane label | `<agent name> <harness>:<model>/<thinking>` | `example-workspace-scout-2 pi:example-model/xhigh` |

- `project` is the workspace label in lower case. Each character outside `a-z0-9` becomes `-`. It is cut to 17 characters. So each name has 32 characters or less, and all names of a project start with the same word.
- `role` is the full role word, the same as the `--role` input and the tab label.
- `n` starts at 1. A new agent gets the highest live number for its project and role, plus 1. For coordinators, `n` is the generation: `-2` took the handoff from `-1`.
- The agent name is the handle for `ask.py`, `last-reply.py` and `close.py`. It is unique on the Herdr server.
- The first word of a pane label is always the agent name. The second word is for the human reader.

**The lock.** `spawn.py` waits up to 60 seconds for the user's pane creation lock for the backend. It holds the lock across all spaces while it reads the names, chooses a name and creates the pane.

- On Herdr 1, the pane record then reserves the name and the shell while the agent starts, without the lock, for up to ten minutes.
- On herdr-core, the lock ends when `hc run --bg` returns, before the wait for the agent.

## Tabs

- **One tab for each role.** All agents of a role in a workspace share the tab of that role.
- **Role tabs are first**, in this order: `coordinator`, `researcher`, `scout`, `worker`, `reviewer`. `coordinator` is always tab 1. Tabs of the user stay behind them.
- **First use.** The first session that uses the skill in a workspace is the coordinator. Its tab gets the label `coordinator` and moves to position 1. The session gets the name `<project>-coordinator-1`. On herdr-core, [another rule](#first-use) holds, and the terminal keeps its name.
- **Made on demand.** A role tab appears with the first agent of that role. It goes away when its last pane closes.

## Panes

- **`coordinator`.** The new pane goes below the active coordinator pane. A handoff always goes down, never to the side and never to a new tab.
- **All other roles, first agent.** The root pane of the new role tab.
- **All other roles, next agents.** On Herdr 1, a free pane that `spawn.py` made before, or a split of the largest pane in the tab. A wide pane splits to the right, all others split down. On herdr-core, the app splits by the same rule and reuses no free pane.

The focus of the user does not move. On herdr-core, a label asks the app for the place ([handoff](#handoff-pane), [role tab](#role-tab-pane)).

- `move.py` moves a session into herdr-core with its name and role. It joins the space that has the name of the workspace, and the tab of the role there (`SPAWN.md`, section 3c).
- `close.py` closes task panes of your workspace. It refuses coordinator panes, interactive sessions, and panes that `spawn.py` did not start.

## On herdr-core

In a pane of the Herdr app, the same names and one tab for each role apply. The core has spaces and tab IDs, not tab labels:

| Thing | Rule |
| --- | --- |
| Space | The label `herdr.space` of the caller's terminal. The scripts never choose a space by a name or a folder. |
| Project | The place that the app shows for the terminal (label `where`), else its folder. |
| Role tab | A coordinator goes into the tab of the caller. Each other role gets the tab ID `"tb" + md5("<space id>:<role>")`, so all agents of a role in a space share one tab. |
| Coordinator name | The first coordinator has no terminal name and counts as number 1. A coordinator that a coordinator starts (a handoff) gets `<project>-coordinator-2`, then `-3`. |
| Local only | The scripts list and count only the live terminals of this machine. An address with `/` (for example `fedora/t1`) is another machine. |

The core cannot order tabs, rename a tab that exists (only the app can), or set the size of a pane. The TAB column of `panes.py` shows the role word on the core, and `<index>:<label>` on Herdr 1.

### First use

`init.py` makes the first caller of a space without a coordinator its coordinator. It writes a record and sets the label `skill.role=coordinator`. The name of the terminal stays.

- **The first-tab rule.** The first tab holds the coordinator. A caller becomes the coordinator at the start of its session ([next section](#session-start)) when it has no `skill.role` label, no role name, and a `where` label that ends in ` / 1` or ` / coordinator`.
- While another live terminal of the space is a coordinator, `init.py` claims nothing for any caller. It names that terminal in one line on stderr.
- It never claims a caller with a task role name.

### Session start

The kit runs `init.py --session-start` at the start of each interactive session in a pane of the app. It uses the first-tab rule alone, and claims only when no other live terminal of the space is a coordinator.

- **It never claims** a pane with a task role, a role name, the retired label, a handoff or the role prompt of a task session. It also never claims one with a coordinator record of another space.
- It waits for a missing `where` label. Directly before the write, it reads the terminal and the list of the space again.
- **It then claims nothing** when a rule no longer holds, when the list is not complete or has another form, or when another terminal got the role in the meantime.
- After 5 seconds it ends without a claim. It is silent, and an error changes nothing in the session.

### Record, label and lock

For the scripts of the skill, the record is the proof of the role. The label `skill.role` is a copy for other tools.

- **A record counts** on the core only when its `backend` is `herdr-core` and it is not older than its terminal. The core never gives an address a second time while its state lives. But a wiped or copied core state starts the count again, and an old record file can then name a new terminal.
- **When `hc label` fails** after `init.py` wrote the record, the claim stays, and `init.py` prints a warning. The next session start in the same first tab sets the missing label.
- **One lock for each space.** A call by hand and `--session-start` take the same lock, so of two at the same moment one claims.
- **The last read.** Both read their own terminal again directly before the write. When its creation time, space, tab, name, role label or handoff changed since the start, a call by hand writes nothing, gives no role and says why on stderr.
- **A race stays.** `role_set.py` and other programs do not take this lock. They can change the terminal between the last read and the label, because the core has no label change with a condition.
- **A failed read.** When `hc get` of a listed terminal fails for another reason than not found, `init.py` and `panes.py` exit 1 and act on nothing.

### Tab name

`spawn.py` sets the label `herdr.tab.name=<role>`. The app names a new tab after it and never renames a tab that exists. An app without this label shows a number.

`init.py` names a tab `coordinator` with `herdr-app do tab.rename` only when both hold: the caller is the coordinator of the space, and the app on this machine shows its tab as the first one with the name `1`. Each other tab keeps its name.

The app does not tell a first tab without a name from one that somebody named `1`, and has no rename with a condition. So `init.py` can overwrite a first tab that somebody named `1`, or a name given at the same moment.

### Handoff pane

The new coordinator of a handoff gets the label `herdr.split=down`. No other role gets this value. The app reads the label one time, when it places the pane.

- `down` puts the new pane below the target, with the same width. The app also knows `right`.
- The target is the pane of the parent terminal, the caller, when it is in the same tab. Else it is the last pane of the tab.
- An older app ignores the label and puts the pane to the right of the last pane of the tab.

### Role tab pane

Each role other than coordinator gets the label `herdr.split=auto`.

- The app splits the visible pane of the tab with the largest area, the first of equal panes. A wide pane splits to the right, all others split down. The parent does not matter.
- When a pane closes, its share goes back to the pane that it was split from.
- The label does not apply to the first pane of a new tab.
- An older app ignores the value and puts the pane to the right of the last pane of the tab.

### Coordinator link

The label `skill.coordinator=<address>` names the coordinator of a task pane. It is for display only (the phone inbox groups by it) and gives no permission. The value is a bare address of this machine that matches `^t[1-9][0-9a-z]{0,13}$`.

**Set.** `spawn.py` sets it in the `hc run` of each role other than coordinator: the address of a coordinator caller, else the valid link of the caller, else no label.

**Moved.** The links move after the recorded acceptance of a handoff, and after `role_set.py --coordinator` clears coordinators, also when a later clear fails. Each live local terminal of any space gets `hc label <t> skill.coordinator=<new>` when one of these holds:

- Its `skill.coordinator` is an old address.
- It has no `skill.coordinator`, has a task role, and has an old address as `parent`.

**Limits of the move.**

- A terminal that `hc ls` shows as not live gets no `hc get`.
- Each `hc` call gets the time left of one limit: 10 s, and for `role_set.py --coordinator` no later than 25 s after its start (the tab menu waits 30 s). The limit bounds the `hc` calls, not the start of each process. With no time left, the move reads nothing.
- Each failure goes into one warning line on stderr. A closed stderr loses the line and stops nothing. A failure changes no exit code, JSON line or journal.
- `init.py` and `close.py` move no link.

### Coordinators before

The label `skill.before` names the coordinators before a coordinator, for display only. It gives no permission. `handoff.py` sets it on the new terminal directly after the commit.

The value is a compact JSON array, newest first, at most 20 entries: the old coordinator, then the entries of its own label. One entry has `address`, `created_ms`, `name`, `app`, `session`, `file` (the session file) and `until_ms` (the time of the handoff). Without the record `desktop-chat` of the old terminal, `app`, `session` and `file` are empty texts.

## State

| Path | Content |
| --- | --- |
| `~/.local/state/herdr-skill/locks/spawn-<backend>.lock` | One pane creation lock per backend (`core` or `herdr1`) |
| `~/.local/state/herdr-skill/spaces/core-<space>/coordinator-claim.lock` | The lock of a coordinator claim by `init.py` for one space |
| `~/.local/state/herdr-skill/panes/<pane>.json` | One record for each pane that the skill named or started |
| `~/.local/state/herdr-skill/prompts/<name>.md` | The role prompt that the agent got at its start |
