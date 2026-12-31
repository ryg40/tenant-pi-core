# Mirror (optional)

The mirror shows the Compare sessions of several computers on one read-only page, also when their own Walkr servers are stopped. A script copies the sessions into one folder, the mirror root, and a small server shows that folder.

No installer sets it up, on Linux or on macOS. Each clone of the kit has it as the directory `packages/walkr/mirror`, and you start it by hand, in a service or in a container.

Warning: the mirror has no login. Each program that reaches the port can read each session. Keep it on `127.0.0.1`, or put it behind a proxy that asks for a login.

## Set it up

You need Node 20.19 or later, and `rsync` on each computer (2.6.9 or later, or openrsync on macOS). A computer that you name as `host:` needs SSH access. Run the commands in the root of the clone. Replace `/srv/walkr-mirror`, the names and the homes with your own.

To show only the sessions of this computer, skip steps 1, 2 and 5, and leave out `HUMAN_REVIEW_COMPARE_ROOT` in step 3.

1. Choose a new folder for the root. The user of the server must own it. The script makes the folder when it may, and gives it the mode `0700` at each run.
2. Copy the sessions into it:

   ```sh
   packages/walkr/mirror/sync.sh /srv/walkr-mirror server=/home/me desk=desk.example:
   ```

   Each argument after the root is `NAME=HOME`: a name for the notes of the script, and the home directory of that computer. `desk.example:` is the home on the computer `desk.example`.
3. Start the server:

   ```sh
   HUMAN_REVIEW_COMPARE_ROOT=/srv/walkr-mirror HUMAN_REVIEW_PORT=4810 node packages/walkr/mirror/server.js
   ```

4. Open `http://127.0.0.1:4810/`. This address stays the same after a restart.
5. Run the script of step 2 from a timer, for example each minute, with the full path of `sync.sh`. A new session shows after its next run.

### In a container

Do steps 1 and 2 first. The image runs as the user `node` (1000), and that user must own the root. When root runs the script, put `WALKR_MIRROR_OWNER=1000:1000` in front of it. The build needs the npm registry.

Warning: keep `127.0.0.1:` in front of the port, because the page has no login.

```sh
cd packages/walkr
docker build -f mirror/Dockerfile -t walkr-mirror .
docker run --read-only -v /srv/walkr-mirror:/mirror:ro -p 127.0.0.1:4810:3000 \
  -e HUMAN_REVIEW_ALLOWED_HOSTS=127.0.0.1:4810,localhost:4810 walkr-mirror
```

Inside the container, the server listens on port 3000. So the port that you open, `4810`, must be in `HUMAN_REVIEW_ALLOWED_HOSTS`.

## The page

- Sessions that need a pick come first, each group with the newest session first. The list starts with up to 20 rows and has a search field. A session shows its options, its result and its outcome.
- A row does not name its computer.
- You cannot pick, archive, restore or delete here. Do it on the Walkr page of the computer that made the session. The server accepts only GET, and answers each write with `403` and the code `READ_ONLY`.
- The server writes nothing, so the root can be a read-only mount.
- `/health` answers `{ "ok": true }`.

## Variables of the server

| Variable | Use | Default |
| --- | --- | --- |
| `HUMAN_REVIEW_COMPARE_ROOT` | The mirror root | `~/.local/.walkr/compare`, the sessions of this computer |
| `HUMAN_REVIEW_PORT` | The port | A free port |
| `HUMAN_REVIEW_BIND` | The listen address | `127.0.0.1` |
| `HUMAN_REVIEW_ALLOWED_HOSTS` | More names for the Host header, as exact `name:port`, separated by commas | None |
| `HUMAN_REVIEW_APP` | `1` shows [the app page](../docs/server.md#turn-the-app-page-on-or-off), `0` the classic page | The key `appPages` of the servr config |

The server refuses a Host header that is not a loopback name with its own port and not in `HUMAN_REVIEW_ALLOWED_HOSTS`. So a proxy sends a name of that list, or `127.0.0.1:<port>`.

The image sets `HUMAN_REVIEW_APP=1` and builds the app page. When that build fails, the image shows the classic page.

## Rules of the copy

- **What is copied:** from each home `.local/.walkr/compare/sessions`, to `<root>/sessions/<session-id>/session.json`. The script never copies `server.json`, `server.lock`, a token, a temporary file, the archive or a record of a retired mode. For a computer with another `HUMAN_REVIEW_COMPARE_ROOT`, use a link or your own copy step.
- **Nothing is deleted.** A session that you archive or delete on its computer later stays on the mirror. To take it away, remove its folder from `sessions/` of the root by hand. A changed session replaces its copy.
- **Modes and owner:** directories get `0700` and files `0600`, because the server reads only these. `WALKR_MIRROR_OWNER` sets the owner. Only root can use it.
- **The exit code** is 0 also when a computer has no sessions yet (`rsync` exit 23 or 24): the script prints a note. It is 1 when a computer does not answer, and the other copies stay. It is 2 for a wrong call or without `rsync`.
- **The old form** `sync.sh DEST_ROOT SOURCE_COMPARE_ROOT...` still works: an argument without `=` is a Compare root. A root that is gone gives exit 1.
- A session id has its time and a random part, so sessions of two computers do not collide.
- The mirror does not read a folder `<root>/hosts/` of an older script. It can stay or go.

Not verified: the mirror on macOS.
