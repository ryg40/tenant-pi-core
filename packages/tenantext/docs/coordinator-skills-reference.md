# What each coordinator skill needs, reads and writes

This page lists the tools, files and limits of the coordinator skills. [The coordinator skills](../skills/coordinator-skills/README.md) says which one to use. A skill without a line here needs nothing special.

## Tools that several skills use

The kit does not install a tool that this table calls optional.

| Tool | Skills | Without it |
| --- | --- | --- |
| The skill `herdr` and Herdr, for agents in panes | `wayfinder`, `research`, `prototype`, `catch-up`, `context-swarm`, `context-swarm-review`, `council`, `arena` | They cannot start their agents |
| Python 3 | `catch-up`, `skill-doctor`, `bash-to-skills`. Python 3.11 or later: `workflow-from-chats`, `fix-ci`, `loop-on-ci`, `dummies` | The scripts do not run |
| [The tracker document](../../../docs/agents/issue-tracker.md) of your repository, `docs/agents/issue-tracker.md`, and the token that it names | `to-spec`, `to-tickets`, `wayfinder`, and the ticket parts of `context-swarm-review` and `catch-up` | `wayfinder` stops. The others cannot read or write tickets |
| `ask_user_question` of `@juicesharp/rpiv-ask-user-question` in Pi. The settings of the kit declare it | `grilling`, `to-spec`, `to-tickets`, `context-swarm` | They ask in plain text. The kit does not write its guidance file `~/.config/rpiv-ask-user-question/config.json` |
| Optional: OpenKnowledge through the skill `okknow`, OpenViking, the LLM-WIKI tools of Pi | `wayfinder`, `research` | They use the sources that are there |
| Optional: the skill `walkr`, `pidesktop`, an artifact server | `prototype`, for the review. `show-me`, without the artifact server. `pr` uses only `pidesktop`, for a screenshot | In `pr` and `show-me`, use the text forms and Mermaid |

Each agent that a skill starts gets its task and the texts in it. They go to the model provider of that agent, which can be another one than yours.

## Plan and find out

- **`context-swarm`**: a scout reads local sources, a researcher reads web sources. The session that runs the swarm checks the facts and writes `DIGEST.md` with the sources and the gaps. When you start a swarm and leave out the model, the thinking level or the count, it asks you to choose a plan. For a swarm inside a task, the coordinator settles the limits with you before it starts the agent.
- **`arena`**: each model answers alone in its own pane. It uses the member rules of `council` and, when facts are missing, `context-swarm`, so install these with `herdr`. It can also give a second opinion on the present approach.
- **`catch-up`**: `-12h`, `-48hrs` or `-7d` starts three scouts for that time. A ticket or a branch follows one thread. `full` adds the scores of the open tickets.
  - In `/catch-up pi astra medium with sonnet5.6 medium context-swarm -48hrs. What changed?`, the worker `pi astra medium` runs the process without a dialog, and the scouts use `sonnet5.6 medium`. Without a worker, the coordinator runs it.
  - A question at the end adds one search of the sources and an answer on the page. The coordinator closes its finished panes and changes only the tickets that you accept. Without Walkr Feedback, it asks through the question tool or in the chat. For a handoff, use `/handoff_coordinator`.
- **`tenant-design`**: reads one tier of your design preferences in the OpenViking folder `viking://user/<user>/memories/preferences/tenant-design/`, through the OpenViking tools of the session. Without OpenViking, it uses its own tables. To compare options, it names the skill `walkr-compare` of the Walkr module. The kit does not install OpenViking or fill that folder.

## Review

- **`council`**: starts three reviewer panes, each with a model of another provider, on one fixed commit. It needs a sign-in for each agent program of its members. A fix council repairs the findings in scope and starts a new round until the council approves.
- **`context-swarm-review`**: starts four scouts, or three without a tracker. It writes to the tracker only what you approve. Its arguments set the scouts and the scope. Walkr Feedback is optional. In Pi, start it with `/context-swarm-review` or `/skill:context-swarm-review`.
- **`ponytail-audit`**: each finding ends with `Proof: verified` or `Proof: inferred`. The kit does not have the other skills and hooks of `ponytail`.

## CI and Git

- **`fix-ci`, `loop-on-ci`**: both read GitHub and Forgejo through `fix-ci/scripts/ci.py`, so install them together. The script needs `gh` with a sign-in for GitHub, and `GITEA_TOKEN` for a private Forgejo repository. A call that asks for a repair allows commits and normal pushes to the named branch, and to no other. The job logs go into a new temporary folder. A log can hold private text.
- **`fix-merge-conflicts`**: compares the result with the automatic merge of Git, so that no change of either side gets lost.

## Texts

- **`technical-writing`, `unslop`**: agents load them on request, and when they write or edit such a document. The skills tell the agent to edit only the documents that you name, and to keep each fact, recommendation, option and doubt. Compare the result with the old text. Your words, exact text, fixed formats and the plain language rules of the kit come first.
- **`sharpen`**: `/sharpen <prompt>` shows the new prompt. Add "run it" or "resubmit" to the same message to have it done. It gets no more rights than your own words give. Type the command first: at the end of a message it is plain text, and works only when the agent finds the skill itself.

## Skills that read your sessions

They read the session files on this computer and change none of them. The agent that runs a skill sends what it reads to its model provider.

- **`skill-doctor`** also runs `git`. It writes its report into a new temporary folder. The report holds excerpts of your sessions: share it only on purpose.
- **`bash-to-skills`** reads the shell calls in the session files of Pi, offline, with `scripts/analyze.py`. It needs `skill-doctor` beside it.
  - It counts script files, inline programs, chains of commands in one call, and plain commands. By fixed counts it recommends one step for each: keep as script, save as script, make a skill, or add to a codemode MCP server.
  - It writes `report.md` and `report.json` into a new temporary folder, or to `--out`, and no other file. The report holds shapes and counts without the values of arguments, and `<redacted>` for a part that looks like a credential. It still names folders and session files: keep it on this computer.
  - It creates no script, skill or tool. `TARGETS.md` gives the steps after you name a candidate. The script folder that it reads is the one of [bash-mode](bash-mode.md).
- **`workflow-from-chats`** proposes a check, a change of a text, a rule, a skill or a memory, and changes nothing before you agree to an item. `scripts/typed_words.py` reads the files offline and keeps only what you typed or chose in a dialog. It needs `skill-doctor`, `catch-up`, `bash-to-skills` and `herdr` beside it. It writes these texts as `words.jsonl` into a new private temporary folder: keep that file on this computer. With "to artifactr", the report also becomes a page in the store of the optional module `servr`.

[DUMMIES reports and their switch](dummies-reference.md) has the facts of `dummies`.
