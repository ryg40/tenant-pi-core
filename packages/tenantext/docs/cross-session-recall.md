# Cross-session recall

Pi keeps the prompts that you type and brings them back in later sessions. In the editor, Up and Down go through the 100 newest ones, and `/recall` searches all of them. The extension sends nothing and makes no model call.

Warning: a password that you paste into a prompt is stored in clear text. Only your user can read the file. See [Delete your prompts](#delete-your-prompts).

## Commands

| Command | Result |
| --- | --- |
| `/recall` | A list of the 200 newest different prompts. The one that you choose goes into the editor. Nothing is sent |
| `/recall <text>` | The same list, with only the prompts that contain this text. Large and small letters from A to Z count the same. While you type, Pi offers 20 matches |
| `/recall-clear` | Asks you, then deletes all prompts from the files of the store. Read [where other copies are](#delete-your-prompts) first |

After the start, the status line shows, for example, `100 recalled`: the number of prompts for Up and Down.

## Delete your prompts

You cannot delete a single prompt. When one holds a password, change the password first: the steps only make the copies fewer. The prompt also went to the model provider and, with a memory module, to [its store or server](../../../docs/guides/privacy-memory.md#memory-modules). Backups keep it too.

Warning: these steps delete all prompts for good, for every Pi profile that shares the store, and the whole conversation in which you typed the password.

1. In that conversation, type `/session`. It shows the file of the session.
2. Close all other Pi sessions. Their Up and Down history keeps the prompts.
3. Type `/recall-clear`, and answer yes. No piece of a prompt stays in the store, also when an earlier kit version cleared it before.
4. Close this session too, and delete its file.
5. Delete the older copies: the folder `~/.pi/agent/cross-session-recall` of an earlier kit version, and `history.json` and `history.json.migrated` in [the folder of the store](#the-store). Without this, a new store can read the prompts again.

A profile with its own `CROSS_SESSION_RECALL_DIR` has its own store: repeat the steps there.

**When another session is open.** `/recall-clear` works too, and the other session goes on and can store new prompts. While the command runs, the other session waits: normally less than a second, longer for a very large store.

- **`Recall history not cleared`:** another session wrote for more than five seconds. Nothing is deleted. Run the command again.
- **`pieces of the prompts can be left in the files`:** all prompts are deleted, but a last step failed, for example because another session read the store. Close the other sessions and run the command again.

## What is stored

The store gets each prompt that you type in the terminal interface of Pi, with the time, the working folder and the session file. Spaces around it go away. It leaves out:

- commands of Pi and of extensions
- empty prompts
- texts of other agents: the start text of a subagent, and a result with `FINAL_COMPRESSED_CONTEXT` and `SUBAGENT_COMPLETE`
- everything in print, JSON and RPC mode

## The store

| Item | Value |
| --- | --- |
| Folder | `CROSS_SESSION_RECALL_DIR`, else `$XDG_DATA_HOME/tenant-pi/cross-session-recall`, else `~/.local/share/tenant-pi/cross-session-recall` |
| File | `history.sqlite3`, with the `-wal` and `-shm` files of SQLite |
| Modes | Folder `0700`, files `0600`. At each start, the extension sets the modes of the folder and of the file |
| Holds for | All Pi profiles of your user. For a profile with its own history, export `CROSS_SESSION_RECALL_DIR` in its start command, with a folder that holds nothing else |
| Limits | None, in number or age. Only `/recall-clear` deletes |

**The store of an earlier version.** At its first start, the default store copies the prompts from `~/.pi/agent/cross-session-recall`. It does this once and only reads that folder. A prompt that an old session adds there later is not copied. A store in `CROSS_SESSION_RECALL_DIR` copies nothing from there. A `history.json` in the folder of the store is read once too, and renamed to `history.json.migrated`.

## If it does not work

| What you see | Cause |
| --- | --- |
| A warning at the start, and `Cross-session recall is off` | The store did not open, for example a broken file or a folder without write access. The editor works, and nothing is stored. Give your user write access, or move a broken store to another folder, and start Pi again |
| `Failed to load extension: No such built-in module: node:sqlite` | This Node has no SQLite. The kit uses Node 24, which has it |
| No command `/recall` after an upgrade | The profile has its own `extensions` list, which the installer keeps. Add `extensions/cross-session-recall/index.ts` |
| Another warning about `history.json`, or about the old store | That import failed. The store works |

A copy of this extension in the Pi agent folder, `extensions/cross-session-recall.ts` or `extensions/cross-session-recall/index.ts`, wins: the one of the kit then does nothing, because two would store each prompt twice. Remove the copy to use the one of the kit from the next start.

A prompt can be missing when Pi crashed before it was written.

## For maintainers

- **Schema.** `inputs` keeps each prompt. `recall_items` has one row for each different text, and `recall_fts` (FTS5, trigram) is its index. A search of one or two characters uses `instr`, a longer one the index and then `instr`.
- **Several sessions.** Each write is one `BEGIN IMMEDIATE` transaction that waits up to five seconds. The wait is set before WAL is turned on, so two sessions can open a new store at the same time.
- **The clear.** One transaction deletes the rows and empties the index with the FTS5 command `delete-all`. A deleted row alone leaves its pieces in the index. Then `VACUUM` writes the file new, and a checkpoint empties the `-wal` file. These two steps wait at most one second each for another session.
- **The old store.** The extension copies the bytes of `history.sqlite3` and its `-wal` into a private folder, reads the copy and removes it, because SQLite would create files beside the original. The markers `old_store_taken_over` and `legacy_json_migrated` in `metadata` keep each import to one time, also when the rename fails.
- **The editor.** At `session_start`, the extension puts its factory on the present one, or on `CustomEditor` of Pi, never on its own. The factory reads the 100 prompts each time it runs, because Pi builds a new editor whenever an extension sets one. With `next-prompt`, that one is on top after the first finished run, in both load orders. Pi removes the editors at `/reload` and at a session change.
- The store opens once in a process, and not again after `session_shutdown`.
- `test/cross-session-recall.test.ts` uses an invented editor. Not verified: the extension in a live terminal with the Pi version of the kit.
