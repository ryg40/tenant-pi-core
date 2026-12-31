# Set up OpenViking

The `openviking` module sends each turn of your sessions to an OpenViking server and recalls memories from it before each prompt.

`<clone>` is the folder of the kit repository. `install.sh` does not offer the module.

## What you need

- **A server** with `viking://~` home alias support. The kit starts none.
- **A user or admin key**, not a root key, or no tool appears. The kit writes no settings and no credential for the module. To connect without the file `~/.openviking/ovcli.conf`, export `OPENVIKING_URL` and `OPENVIKING_API_KEY` in the shell that starts Pi.

## Add openviking

Warning: installing the module at all is capture to a remote store. Keep `captureToolResults` off unless you accept the transfer of tool output.

1. Do [add a module with `pi install`](pi-install-modules.md) for `openviking`. It prepares the dependencies of the package. Do not start Pi yet.
2. Check the address, because each turn goes there. Run this in the shell that will start Pi, with the same variables. It sends nothing:

   ```sh
   node -e 'import(process.argv[1]).then(m => { const c = m.resolveConnection("pi"); console.log("turns: " + c.baseUrl + "\ntools: " + c.mcpUrl) })' "<clone>/packages/openviking-pi/shared/credentials.mjs"
   ```

   When it prints another server than yours, do not start Pi. The row "Credentials" of [the OpenViking facts](memory-reference.md#openviking) says which variable or file decides.
3. Start Pi.

An older version read a `config.json` beside an installed copy. This version does not. To keep a choice from it, move the value to the `plugin.pi` section of `~/.openviking/ovcli.conf`.

## Send tool results too

With `captureToolResults: true`, each tool part goes to the server, capped at `captureToolMaxChars` characters (default 1000000), and the server stores larger output outside the session. Not measured (gap `capture_cost_unmeasured`): the growth of session storage and the effect on memory extraction.

For one start, put a variable in front of the start line, for example `OPENVIKING_CAPTURE_TOOL_RESULTS=true`.

## Text that waits for OpenViking

When the server cannot be reached, the module stores the text of the session on the disk and sends it at a later start.

- **One destination.** Text that waits goes only to the destination it was made for: the server address, the account, the user and the auth mode of the connection. Each destination has its own folder, `~/.openviking/pending/to-<16 characters>/`. `OPENVIKING_PENDING_DIR` moves the folder `pending/`.
- **After a change of the server, the account, the user or the auth mode.** The old text stays on the disk and the new destination does not get it. When you set the old destination again, its text goes out at the next start. Another spelling of the address, such as `localhost` for `127.0.0.1`, is another destination.
- **After a change of the key alone.** The kit stores no key and no hash of a key, so it cannot see this change. If the new key belongs to another user, also set `account` and `user`, or delete the waiting text first.
- **Age limit.** The first start with OpenViking on after 7 days (`OPENVIKING_PENDING_TTL_DAYS`) removes old text for another destination. With no such start, the text stays longer. For the present destination, a start first sends at most 50 files (`OPENVIKING_PENDING_REPLAY_LIMIT`). Directly after it, each file over the age limit goes, also one that was not tried or that failed. To lose none, start once with [larger limits](#send-the-text).

### Text from before the update

An older version kept this text directly in `~/.openviking/pending/`, in files that end in `.json`. A file that ends in `.processing` is left from a send that stopped in between. These files do not say which server they were made for, so the kit does not send them. The first start with OpenViking on removes those over the age limit.

Another OpenViking plugin on this computer can use the same folder: some of the files can be its files, and it can still send all of them.

The commands use the folder in `OPENVIKING_PENDING_DIR` when it is set.

#### Save the text

Do this before you pull the update. If you pulled already, do it now, before you start an agent.

1. First let each Herdr wait finish that is not in the task ledger, because closing its session ends it. Then close all Pi sessions on this computer: an open session can add, move or remove files. Start no agent until you have sent or deleted the text.
2. List the files that wait, and note their number:

   ```sh
   (cd "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}" &&
     find . -maxdepth 1 -type f \( -name '*.json' -o -name '*.processing' \))
   ```

   When it lists nothing, or the folder does not exist, no old text waits. Leave out all the steps below, and keep the sessions closed until the pull is done.
3. Copy the whole folder to a new place:

   ```sh
   mkdir -m 700 "$HOME/openviking-waiting-copy" &&
     cp -Rp "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}/." "$HOME/openviking-waiting-copy/" &&
     diff -r "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}" "$HOME/openviking-waiting-copy" &&
     echo "copy complete"
   ```

   Go on only when it prints `copy complete`. The copy holds text of your sessions, so keep it private.

If the update sent you here, go back to it now.

#### Send the text

Do this after the update, with all sessions still closed.

If an agent started after you made the copy and before you began this section, files can be missing. Do this only then, and never for a second try after step 5:

1. Compare the copy with the folder. The lines `Only in` with the name of the copy show the missing files:

   ```sh
   diff -rq "$HOME/openviking-waiting-copy" "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}"
   ```

2. Find out whether they were deleted or sent. An older version of the kit or another OpenViking plugin can have sent them, and a file that you send again is stored twice.
3. When none was sent, run `cp -Rpn "$HOME/openviking-waiting-copy/." "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}/"`. It brings back all missing files and replaces none. When some were sent, copy back only the others, one by one.

Then send the text:

1. Make a new folder for the files that you hold back, one time:

   ```sh
   mkdir -m 700 "$HOME/openviking-not-sent"
   ```

   When it exists already, it is from an earlier time. Give the old folder another name first, then run the command again.

   All the files that you send must belong to the server, account and user of your present connection. Move each other file out, with its name in place of `<file>`:

   ```sh
   mv -n "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}/<file>" "$HOME/openviking-not-sent/" &&
     [ ! -e "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}/<file>" ] && echo "moved"
   ```

   Go on only when it prints `moved`. Otherwise the file is still in the live folder and will be sent.

2. A `.json` file can have reached the server too, when only its answer got lost, and the kit cannot see this: when you do not want a double text, look on the server first and hold back each file that is there already, as in step 1.

   Decide also about each `.processing` file. Its text can have reached the server already, and then a second send can store it twice. First move each one that you do not want to send out of the folder, as in step 1. Do not leave it there: the kit gives it the end `.json` again after 10 minutes, and another plugin can then send it. This command renames all the others, so that they are sent:

   ```sh
   (cd "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}" &&
     find . -maxdepth 1 -type f -name '*.processing' -exec sh -c 'mv -n "$1" "${1%.processing}.json"' sh {} \;)
   ```

   Run the list command in step 2 of [Save the text](#save-the-text) again. When it shows nothing, no file is left to send: leave out steps 3 to 7. Step 8 then finds no log to delete.

3. In the clone, with the same `OPENVIKING_*` variables as Pi, show the folder of the connection. The section "Recent activity" names it. Keep `--json`, because the report prints parts of the API keys without it.

   ```sh
   node packages/openviking-pi/scripts/ov-memory-doctor.mjs --offline --json
   ```

   With the kit, the command ends with an error (exit code 1) and one failure under "Plugin install": `the extension is not installed where pi discovers it`. This is expected, because the kit loads the extension from the clone. Install nothing for it, and go on when "Recent activity" names the folder. If it also says that nothing listens on the port of your server, start the server before step 5.

4. Move the files into that folder. Put its name, `to-` and 16 characters, in place of `<folder>`:

   ```sh
   (cd "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}" &&
     mkdir -p -m 700 "<folder>" &&
     find . -maxdepth 1 -type f -name '*.json' -exec mv -n {} "<folder>/" \;)
   ```

   Now the list command in step 2 of [Save the text](#save-the-text) must show nothing. `mv -n` replaces no file, so a file that it still shows has the same name as another one. Move it out of the folder, as in step 1.

   Warning: a start without the variables of step 5 sends at most 50 files. Then it deletes each file over the age limit, also one that it did not send.

5. Start Pi one time in the clone with this line, or with your own start command in place of `pi`. The capture must be on. The first three variables let this start send all files and delete none for its age or its failed tries. The last two write a log. It holds no key and no text of your sessions, but it can hold session IDs, addresses of memories and error messages of the server, so keep it private.

   ```sh
   OPENVIKING_PENDING_TTL_DAYS=36500 OPENVIKING_PENDING_REPLAY_LIMIT=1000000 OPENVIKING_PENDING_MAX_RETRIES=1000000 OPENVIKING_DEBUG=1 OPENVIKING_DEBUG_LOG="$HOME/openviking-send.log" pi
   ```

6. Leave Pi open. In a second terminal, look for the result. The line comes when the send has ended:

   ```sh
   grep replay-done "$HOME/openviking-send.log"
   ```

   All is sent when `replayed` is the number of files that you moved, and `failed`, `skipped` and `deferred` are 0. After more than one start, add up the numbers of `replayed`, and look at `failed` and `deferred` only in the last line.

   - **No line.** The send still runs, the server did not answer, or the capture is off. When no line comes, quit Pi, correct the cause and do step 5 again. A send that you stopped writes no line either. The sum of `replayed` can then be too small, and step 7 shows what is left. When it shows a `.processing` file, wait 10 minutes before the next start.
   - **`failed` or `deferred` is not 0.** These files are still in the folder. Quit Pi, correct the cause, for example a server that is off, and do step 5 again. Each start adds one line. A failed text can have reached the server when only its answer got lost, so a new try can store it twice. Start no other agent before all is sent.
   - **`skipped` is not 0.** The server refused these texts, and they are gone from the folder. Only the copy has them.
7. List what is left in all folders:

   ```sh
   find "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}/" -type f \( -name '*.json' -o -name '*.processing' \)
   ```

   A file in your `<folder>` was not sent. A file in another folder `to-...` waits for another server or user.
8. When all is sent, quit Pi and start your agents as usual. Delete the copy and the log when you need them no more:

   Warning: this deletes the last copy of each text that the server did not take.

   ```sh
   rm -r "$HOME/openviking-waiting-copy" "$HOME/openviking-send.log"
   ```

   If you moved files out in step 1, 2 or 4, also delete `$HOME/openviking-not-sent` when you need them no more.

#### Delete the text instead

Warning: this deletes the text for good, also waiting text of another OpenViking plugin.

```sh
(cd "${OPENVIKING_PENDING_DIR:-$HOME/.openviking/pending}" &&
  find . -maxdepth 1 -type f \( -name '*.json' -o -name '*.processing' \) -exec rm {} +)
```

If you made a copy, delete it too: `rm -r "$HOME/openviking-waiting-copy"`.

### Remove OpenViking

To remove OpenViking, see [Remove a memory](../memory-modules.md#remove-a-memory). The memory on the server and the waiting text stay.
