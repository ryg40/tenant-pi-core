# The Travelr page

Travelr shows the progress of your work across repositories: your sessions, the initiatives and their workstreams, and the open issues. It takes each session with at least two messages of yours, except those that the kit started for a task. The page `/travelr` only reads. Travelr writes nothing to your issue tracker. [Travelr records and page data](travelr-records.md) has the files, the record rules, and the settings.

## Where the data comes from

1. At the start of an agent session, the kit runs `servr travelr job` in the background. It writes a job for each earlier session of the same repository, unchanged for 5 minutes.
2. `servr travelr run` processes each job with a model and updates `~/.local/state/tenant-servr/travelr/page.json` (below `$XDG_STATE_HOME` when that variable holds an absolute path).
3. The page shows that file. Before the first session is processed, it says "No session is processed yet." A broken file gives one line that names its path.

[The privacy guide](../../../docs/guides/privacy-services.md#travelr) says what a job holds, which model provider gets it, and how to switch it off.

## Read the page

- The classic page shows the latest sessions, each initiative with a tree of its paths, stale issues, drafts, and a card for each repository.
- [The app page](app-pages.md) groups the sessions by day in UTC. Its pin lists the repositories whose last update failed, and the open issues that a merge seems to have finished. A stage of a workstream alone does not put an issue there.
- Choose an initiative to see its path from the initiative to the workstreams and issues. A session selects a named initiative only when exactly one initiative has that successful session as the source of its latest milestone.
- The page of a repository puts the next steps first. **Now** has the open issues with a merged mark or a draft. **In flight** has the work in progress. **Up next** has plans, ideas, and the other open issues. An issue in several workstreams counts as in progress first. The matrix keeps all links, also of closed issues.
- The numbers of issues describe the saved data, not a new look at the tracker. After a failed refresh, the page names the time of the last good read. Without issue data, it says so.

Each text of the data goes into the page as text. A link works only when it starts with `https://`, `http://`, or one `/`.

## The commands

| Command | What it does |
| --- | --- |
| `servr travelr job --harness pi --cwd <dir> [--session <id>] [--transcript <file>]` | Writes the jobs of earlier sessions. The start of a Pi session runs it. |
| `servr travelr put FILE`, or `put -` | Takes one job from a file or from standard input and starts `run`. |
| `servr travelr jobs` | Lists the waiting and the failed jobs. |
| `servr travelr run [--max N]` | Processes the waiting jobs, refreshes the issues that are due, and makes drafts within the limits of model calls. |
| `servr travelr retry <sessionKey>` | Processes one failed session again. |
| `servr travelr issues` | Reads the configured trackers now. |
| `servr travelr drafts` | Prints the proposed tracker updates as JSON. |

With [a remote store](remote-store.md), `job` sends each job over SSH, only to the computer that the setting named when the job was made. `drafts` reads from that computer. `servr --here travelr drafts` uses this computer for one call.

[The command line](travelr-records.md#command-line) has the output and the exit codes.

### Start Travelr by hand

A job goes to the provider of your model, with the start of each of your messages. [The privacy guide](../../../docs/guides/privacy-services.md#travelr) says what else is in it.

With [a remote store](remote-store.md), step 1 also sends each older job that waits for that computer, even without a new session.

1. In the repository of the sessions, run:

   ```sh
   servr travelr job --harness pi --cwd "$PWD"
   ```

   It takes at most 3 [sessions that get a job](travelr-records.md#which-sessions-get-a-job). When it stores a new job, it also starts `run` in the background. With a remote store, it sends the jobs there. A failure of SSH gives no message, so first look into [the folder of the waiting jobs](#a-job-that-does-not-go-out) on this computer: a job that did not arrive is still there. The next steps are for the other computer.
2. Run `servr travelr jobs` to see what waits or failed. An empty list means only that this computer has no waiting or failed job.
3. When jobs still wait, run `servr travelr run`. It prints one line for each job. `busy` means that another run works.
4. For a failed session, run `servr travelr retry <sessionKey>` with the key from step 2.

## Set up Travelr

The settings are under the key `travelr` of [the configuration file](settings.md), `~/.config/tenant-servr/config.json` (below an absolute `$XDG_CONFIG_HOME`). Add them by hand, and keep the other keys. [The runner settings](travelr-records.md#runner-settings-configjson) has each key with its limits. A change counts at the next run. With a remote store, the runner is on that computer, so set it up there.

### Choose the model

The default is `openai-codex/gpt-6-luna` with the login of Pi. With the `pi` command of the kit, that is the profile that `~/.local/bin/pi` points to. A plain Pi uses `PI_CODING_AGENT_DIR` when it is set, else `~/.pi/agent`. When that profile has the login, you need no setting. Else choose one of these:

- **A login in another folder.** Sign in with `/login` in Pi, and name the folder of that profile in full. The `pi` command of the kit replaces this folder, so also name the Pi program, from the last line of `~/.local/bin/pi`. With a plain Pi, leave out `piCommand`:

  ```json
  {"travelr": {"piAgentDir": "/home/user/.pi/profiles/tenant-pi", "piCommand": "/home/user/.local/share/tenant-pi/pi-1.12/bin/pi"}}
  ```

- **A model of a gateway.** Name the model, and in full the extension that knows its provider:

  ```json
  {"travelr": {"model": "litellm-codex/codex-auto/luna", "piExtensions": ["/path/to/tenant-pi/packages/tenantext/extensions/codex-accounts/index.ts"]}}
  ```

  Export `TENANTEXT_LITELLM_BASE_URL` and `TENANTEXT_LITELLM_API_KEY` in the shell in which you start the agent, because the start of its session starts the runner. A run that you start by hand needs them in its own shell. On the computer of a remote store, the runner gets only the variables that a command over SSH has there.

### Read the issues of a tracker

This works only with a tracker that has the API of Forgejo or Gitea.

Travelr sends the token only to the address of the tracker that you name, and only with `GET`. The titles and the start of the texts of issues then go to the provider of your model.

1. In your tracker, make a token that can only read the issues. Whoever has it can read what it opens.
2. Create an empty file that only you can read, then write the token into it with an editor, as its only text. When the file exists already, leave out the command, because it empties the file. With `XDG_CONFIG_HOME`, the path is `"$XDG_CONFIG_HOME/tenant-servr/tracker-token"`:

   ```sh
   install -m 600 /dev/null ~/.config/tenant-servr/tracker-token
   ```

3. Name each repository with its address. The name is the folder name of the main checkout. An address in the wrong form stops each run of Travelr, so do step 4 at once. With a wrong name in a right address, only the read of the tracker fails, and step 4 prints `failed`:

   ```json
   {"travelr": {"trackers": {"example-repo": {"api": "https://tracker.example/api/v1/repos/org/example-repo"}}}}
   ```

4. Run `servr travelr issues`. It prints `ok` for each repository that it read. A repository shows only after its first processed session.

To turn off the model calls that check issues and write drafts, set `issueJobCallsPerRun` to `0`. The numbers and titles of up to 40 open issues still go to the model with each session of that repository.

### A job that does not go out

With a remote store, a job goes only to the computer that `remote` named when the job was made. `artifactr setup` prints how many jobs wait for another or an unknown computer, in `~/.local/state/tenant-servr/travelr/outbox/` (below an absolute `$XDG_STATE_HOME`).

- To send a job that has no file `<name>.remote`, write the destination into that file, exactly as in `remote`. The job, with the start of your messages, then goes to that computer at the next start of a session.

Warning: Travelr does not make a deleted job again, because the session counts as seen.

- To drop a job, delete `<name>.json` and `<name>.remote`.

## The reads

The JSON reads are below `/api/v1/travelr/` and follow [the rules of the reads](routes.md#the-data):

| Read | Answer |
| --- | --- |
| `summary` | The counts, the initiatives, the repositories, and the first 8 sessions |
| `sessions` | 50 sessions. `cursor` takes the value `next` of an answer, or `sessionsNext` of the summary |
| `repos/<name>` | One repository |
| `initiatives/<id>` | One initiative and its tree. The ID `unsorted` names the rest |
| `stale-issues` | The stale issues and their number for each reason |
| `proposals` | The proposed tracker updates |

Without `page.json`, they answer 404 with the code `NO_DATA`. A broken file gives 503 with the code `BAD_DATA`.
