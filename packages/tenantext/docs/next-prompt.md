# Next-prompt suggestion

After a report of a coordinator session, Pi can show a suggestion for your next prompt as faint text in the empty editor. It repeats the first action that the report names for the agent. A coordinator session is the session that you talk to and that has no task of another agent. The report is that of [DUMMIES](../../../docs/guides/dummies.md), a report form that is off until you turn it on.

| Key | Result |
| --- | --- |
| Tab | Puts the suggestion into the editor as a draft. Nothing is sent |
| Enter, after Tab | Sends the draft as a normal message |
| Each other key | Removes the suggestion and does what it always does |

An example is `Continue action a: Read the log of the failed check.` Read the draft before you send it. The suggestion is only as good as the report and is no permission: the normal approvals still apply.

The extension makes no model call and no network request. It writes no message and no session entry. [The next-move chip](context-meter.md#next-move-chip) is another function, which asks a decision server.

## If nothing shows

Often this is right: the suggestion stays away when the report has a step for you or a doubt. Check these points in order.

1. **The part is loaded.** `/resources` in Pi shows `next-prompt`. With filters in the profile, they must permit `extensions/next-prompt/index.ts`. See [One extension](../README.md#one-extension).
2. **DUMMIES is on for Pi.** Type `/skill:dummies status`. The state of another program does not count. An absent or broken state file, or one that is a link, counts as off. [Turn it on](../../../docs/guides/dummies.md#turn-dummies-on).
3. **The setting is on.** In `/tenantext settings`, look at **Next-prompt suggestion**.
4. **The session is a coordinator** in the terminal interface of Pi, not in print, JSON or RPC mode. In a Herdr pane, a name that ends in `-worker-<n>`, `-reviewer-<n>`, `-researcher-<n>` or `-scout-<n>` is a task session and gets no suggestion.
5. **The run ended normally.** You did not stop it, Pi is idle, and no message waits.
6. **The editor is empty.** The suggestion never replaces your text.
7. **The last message holds one valid report**, and no message came after it. The extension repairs no report.
8. **The report has only free steps for the agent.** One of these in it is enough for no suggestion:
   - a step for you, `Owner`, `Decide` or `Do`
   - a condition on any step
   - a warning
   - in the compact form, an item `Needs approval`, `Retired`, `Proposal` or `Blocked`
   - no next step, `None.`
9. **The text is short and plain.** The draft has at most 100 characters, with `Continue action <label>: `. A tab or a hidden character in the report also stops it. The extension cuts nothing.
10. **There is room.** The text must fit behind the cursor in the first line of the editor.

The extension does not go on to a later step when the first one does not qualify. It also hides a safe step beside a step that needs you, because it cannot tell whether the two belong together.

## Settings

`/tenantext settings` has the switch **Next-prompt suggestion**. It is on at first. A change holds here at once, in other open sessions after `/reload`. The file is `next-prompt/settings.json` in the Pi agent folder:

| Key | Default | Meaning |
| --- | --- | --- |
| `enabled` | `true` | `false` turns the suggestion off and gives the editor back |

With a mistake in the file, Pi shows a warning and uses the default.

## The report syntax

[The report syntax, for programs](../skills/coordinator-skills/dummies/SYNTAX.md) has the patterns of both report forms and the rules for this suggestion.

## For maintainers

- The code is `extensions/next-prompt/`. It looks for a suggestion at the event `agent_settled`. The suggestion goes away when a run starts, at a new or changed session, at a move in the session tree, at the end, and when you switch it off.
- The role comes from `herdr agent get`, the state from the file of `skills/coordinator-skills/dummies/scripts/state.py`, which the extension never changes. Outside Herdr or without a role in the name, the report decides, because a task session writes none.
- The extension sets its editor only when it has a suggestion. It builds it from the factory of `ctx.ui.getEditorComponent()`, else from `CustomEditor` of Pi, and never wraps its own. When another extension wraps it, the next suggestion adds a new layer on top, and only that one acts. Pi removes the editors of extensions at `/reload` and at a session change.
- It draws only in a line of spaces, the cursor and spaces, with at least 8 columns behind the cursor, and only when the width stays the same. Else the line and Tab stay as they were. The text has the color `dim` of the theme.
- Not verified: the suggestion with other editor extensions.
