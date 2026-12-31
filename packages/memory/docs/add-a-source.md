# Add a source to the memory viewer

These steps connect [the memory viewer](../README.md) to a memory system. You need the viewer from [its install](../README.md#install).

## Add a source

1. Make the folder for logins, and the settings file when it is missing. When `XDG_CONFIG_HOME` is an absolute path in the environment of servr, write that path in place of `~/.config` in all steps.

   ```sh
   mkdir -p ~/.config/tenant-servr/memory-secrets
   chmod 700 ~/.config/tenant-servr/memory-secrets
   ```

   Warning: `cp` replaces a settings file that you have. Run these two commands only when `~/.config/tenant-servr/memory-sources.json` does not exist, from the root of the clone:

   ```sh
   cp packages/memory/config/sources.example.json ~/.config/tenant-servr/memory-sources.json
   chmod 600 ~/.config/tenant-servr/memory-sources.json
   ```

2. Open the settings file. Delete each example entry that you do not use: its names and addresses are invented.
3. Write the entry of your system into the list `sources`. In a file with other entries, add only this entry and keep the others. Its page has an example, the fields and what the viewer sends: [OpenViking](sources/openviking.md), [okknow](sources/okknow.md), [LLM Wiki](sources/llm-wiki.md), [Hermes](sources/hermes-memory.md) or [AgentCore Memory](sources/agentcore.md).
4. For OpenViking or okknow, write the login into its own file with a text editor, for example in `~/.config/tenant-servr/memory-secrets/`. Then run `chmod 600` on that file. The settings file names the path of this file.
5. Start servr again, because a running server keeps the old settings. A plain `servr off` also stops the live Walkr server. As a user service, servr has [its own commands](../../servr/docs/user-service.md#stop-and-restart-the-service).

   ```sh
   servr off --keep-walkr
   servr start
   ```

6. Open `/memory/`. The table shows one row for each source. `Live` means that the last read worked. `On request` is normal for AgentCore.

## The settings file

The file is JSON with one list, `sources`. These fields are the same for each source:

| Field | Meaning |
| --- | --- |
| `type` | The system: `openviking`, `okknow`, `llmwiki`, `hermes` or `agentcore`. Required |
| `id` | A name of your choice, unique in the file: at most 40 lowercase letters, digits and `-`, with a letter or digit first. Default: the type |
| `mode` | `live` reads the system and is the default. `sample` shows sample data for this source. `off` leaves the source out |
| `name` | The name on the page |
| `description` | A sentence for the page of the source |
| `refreshSeconds` | How long the viewer uses what it read. After that time, the next request reads again. No timer runs |

- The file must be a regular file of your user, and no other user can have access to it (mode 0600).
- It holds no password, key or token. A filled field with such a name, for example `apiKey`, `token` or `password`, stops the viewer. Name the path of a file, or for AgentCore the name of a sign-in profile. The viewer takes no login from a variable of your shell.
- Write each path in full, from `/`. The viewer does not replace `~`.

## When a source shows an error

Look at the state and the message in the table of `/memory/`. The other sources keep working. **Read again** does not ask AgentCore. For the other sources, it uses what the viewer read until `refreshSeconds` is over, also after a failed read of local files.

| State | Meaning |
| --- | --- |
| `Error` | The viewer has no data of this source |
| `Stale` | The last read failed. The page shows the data of the read before it |
| `Live` with the note Partial count | An OpenViking source has more files than the viewer read |
| `Empty` | The read worked and found nothing |

| Message | What to do |
| --- | --- |
| The source is not configured correctly. | Compare the entry with the example on the page of the source, then do step 5 of [Add a source](#add-a-source) |
| No credential is available for this source. | Check the file with the login: the right path, your own file, mode 0600, not empty, and `user:password` for okknow. For AgentCore, renew [the sign-in](sources/agentcore.md#sign-in) |
| The service denied the read. | The server refused the login, or this login cannot read there. Correct it. After a change of an okknow login, start servr again |
| Not found. | For OpenViking, a root in `roots` does not exist. Correct its address |
| The service is not reachable. | Check the address in the entry and the server. A redirect also gives this message |
| The source did not reply before the deadline. | The page waits at most 12 seconds for a read, also with a larger `timeoutMs`. Try again: the viewer can finish a long read after the message |
| The service returned an invalid reply. | Check that the address belongs to this kind of server |
| The source directory is not available. | The folder of the entry does not exist. Correct the path |
| The read failed. | For local files, check that your user can read the folder and its files, and for Hermes that the database is not damaged. For a server, look into its log |

**The whole page says "The memory viewer did not start".** The settings file has a mistake, and the sentence names it: another mode than 0600, text that is not JSON, a password in the file, an unknown type, or an `id` that occurs twice. Correct the file and wait 10 seconds. Then load the page again.

## Sources of local files

This holds for LLM Wiki, Hermes, and okknow with `"access": "files"`. The viewer reads the files at its start and keeps their text in memory only. After `refreshSeconds`, the next request starts a new read in the background and still shows the old data.

- **A page is missing.** The viewer leaves out a file or a folder that your user cannot read, and a file that leads out of the source folder. The details of the source say how many, without names. The files in a skipped folder have no count.
- **A page is old.** When a program changes a file and keeps its size and its time, the viewer does not see the change until servr starts again.
- **A file changes while the viewer reads it.** That read fails, and the source shows `Stale` until the next one.
- **All files are unreadable.** Then the read fails too. For Hermes, readable rows of the database are enough.

| Limit | Value |
| --- | --- |
| Markdown files of one source | 25,000. For LLM Wiki, each `index.md` counts too |
| Size of a file | 2 MiB (2,097,152 bytes). A larger one shows a notice in place of its text, or in okknow no text |
| Entries on one page of a folder | 200 |
