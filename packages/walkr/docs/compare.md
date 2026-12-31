# Compare

Compare shows 2 to 4 options of one change side by side in your browser. You pick one, comment and submit. The agent prepares the options and acts on your result.
In this guide, "you" are the person who picks, and "the agent" is the coding agent.

Walkr's other mode, [Feedback](feedback.md), shows smaller pieces of work. The words are in the [glossary](../GLOSSARY.md).

## Ask the agent for a comparison

You need an installed Walkr ([install guide](../INSTALL.md)). You start no server: `walkr-compare` starts the Walkr server in the background. Any agent with the Walkr skills works, also without Pi.

1. Type the request to your agent, for example `/walkr compare cfn options` in Pi.
2. Answer the questions of the agent. It asks what you want from the session, how the options must differ, and which limits the change has. Your answers are saved with the session.
3. Open the link that the agent gives you. The link opens all your sessions, not only this one: give it only to a person who may read, answer and delete them all.
4. Read the options, pick one and press **Submit (done)**. See [Pick, comment and submit](#pick-comment-and-submit).

The agent then does what you asked for and saves a short outcome. A pick does not authorize a deployment, a sent mail or a posted ticket comment.

The agent asks with its question tool, `ask_user_question` in Pi.

### Two workflows

The skill `walkr-compare` holds the steps for the agent.

| You type | The agent shows | `workflow` |
| --- | --- | --- |
| `walkr compare cfn options` | 2 to 4 options of a CloudFormation change: summary, resource table, template difference | `cfn-options` |
| `walkr compare cfn + architecture diagram` | The same, with an architecture diagram at the top of each option | `cfn-architecture` |
| `walkr simplify ticket` | Three versions of a short text, such as a ticket update or an email, with the original folded above them | `text-revision` |

The first workflow also works for other code that shows nothing on a screen. The agent then names the `workflow` after the kind of code, `<kind>-options`.

The agent renders the templates and diagrams. Walkr does not parse CloudFormation and does not check that a diagram matches its template.

## Make a comparison with the command

These are the steps of the agent. A person can also do them by hand.

1. Write the request to a file, for example `/absolute/request.json`:

   ```json
   {
     "actionId": "compare-greeting-1",
     "workflow": "text-revision",
     "title": "Greeting of the welcome mail",
     "brief": "Pick the greeting for new users.",
     "options": [
       { "optionId": "a", "label": "A: short", "format": "text", "content": "Welcome!" },
       { "optionId": "b", "label": "B: with the next step", "format": "text", "content": "Welcome! Open Settings to add your team." }
     ]
   }
   ```

2. Create the session. Replace the path with the path of your file.

   ```sh
   walkr-compare create /absolute/request.json
   ```

   The command prints JSON with `sessionId` and `url`.
3. The agent gives `url` to the owner of the sessions, because [the link opens them all](#ask-the-agent-for-a-comparison). It does not open the page: that marks the session as seen. A person who does these steps opens it in a browser.
4. Wait for the result:

   ```sh
   walkr-compare wait <session-id>
   ```

   It prints the result, or `{ "status": "timeout" }` after 240 seconds. After a timeout, run it again. The session stays open.
5. When the result has no `nextRound`, act on it. When it has one, do not apply the pick yet. Then write `/absolute/outcome.json` with `{ "actionId": "...", "summary": "..." }`. The summary says what you did with the result. Save it:

   ```sh
   walkr-compare outcome <session-id> /absolute/outcome.json
   ```

6. When the result has `nextRound`, create the next session, which names this one in [`previous`](compare-reference.md#create-request).

When a command fails and you do not know whether it reached the server, repeat it with the same file and the same `actionId`. A repeat makes no second session, unless the first was deleted.

## Pick, comment and submit

Warning: the first submitted result is final. You cannot edit it.

1. Select the card of one option in the decision panel, or press **Pick this option** under the option. The two stay in step. A second press on the button clears the pick.
2. Write a comment under an option when you have one.
3. When no option fits, select **No option fits** and write a note that says what is missing.
4. Press one of the two buttons:
   - **Submit (done)** ends the comparison with this result.
   - **Next round** sends the result and asks the agent for one more round.

Nothing goes to the server before you press one of the buttons. A disabled button has a line below it that says what is missing:

- **Submit (done)** needs a pick, or **No option fits** with a note.
- **Next round** needs a pick, or **No option fits** with one of these: a note, a comment, a [Pickr](#comment-on-a-part-of-an-option) mark or a selected suggestion.
- A comment has at most 8000 characters. A longer one disables both buttons.

After the submit, [one line](compare-page.md#the-line-about-the-agent) shows whether the agent has your result.

### Next rounds

The agent can add 1 to 4 suggestions for one more round, for example "Shorter versions of B" or "Mix A and C". They show as cards after your first selection in the panel.

- The first card, **From my comments and note**, is the default. The new round then starts from your pick, your comments and your note. Without suggestions, **Next round** always does this.
- Another card starts the round from that suggestion.
- **Submit (done)** asks for no next round, also when a suggestion card is selected.

The agent makes a new session at once, without the start questions, and links it to this one. It applies only the pick of the last round, the one that you submit with **Submit (done)**.
A chain has at most 20 rounds. Round 20 has only **Submit (done)**.

### Comment on a part of an option

Pickr lets you point at one part of an option and comment on it.

1. Pickr is on by default. If the bar shows **Pickr off**, press it or `P`.
2. Point at the part. Turn the mouse wheel to choose a larger or a smaller part.
3. Click, write the comment and press `Ctrl+Enter`, or `Cmd+Enter` on macOS.

[The Compare page](compare-page.md#pickr) has the keys and the limits.

## Find an earlier session

There is one page for all sessions. The list on the left shows the saved Compare and Feedback sessions, those that wait for your answer first. Search it, step through it with **Previous** and **Next**, or press **Archive** on a row to take a session out of the list.
See [the session list](compare-page.md#the-session-list) to restore or delete one.

The private page address is valid for one run of the server. When it no longer works, run `walkr-compare open` for the new one. The sessions stay.

## More about Compare

| You want to | Page |
| --- | --- |
| Look up a control, a key or the layout | [The Compare page](compare-page.md) |
| Look up a command, a request field, a limit or the saved record | [Commands and request format of Compare](compare-reference.md) |
| Open the page from another computer | [Open Walkr from another computer](remote.md) |
| Change a setting, restart the server, or find out why it refuses a request | [The Walkr server](server.md) |
| Call the routes or read the security rules | [HTTP interface](http.md) |
| Change the code | [Development](development.md) and [the A2UI module](a2ui.md) |

### Remote mode

The sessions are on the computer of the agent, unless remote mode stores them on another computer that you reach over SSH. See [Remote mode](remote.md#remote-mode).

### A public origin behind a reverse proxy

See [A public origin behind a reverse proxy](remote.md#a-public-origin-behind-a-reverse-proxy) for the setup, the entry guard that it needs, and the Host and Origin rules.

### The app page (optional)

It is off by default. See [Turn the app page on or off](server.md#turn-the-app-page-on-or-off).

### Sheprd link (optional)

The link is off by default, and the kit no longer tests it. For an old setup, see [Sheprd link](server.md#sheprd-link-optional).
