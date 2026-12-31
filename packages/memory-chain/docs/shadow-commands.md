# Look at the shadow run

Two commands help you judge [the shadow run](shadow-run.md). Run them from the root of the clone. You need Node 24.

## The report of the gate trial

The report shows how often [the gate](shadow-run.md#the-gate-trial) would have started a search, and how often the session did search:

```sh
node packages/memory-chain/scripts/gate-report.mjs [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--sessions <folder>]...
```

The parts in `[ ]` are options. The dates are UTC and both count. Without them, the report takes all days. It reads the lines of the shadow run and your session files, writes nothing, and prints only counts. A wrong option ends the command with 2.

The table has one row for each limit of the probability, 0.30 and 0.50:

- The lines with a probability, and how many reach the limit.
- The lines without an answer.
- For the lines with a probability: whether the session called `memory_find` before the next prompt. A codemode script that only names `memory_find` counts too, the shell command `scripts/search.mjs` does not.

**Where it finds the sessions.** In each folder of `--sessions` and one folder level below it. Without this option, in `~/.pi/agent/sessions`, `$PI_CODING_AGENT_DIR/sessions` and the sessions of each profile below `~/.pi/profiles`.

**Lines that are not linked.** The report takes the prompt of the session that is nearest to the start of the run (`at` minus `totalMs`), at most 10 seconds before or after it. A line without a session ID, a session file or such a prompt counts as not linked.

The limit 0.30 comes from 46 test prompts. The trial is there to check it with real ones.

## The replay

The replay shows, for each prompt of a file that you write, what the shadow run would give, beside the present recall of OpenViking.

Warning: the output holds the prompts and your memories in clear form. Each prompt of the file that [counts](shadow-run.md#which-prompts-count) goes to your OpenViking server, also when the shadow run is off. `bypassSessionPatterns` looks only at the folder in `cwd`. The request of the present recall follows a redirect, so the prompt and the `OPENVIKING_EXTRA_HEADERS`, but not the OpenViking key, can end at another server than yours.

1. Write the sample file. `harness` is `pi`, and `cwd` is the full path of a project folder:

   ```json
   { "prompts": [ { "harness": "pi", "cwd": "/abs/project/folder", "prompt": "..." } ] }
   ```

2. Run the replay:

   ```sh
   node packages/memory-chain/scripts/replay.mjs --sample <file> [--out <file>]
   ```

`--out` names a new file outside each Git repository, in a folder that exists. The command makes it with mode 0600. It refuses a file that exists, a symbolic link, and a folder in a repository, and then writes nothing and ends with another code than 0. When Git cannot run, it checks the folder by its files only and says so. Without `--out`, the result goes to the screen. When a run fails, the file keeps the parts that are ready, and its last line says so.

For each prompt, you see the result and the text of the search, each hit with a label such as `P1.L1`, its score and its source, and the recall of OpenViking. `Useful`, `Unrelated` and `Missing facts:` are empty fields for your own notes. No command reads them.

- A prompt that does not count shows its text, and the reason in place of the results. A sample prompt counts as one of a normal session, also when you start the replay in a task session.
- The recall is that of the Pi module, without a session ID. Each replay starts with a fresh temporary folder.
- The replay reads the sample file only, and asks the gate nothing. Beside `--out`, it writes only into that folder and removes it at the end. After a crash or `SIGKILL`, a folder `memory-chain-replay-...` can stay below `TMPDIR`.
