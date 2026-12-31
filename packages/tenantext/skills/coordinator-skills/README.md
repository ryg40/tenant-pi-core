# Coordinator skills

These skills help an agent that plans and coordinates work with you: planning, reviews, research, CI, texts and reports.

[What each skill needs, reads and writes](../../docs/coordinator-skills-reference.md) has the tools, the files and the limits. [Maintain the coordinator skills](../../docs/coordinator-skills-maintenance.md) has the rules for a change.

## Start a skill

Ask in plain words, for example "review this branch with three models", or type its command:

- In Pi, `/skill:<name>` starts each skill. These also have a short command: `/arena`, `/bash-to-skills`, `/catch-up`, `/context-swarm`, `/context-swarm-review`, `/council` and `/sharpen`.

A skill with the mark * starts only when you type its command.

## Choose a skill

### Plan

| Skill | What it does | Use it when |
| --- | --- | --- |
| `grilling` | Asks you one round of questions after another about a plan, a decision or an idea | You want to test your thinking before the work starts |
| `grill-me` * | The same interview, by command | You want to start it yourself |
| `wayfinder` * | Plans a large piece of work as a map of decision tickets, and settles them one at a time | The work is larger than one session |
| `to-spec` * | Makes a spec from the conversation and publishes it as an issue | The plan is agreed |
| `to-tickets` * | Splits a plan or a spec into tickets, each with the tickets that block it | The spec is ready for work |
| `prototype` | Builds a prototype to throw away | You want to see whether a state model, a logic or a UI feels right |
| `domain-modeling` | Sharpens the terms of a project in `GLOSSARY.md`, and records decisions (ADR) | Words are unclear, or you write a glossary or an ADR |
| `tenant-design` | Picks the library for a UI component in React, Svelte or GPUI, and names sources for a style | You build an interface |

### Find out

| Skill | What it does | Use it when |
| --- | --- | --- |
| `research` | Answers a question from primary sources, as a comment on the ticket | You need facts from documents or an API |
| `context-swarm` | Gathers facts about one subject with several read-only agents, and checks them in one digest | You need facts from code, session files or the web |
| `arena` | Gives one open question to several models and joins the best parts | You want a plan, a design, ideas, a decision or a second opinion |
| `catch-up` * | Walks you through the changes since your last message, and the next steps | You come back to a project |
| `show-me` * | Explains the present subject with diagrams and sketches | You want to see it |

### Review

| Skill | What it does | Use it when |
| --- | --- | --- |
| `council` | Gets three independent reviews of one change, plan or release from three model providers, and checks each finding. As a fix council, it also repairs and reviews again | Work is finished and you want a review |
| `context-swarm-review` * | Compares each map and ticket with what is built, and judges the growth of the scope | Tickets and code may have drifted apart |
| `ponytail-audit` | Reports bugs, security holes, load, missing tests, slow code and code to delete. It changes no code | You want one report about a folder, a package or a repository |

### Repair and finish

| Skill | What it does | Use it when |
| --- | --- | --- |
| `fix-ci` | Repairs one failed CI check on a known commit | One check is red |
| `loop-on-ci` | Watches a branch, and on request repairs until each required check is green | You wait for CI |
| `fix-merge-conflicts` | Resolves a stopped merge, rebase, cherry-pick or revert and shows that no change got lost. It pushes nothing | Git stopped with a conflict |
| `deslop` | Removes AI slop from the changes of the branch and keeps the behavior | The code of a branch is done |
| `pr` | Writes a merge record or the text of a pull request | You merge |

### Write

| Skill | What it does | Use it when |
| --- | --- | --- |
| `technical-writing` | Writes or rewrites a document for people: first its kind, then clear sentences | You need a README, a guide or an RFC |
| `unslop` | Removes the typical patterns of AI writing from a text and keeps each fact | A page sounds like AI |
| `writing-for-agents` | Gives the rules for a skill, an `AGENTS.md` or a `CLAUDE.md` | An agent will read the text |
| `sharpen` * | Rewrites your prompt so that it goes deeper, not bigger. With "run it", the agent also does it | You want more from one prompt |

### Learn from sessions

| Skill | What it does | Use it when |
| --- | --- | --- |
| `dummies` * | Ends the replies of a coordinator with a short report for a junior developer (routine steps can share one), and keeps a session log | You want to see results and your next actions. [Turn DUMMIES on or off](../../../../docs/guides/dummies.md) |
| `retro` * | Looks back at sessions and proposes changes of rules, checks and tools | Sessions went badly, or a long work ended |
| `skill-doctor` | Grades your skills from your session files | You want to know which skills work |
| `bash-to-skills` | Finds shell work that agents repeat, and recommends what to package | The same commands come again and again |
| `workflow-from-chats` | Finds your lasting preferences in recent chats, and proposes where to keep each one | You correct agents in the same way again and again |

The skills [for OpenKnowledge](../knowledge-skills/README.md) are a component of their own.

## Install

A kit profile needs no step: the core install loads each skill.

To have them in each Pi session of your user, also outside a kit profile, run this in the clone. It replaces a link that has the name of a skill:

```sh
packages/tenantext/skills/coordinator-skills/install.sh
```

- The script links each skill into `~/.pi/agent/skills/` when `~/.pi/agent` exists.
- A real file or folder stays, with the line `skipped: <path> exists and is not a link`. Move that copy away, then run the script again.
- The links lead into the clone. After you move the clone, run the script again. You can repeat it at any time.
- `COORDINATOR_SKILLS_HOME` in front of the command names another home directory, for a test.

Then start a new session, or run `/reload` in Pi.

After an update of the kit, run the script again. It removes nothing: delete old links `get-status` and `off-the-rails` in the skill folders of your agent programs yourself. `catch-up` and `context-swarm-review` replace them.
