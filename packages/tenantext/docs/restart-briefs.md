# Restart briefs

A restart brief answers four questions when you come back to a repository: where you left off, what changed, what matters now, and what you can safely do next. Ask your agent for one: the skill `tracker-site` reads, refreshes and stores it.

Each repository has one structured Markdown file, the brief. Its format is [`tracker-brief/1`](../tracker/schema.md). The HTML page is a view that you can make again. Git, issues and the linked sources stay the source of truth.

A suggested path is a proposal. It never gives permission to deploy, publish or pass an approval gate.

## Commands

The tool is a Python package that needs only Python 3.11. Run it in `packages/tenantext`, with the path of your brief for `tracker-brief.md`:

```sh
python3 -m tracker validate tracker-brief.md   # diagnostics; exit 1 on errors
python3 -m tracker render tracker-brief.md out.html
python3 -m tracker handoff tracker-brief.md    # print the stored next-session prompt
python3 -m tracker.refresh status              # where the brief is and what is unfinished; no network, no model
```

## The refresh

The refresh has stages that can resume: checkpoint, collect, prepare, apply, validate, render, store and publish. It never calls a model by itself.

- `collect` sends the token of the file that `TRACKER_ISSUES_TOKEN_FILE` names, else `GITEA_TOKEN`, to the configured issue server.
- `prepare` writes an input packet of at most 32 KiB for a model step in a fresh context, and `apply --synthesis FILE` takes its output.
- When the model step fails, `minimal` builds a brief from scripted facts and labels it as minimal.
- The tool writes the prompt for the next session. A prompt that you edit (`source: requester`) stays after a refresh.
- Publication is opt-in. It sends the page to an artifact service with an idempotency key, and keeps the edit-token receipt with mode 0600 outside Git.

Not verified: writing through the OpenKnowledge project API. The adapter only detects the `ok` CLI, and briefs go to a local file or the pending queue.
