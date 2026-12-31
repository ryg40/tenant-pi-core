# Install the session usage timer

With this timer, a Linux machine writes [the session file](SESSION-USAGE.md) each minute: its agent sessions, their memory, and the names of your projects. The kit does not install it, and an agent does not need it.

The program reads `/proc`, `/sys/fs/cgroup` and `.git` folders. It starts and ends no program, and opens no network connection.

## Install

You need root, systemd, Python 3 in `/usr/bin/python3`, and the group that may read the file. Run the commands as root in the folder of this page, `packages/tenantext/skills/herdr` of the kit.

1. Replace `<reader>` with the number of that group, and `<folder with clones>` with the folders that hold your clones, separated by a space, for example `CLONES=/srv/git /home/dev/git`. Without such a folder, write only `CLONES=`. The `echo` line replaces an existing `/etc/session-usage.env`:

```sh
install -D -m 0644 scripts/session_usage.py /usr/local/lib/session-usage/session_usage.py
install -d -o root -g <reader> -m 2750 /var/lib/session-usage
echo 'CLONES=<folder with clones>' > /etc/session-usage.env   # CLONES= when there is no such folder
install -m 0644 -t /etc/systemd/system systemd/session-usage.service systemd/session-usage.timer
systemctl daemon-reload
```

2. Read the machine once, and look at the result:

```sh
systemctl start session-usage.service
stat -c '%a %u:%g %y' /var/lib/session-usage/session-usage.json
journalctl -u session-usage.service -n 5 --no-pager
python3 -I -B - <<'EOF'
import json

def unknown(value, path=""):
    if isinstance(value, dict):
        return [one for key in value for one in unknown(value[key], f"{path}.{key}")]
    if isinstance(value, list):
        return [one for item in value for one in unknown(item, path + "[]")]
    return [path] if value is None else []

data = json.load(open("/var/lib/session-usage/session-usage.json"))
print("read at", data["checked_at"], "- entries:", {key: len(data[key] or []) for key in ("agent_groups", "sessions", "worktrees")})
paths = unknown(data)
for path in sorted(set(paths)):
    print("not known:", path, paths.count(path), "times")
known = {group["id"] for group in data["agent_groups"] or []} | {"none", None}
print("sessions with a group that is not in the list:", sum(one["agent_group"] not in known for one in data["sessions"] or []))
EOF
```

3. Compare the number of worktrees of one project with Git. Take a project whose main checkout is directly in a folder of `CLONES`, and which has worktrees and only one clone. Replace the path in the first line:

```sh
python3 -I -B - '<main checkout of the project>' <<'EOF'
import json, os, subprocess, sys

checkout = os.path.realpath(sys.argv[1])
listed = subprocess.run(["git", "-C", checkout, "worktree", "list", "--porcelain"], check=True, capture_output=True, text=True).stdout
# Git also lists the main checkout, as the first one, and worktrees whose folder is gone. The file counts neither.
folders = [line.removeprefix("worktree ") for line in listed.splitlines() if line.startswith("worktree ")][1:]
data = json.load(open("/var/lib/session-usage/session-usage.json"))
print("Git:", sum(map(os.path.exists, folders)))
print("file:", [one["worktrees"] for one in data["worktrees"] or [] if one["project"] == os.path.basename(checkout)])
EOF
```

4. Check the content. A run can succeed and still write `null`:

   - `stat` shows the mode `640`, the group of the reader and the present time.
   - The numbers of sessions and groups fit what runs on the machine.
   - The second script shows the same number for Git and for the file. When a worktree was made or removed after the reading, start the service again and compare again.
   - The last line of the first script shows 0.
   - These "not known" lines are normal: `.full_check` and `.sessions[].request` always; `.sessions[].project` for a session outside a repository or with a [name that is not allowed](SESSION-USAGE.md#the-name-of-a-project); `.sessions[].group_memory_bytes` for a session in no group; `.worktrees` when `CLONES=` is empty and no session works in a repository.
   - Find the reason for each other "not known", above all for `.sessions[].memory_bytes` and the amounts of `.agent_groups[]`. The journal names a step that failed as a whole, not a single value.

5. Enable the timer:

```sh
systemctl enable --now session-usage.timer
```

6. When the reader has its mount, check that it can open the file with its own user. Mount the folder, not the file: [rule 5](SESSION-USAGE.md#rules-for-a-reader) has the reason.

## Install a new version

A merge or an update of the kit does not change the installed copy.

1. Do the first line of step 1 again.
2. When the unit files changed, also do the line that installs them, and then `systemctl daemon-reload`.
3. Do steps 2 to 4 again.

## Run it more often

A reader on another machine needs [a new file each 30 seconds](SESSION-USAGE.md#a-copy-from-another-machine). Write this drop-in as `/etc/systemd/system/session-usage.timer.d/interval.conf` on the machine of the writer, then run `systemctl daemon-reload` and `systemctl restart session-usage.timer`:

```ini
[Timer]
# The empty line removes all times of the timer, so both are set again.
OnUnitActiveSec=
OnBootSec=30s
OnUnitActiveSec=30s
```

## Run it as another user

1. Give that user the folder `/var/lib/session-usage`.
2. Add the drop-in `/etc/systemd/system/session-usage.service.d/user.conf` with `User=` below `[Service]`, and run `systemctl daemon-reload`.

The program then cannot read some values of other users:

- `project` is `null` for their sessions.
- `memory_bytes` is `null` for each session with a process of another user, for example one that runs `sudo`. A process of the same user that forbids inspection, as some programs that hold keys do, has the same effect.
- `worktrees` is `null` when the working folder of one session cannot be read.
- `sessions` is `null` when the system hides the processes of other users.

## Remove it

Warning: the block deletes the folders `/usr/local/lib/session-usage` and `/var/lib/session-usage` and the drop-ins of both units with all their content. Do not use it when you chose other folders, or when another program keeps files there, for example a copy from another machine that you still need.

```sh
systemctl disable --now session-usage.timer
systemctl stop session-usage.service
rm -f /etc/systemd/system/session-usage.service /etc/systemd/system/session-usage.timer
rm -rf /etc/systemd/system/session-usage.service.d /etc/systemd/system/session-usage.timer.d
rm -f /etc/session-usage.env
rm -rf /usr/local/lib/session-usage /var/lib/session-usage
systemctl daemon-reload
```
