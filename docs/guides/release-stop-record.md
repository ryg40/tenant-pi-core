# Set up the stop record of a release

A stop record lets each person or agent stop the push of a release. Whoever finds a reason writes it into the file `STOP` in the release folder. The publisher runs its own checks before it pushes, so a look before its start is too early. This page puts a small `git` in front of the real one, which looks directly before the push.

It works for `scripts/publish_portable.py`. [The push of Pi Roam](release-roam-core.md) does not use it.

## Write the small git

1. Make a release folder outside each repository. Tell each person and agent of the release its path.
2. Make a second folder that holds nothing else, also outside each repository. Write this text into the file `git` in it, with your two paths:

   ```sh
   #!/bin/sh
   # Each command goes to the real Git; a push goes only when the release folder is there and has no stop record.
   folder='<absolute path of the release folder>'
   if [ "${1:-}" = push ] && { [ ! -d "$folder" ] || [ -e "$folder/STOP" ]; }; then
     echo 'stop record, or no release folder: no push' >&2; exit 1
   fi
   exec '<absolute path of the real git>' "$@"
   ```

3. Make the file executable with `chmod 755 '<absolute path of the small git>'`.

## Try it before the push

Do this once for each release. When `mkdir` or `rmdir` finds a real stop record, do not push. Another wrong result means a wrong path or a wrong script: correct it and do the trial again.

Do steps 1 to 4 in a folder outside each repository.

1. Run `mkdir '<absolute path of the release folder>/STOP'`. The trial record is an empty folder: `mkdir` fails when a real stop record is there, and a person who writes a reason into the trial record gets an error.
2. Run the small `git` as the publisher does:

   ```sh
   python3 -c 'import subprocess, sys; sys.exit(subprocess.call(sys.argv[1:]))' '<absolute path of the small git>' push --dry-run
   ```

   It must print `stop record, or no release folder: no push` and exit 1. Do not start the file from a shell for this trial: a shell also runs a file whose first line is not exactly `#!/bin/sh`, but the publisher passes over that file and finds the real Git.
3. Run `rmdir '<absolute path of the release folder>/STOP'`. `rmdir` never removes a file, so a reason that a person put there stays.
4. Run the command of step 2 again. Now the real Git must refuse with `not a git repository`.
5. Go to the root of the repository, where the publisher runs Git, and run:

   ```sh
   PATH='<absolute path of the folder of the small git>':"$PATH" sh -c 'command -v git'
   ```

   It must print exactly the absolute path of step 2, because the publisher calls plain `git`. A relative folder fails here.

Then go back to step 10 of [the publish steps](release-checklist.md#publish-steps). After the approval, push with the same `PATH=...` in front of the publisher only.
