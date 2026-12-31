# Remove pictures from old sessions

Agents save each screenshot inside the session file. `scripts/session_pictures.py` replaces each picture in old Pi and Claude Code sessions by one short line. Words, thinking, tool calls, tool outputs, times, and token counts stay as they are.

The command changes only sessions with no use for 14 days. It keeps the original files until you delete them. No timer starts it.

You need Linux and Python 3.11 or later. The command is one file, so you can copy it to a computer that does not have the kit.

## See what a run would change

Name the folder that holds the sessions. For Pi, it is `<profile>/sessions`. For Claude Code, it is `~/.claude/projects`.

```sh
python3 scripts/session_pictures.py plan <store>
```

`plan` only reads. It prints the number of sessions, files, and pictures by age, and the size before and after. It also prints how many files and pictures stay, with the reason. Add `--list` to see the paths of the files. The list leaves out the files with use in the last 14 days and the files without a picture to replace.

These files stay as they are:

- Each file of a session in which a file is open in a program or has a use in the last 14 days. The subagent files and all other files in the folder of the session count too.
- A file with a line that is no valid JSON.
- A link, or a file with a second hard link.
- A file that this user cannot read or whose owner it cannot keep.

These pictures stay too:

- A picture in an answer to a question, in a message to another agent, or in a result with the address of an artifact page.
- A picture with more fields than the command knows, or at another place of the record.
- A picture in a line that Python cannot write back byte for byte.

## Replace the pictures

Warning: when someone continues a changed session, the model does not see the old pictures. It also loses its thinking after the first replaced picture.

1. Close the programs that use the store, and stop each sync that writes to it. The command cannot see an idle session of Pi, because Pi keeps no file open. It sees the open files of other users only when you start it as root.
2. Start the run in a terminal:

   ```sh
   python3 scripts/session_pictures.py run <store>
   ```

3. Read the plan, and type `yes`. A long run prints its progress each minute. Without a terminal, the command refuses to run unless you add `--yes`.
4. Write down the folder of the run that the command prints. `undo` and `drop` need it.

The folder of the run is in `<store>.removed-pictures`, beside the store. Only your user can open it. It holds the originals in `files` and the record of each step in `record.ndjson`.

Until you delete the originals, the run takes more space on the disk, not less. `plan` prints how much.

The command compares each new file with its original. When a comparison fails, the original stays and the run ends. A run that stops early leaves each session whole, either old or new. When a program writes to a session in the moment of its change, the command keeps both files and prints where they are.

Leave the sync off after the run. A sync from another computer can bring the pictures back.

## Look at a changed session

Open a changed session in the program that you use for it. In place of a picture, you see a line of this form:

```text
[removed: picture image/png, 48213 bytes, sha256 0123456789abcdef]
```

The line holds the type of the picture, its size, and the first 16 characters of its SHA-256 hash. A program can find it with this regular expression:

```text
\[removed: picture [\w/+.-]+, \d+ bytes, sha256 [0-9a-f]{16}\]
```

## Bring the originals back

1. Close the programs that use the store, and stop each sync.
2. Start `undo` with the folder of the run:

   ```sh
   python3 scripts/session_pictures.py undo <run>
   ```

`undo` also works after a run that stopped early, and you can repeat it.

`undo` does not change a session that got new records after the run, that a program has open, or that is not there any more. It also leaves both files when the file of the run is not the original. It prints the path of each one and the place of its original.

`undo` and `drop` refuse when the store has another path than at the run. Move the store and the folder of its runs back first. Do this only when both old paths are free, because a new store at the old path can hold sessions that exist nowhere else.

An original has a number as its name, for example `files/000001`. To find the session of a number, look for the line with this `number` and the state `ready` in `record.ndjson`. Its field `name` is the path in the store.

## Delete the originals

`drop` refuses until 14 days have passed since the run. No option changes that.

1. Open some changed sessions, and make sure that you do not need their pictures.
2. Close the programs that use the store, and stop each sync.

   Warning: after `drop`, no command brings the pictures back.

3. Start `drop`, and type `yes`:

   ```sh
   python3 scripts/session_pictures.py drop <run>
   ```

`drop` keeps the original of each session that is missing, cut off, open in a program, or replaced by another file. It prints their paths. After a complete `drop`, `files` is empty and only the record is left.

## Look at the files that are left

Warning: do not delete the folder of the run while a file is left in `files`. A file there can hold records that exist nowhere else.

When `undo` or `drop` names a file, close the program that has the session open, and start the command again. Then compare each file that is still there with the session of its number:

- `<number>` is most often the original of a session that has new records, or that is missing, cut off, or replaced. It can also be a file that a program put in the place of the session.
- `<number>.written-by-a-program` is a file that a program wrote while the command changed the session.
- The command did not make a file with any other name. Delete it only when you know where it comes from and do not need it.

Warning: never put a file from `files` over a session that is there. The session can hold newer records that exist nowhere else. Leave it as it is.

You do not have to save a file when you need neither its pictures nor a record that only this file holds. Delete it then. When you need something from it, save the whole file first:

1. Copy it under a new name to a private folder outside of the store and outside of the folder of the run. Only when the session is missing can you copy it to the path of the session instead.
2. Compare the copy with the file in `files`. Delete the file in `files` only when both are the same.

Delete the folder of the run only when nothing is left in `files`.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | The command is done. |
| 1 | A check failed, or `undo` or `drop` left a file as it was. |
| 2 | The command refused, or the input was wrong. No session changed. |
