#!/usr/bin/env python3
"""Replace each picture in old Pi and Claude Code sessions by one short line, and keep the originals for 14 days.

Usage:
  session_pictures.py plan <store> [--list]          Reads only: how many sessions and GB a run would change, by age.
  session_pictures.py run  <store> [--list] [--yes]  Shows the plan, asks for a yes, then changes the files of the plan.
  session_pictures.py undo <run>                     Brings the originals of one run back.
  session_pictures.py drop <run> [--yes]             Deletes the originals of one run, 14 days after it or later.

<store> is the folder that holds the sessions. <run> is the folder that `run` prints. It lies beside the store.
Only files with no use for 14 days change. The output holds counts and sizes; --list adds the paths of the files.
The exit code is 0 for done, 1 when a check failed or a session was not brought back, and 2 for refused or bad input.

This file needs only Python 3.11 and Linux. It imports nothing of the kit, so a copy of it runs alone.
"""
import argparse
import base64
import collections
import ctypes
from datetime import datetime
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shlex
import shutil
import stat
import sys
import time

DAYS = 14
DAY = 86400
AGES = ((14, 30), (30, 60), (60, 90), (90, None))
RUNS = ".removed-pictures"      # added to the name of the store: the folder of its runs
RECORD = "record.ndjson"
FIRST_LINES = 30                # the format shows in these lines

USED, OPEN, CHANGED = "used in the last 14 days", "open in a program", "changed while the command worked"
NO_PICTURE, BAD_LINE = "no picture to replace", "a line is no valid JSON"
NO_FILE, OTHER = "a link or no regular file", "no Pi or Claude Code session"
SECOND_NAME = "a second name (hard link)"
STRANGE = "a record has a form that the command does not know"
NO_RIGHT = "this user cannot read it or keep its owner"
CLOSED = "this user cannot read a folder of its session"


class Refused(Exception):
    """Bad input, or a rule says no. Nothing changed."""


class Failed(Exception):
    """A check failed. The run ends."""


class Leave(Exception):
    """This file stays as it is, for the reason of the text."""


# --- The change of one record ---------------------------------------------------------------------------------------
# These functions know nothing of files, plans and ages, so another program can import them:
# collect dialog_ids() over all records of a session, then give each line to new_line().

# The results of these tools stay whole, and so does a record with a result and the address of a page: programs read them again.
WHOLE_TOOLS = {"AskUserQuestion", "ask_user_question", "SendMessage", "CronCreate"}
WHOLE_URL = re.compile(r"https://claude\.ai/code/artifact/[0-9a-f-]{36}|https?://[\w.-]+(?::\d+)?/v/[\w-]+")
MIME = re.compile(r"[\w/+.-]+")
NOTE = re.compile(r"\[removed: picture ([\w/+.-]+), (\d+) bytes, sha256 ([0-9a-f]{16})\]")
# The places of a record that hold pictures, for each program. A number stands for an item of a list, a name is always a text.
ITEM, TOOL_RESULT = 0, 1        # TOOL_RESULT: a block of this type
CONTENT, RESULT = ("message", "content", ITEM), ("message", "content", TOOL_RESULT, "content", ITEM)
READ = ("toolUseResult",)       # here the picture is a file that Claude Code read
PLACES = {
    "pi": {"custom_message": {("content", ITEM)}, "message": {CONTENT}},
    "claude": {
        "user": {CONTENT, RESULT, ("hostContent", TOOL_RESULT, "content", ITEM), READ, ("toolUseResult", "media", ITEM, ITEM)},
        "api-request-blob": {CONTENT, RESULT},
        "attachment": {("attachment", "media", ITEM, ITEM), ("attachment", "prompt", ITEM)},
    },
}
STAY_DIALOG, STAY_PAGE = "in an answer or a message to an agent", "in a result with the address of a page"
STAY_FORM, STAY_BYTES = "in a form or at a place that the command does not know", "in a line that Python cannot write back byte for byte"


def dumps(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def no_constant(name):
    raise ValueError(name)


def load(line):
    """The value of a line. ValueError when it is no valid JSON; Python alone would accept NaN."""
    return json.loads(line, parse_constant=no_constant)


def blocks(value):
    return [block for block in value if isinstance(block, dict)] if isinstance(value, list) else []


def content(record):
    message = record.get("message")
    return blocks(message.get("content")) if isinstance(message, dict) else []


def dialog_ids(record):
    """The ids of the tool calls in a Claude Code record whose results stay whole."""
    ids = {block.get("id") for block in content(record) if block.get("type") == "tool_use" and block.get("name") in WHOLE_TOOLS}
    if record.get("type") == "call-started" and record.get("name") in WHOLE_TOOLS:
        ids.add(record.get("toolUseId"))
    return ids


def is_dialog(record, form, dialogs):
    if form == "claude":
        second = record.get("toolUseResult")
        return isinstance(second, dict) and ("answers" in second or "msg_id" in second) or any(
            block.get("tool_use_id") in dialogs for block in content(record) + blocks(record.get("hostContent")))
    message = record.get("message")
    if not isinstance(message, dict):
        return False
    details, nested = message.get("details"), message.get("nestedCalls")
    names = {call.get("name") for call in blocks(nested.get("calls") if isinstance(nested, dict) else None)}
    return bool((names | {message.get("toolName")}) & WHOLE_TOOLS) or isinstance(details, dict) and "answers" in details


def places(record, form):
    if form == "pi" and record["type"] == "message" and record["message"].get("role") not in ("user", "custom", "toolResult"):
        return set()
    return PLACES[form].get(record["type"], set())


def note(mime, picture):
    return f"[removed: picture {mime}, {len(picture)} bytes, sha256 {hashlib.sha256(picture).hexdigest()[:16]}]"


def short_block(block, form, path):
    """The block with a short line, or None when it is not exactly a known form: no value may get lost."""
    keys = {name: set(value) for name, value in [("", block), *block.items()] if isinstance(value, dict)}
    if path == READ:
        if keys.pop("file", set()) - {"dimensions"} != {"base64", "type", "originalSize"} or keys != {"": {"type", "file"}}:
            return None
        data, mime = block["file"]["base64"], block["file"]["type"]
    elif form == "pi":
        if keys != {"": {"type", "data", "mimeType"}}:
            return None
        data, mime = block["data"], block["mimeType"]
    else:
        if keys != {"": {"type", "source"}, "source": {"type", "media_type", "data"}} or block["source"]["type"] != "base64":
            return None
        data, mime = block["source"]["data"], block["source"]["media_type"]
    if not isinstance(mime, str) or not MIME.fullmatch(mime):
        return None
    try:
        picture = base64.b64decode(data, validate=True)
    except (ValueError, TypeError):
        return None
    if not picture:
        return None
    text = note(mime, picture)
    return {**block, "file": {**block["file"], "base64": text}} if path == READ else {"type": "text", "text": text}


def replace_below(value, form, known, path, stay):
    """Replace each picture below a value in place. Return how many, and count in `stay` what only looks like one."""
    count = 0
    for key, item in list(value.items() if isinstance(value, dict) else enumerate(value)):
        if not isinstance(item, (dict, list)):
            continue
        block = TOOL_RESULT if isinstance(item, dict) and item.get("type") == "tool_result" else ITEM
        here = path + (key if isinstance(value, dict) else block,)
        if isinstance(item, dict) and item.get("type") == "image":
            new = short_block(item, form, here) if here in known else None
            if new is not None:
                value[key] = new
                count += 1
                continue
            file = item.get("file")
            if not isinstance(file, dict) or not NOTE.fullmatch(str(file.get("base64"))):      # replaced before
                stay[STAY_FORM] += 1
        count += replace_below(item, form, known, here, stay)
    return count


def new_line(line, form, dialogs):
    """(the line without its pictures, how many are replaced, how many stay by reason). `line` has no line break."""
    record, stay = load(line), collections.Counter()
    if not isinstance(record, dict) or "type" not in record:
        return line, 0, stay
    try:
        exact = dumps(record) == line
    except UnicodeEncodeError:
        exact = False
    count = replace_below(record, form, places(record, form), (), stay)
    if not count:
        return line, 0, stay
    # In an exact line, a quote inside a text has a backslash, so these words are a key or a whole value.
    result = any(word in line for word in (b'"tool_result"', b'"toolUseResult"', b'"toolResult"'))
    reason = STAY_BYTES if not exact else STAY_DIALOG if is_dialog(record, form, dialogs) \
        else STAY_PAGE if result and WHOLE_URL.search(line.decode()) else None
    if reason:
        stay[reason] += count
        return line, 0, stay
    return dumps(record), count, stay


# --- One file -------------------------------------------------------------------------------------------------------

# What shows a change of a file. The first two name the file, the last five must be the same in the new file.
Look = collections.namedtuple("Look", "device inode size time owner group mode links")


def look(path):
    try:
        info = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    return look_of(info)


def look_of(info):
    return Look(info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_uid, info.st_gid, info.st_mode, info.st_nlink)


def open_file(path):
    """Open a regular file to read. Never through a link."""
    file = open(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb")
    if not stat.S_ISREG(os.fstat(file.fileno()).st_mode):
        file.close()
        raise OSError(errno.EINVAL, NO_FILE)
    return file


def split(line):
    return (line[:-1], b"\n") if line.endswith(b"\n") else (line, b"")


def seconds(value):
    if isinstance(value, (int, float)):
        return value / 1000 if value > 1e11 else float(value)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return 0.0


def form_of(path):
    """(the format, the ids of the Claude Code sessions in the first lines)."""
    form, ids = None, set()
    with open_file(path) as file:
        for _, line in zip(range(FIRST_LINES), file):
            try:
                record = load(line)
            except (ValueError, RecursionError):
                continue
            if isinstance(record, dict) and "type" in record:
                if "sessionId" in record:
                    form = form or "claude"
                    ids.add(str(record["sessionId"]))
                elif record["type"] == "session" and "id" in record:
                    form = form or "pi"
    return form, ids if form == "claude" else set()


def rewrite(path, form, before, out=None):
    """Read one session file line by line, and write the new one to `out` when it is given. Return the facts."""
    facts = {"newest": 0.0, "pictures": 0, "stay": collections.Counter(), "after": 0, "reason": None}
    dialogs = set()
    with open_file(path) as file:
        if look_of(os.fstat(file.fileno())) != before:
            raise Leave(CHANGED)
        for line in file:
            try:
                record = load(line)
            except ValueError:
                facts["reason"] = BAD_LINE
                continue
            if isinstance(record, dict):
                facts["newest"] = max(facts["newest"], seconds(record.get("timestamp")))
                if form == "claude":
                    dialogs |= dialog_ids(record)
        if facts["reason"]:
            return facts
        file.seek(0)
        for line in file:
            body, end = split(line)
            if b'"image"' in body:
                body, count, stay = new_line(body, form, dialogs)
                facts["pictures"] += count
                facts["stay"] += stay
            facts["after"] += len(body) + len(end)
            if out:
                out.write(body + end)
        if look_of(os.fstat(file.fileno())) != before:
            raise Leave(CHANGED)
    if not facts["pictures"]:
        facts["reason"] = NO_PICTURE
    return facts


def picture_blocks(record, form):
    """{id(block): its form} for all places of a record that can hold a picture. This does not use PLACES: an error shows."""
    def part(value, name):
        return value.get(name) if isinstance(value, dict) else None

    def items(value):
        return value if isinstance(value, list) else []
    kind, inner, read = record["type"], items(part(record.get("message"), "content")), record.get("toolUseResult")
    lists = []
    if form == "pi":
        if kind == "custom_message":
            lists = [record.get("content")]
        elif kind == "message" and record["message"].get("role") in ("user", "custom", "toolResult"):
            lists = [inner]
    elif kind in ("user", "api-request-blob"):
        outer = inner + items(record.get("hostContent")) if kind == "user" else inner
        lists = [inner, *(block.get("content") for block in outer if part(block, "type") == "tool_result")]
        if kind == "user":
            lists += items(part(read, "media"))
    elif kind == "attachment":
        lists = [*items(part(record.get("attachment"), "media")), part(record.get("attachment"), "prompt")]
    found = {id(block): form for blocks_here in lists for block in items(blocks_here)}
    return {**found, id(read): "read"} if form == "claude" and kind == "user" else found


def right_line(old, new, form):
    """Is `new` exactly the picture block `old` with a right short line? This does not use short_block()."""
    if form == "read":
        file, text = old["file"], new["file"]["base64"]
        data, mime = file["base64"], file["type"]
        size = {name: file[name] for name in ("originalSize", "dimensions") if name in file}
        same = old == {"type": "image", "file": {"base64": data, "type": mime, **size}} and "originalSize" in size \
            and dumps(new) == dumps({**old, "file": {**file, "base64": text}})
    else:
        text = new["text"]
        if form == "pi":
            data, mime = old["data"], old["mimeType"]
            same = old == {"type": "image", "data": data, "mimeType": mime}
        else:
            data, mime = old["source"]["data"], old["source"]["media_type"]
            same = old == {"type": "image", "source": {"type": "base64", "media_type": mime, "data": data}}
        same = same and new == {"type": "text", "text": text}
    picture = base64.b64decode(data, validate=True)
    return same and picture and NOTE.fullmatch(text).groups() == (mime, str(len(picture)), hashlib.sha256(picture).hexdigest()[:16])


def pictures_between(old, new, known):
    """The number of replaced pictures between two values. Failed when anything else differs."""
    if isinstance(old, dict) and id(old) in known and old.get("type") == "image" and old != new:
        try:
            if right_line(old, new, known[id(old)]):
                return 1
        except (KeyError, TypeError, ValueError, AttributeError):
            pass
        raise Failed("a picture has a wrong short line")
    if type(old) is type(new):
        if isinstance(old, dict) and list(old) == list(new):
            return sum(pictures_between(old[name], new[name], known) for name in old)
        if isinstance(old, list) and len(old) == len(new):
            return sum(pictures_between(*pair, known) for pair in zip(old, new))
        if not isinstance(old, (dict, list)) and dumps(old) == dumps(new):      # -0.0 equals 0.0
            return 0
    raise Failed("something other than a picture differs")


def check(old_path, new_path, form, pictures):
    """Read both files from the disk and compare them line by line. Return their hashes."""
    old_hash, new_hash, count = hashlib.sha256(), hashlib.sha256(), 0
    with open_file(old_path) as old_file, open_file(new_path) as new_file:
        while True:
            old, new = old_file.readline(), new_file.readline()
            old_hash.update(old)
            new_hash.update(new)
            if not old and not new:
                break
            if old == new:
                continue
            (old, old_end), (new, new_end) = split(old), split(new)
            if old_end != new_end:
                raise Failed("a line break differs")
            try:
                before, after = load(old), load(new)
            except ValueError:
                raise Failed("a changed line is no valid JSON") from None
            # Both lines are what the JSON writer gives for their values, so equal values mean equal bytes.
            if dumps(before) != old or dumps(after) != new:
                raise Failed("the bytes around a picture differ")
            count += pictures_between(before, after, picture_blocks(before, form))
    if count != pictures:
        raise Failed("the number of pictures differs")
    return old_hash.hexdigest(), new_hash.hexdigest()


def measure(job):
    try:
        return rewrite(job["path"], job["form"], job["look"])
    except Leave as why:
        return {"reason": str(why)}
    except OSError:
        return {"reason": NO_RIGHT}
    except (TypeError, AttributeError, KeyError, RecursionError, OverflowError):
        return {"reason": STRANGE}


def prepare(job, new):
    """Write and check the new file of one session file. Return the two sides for the record of the run."""
    path, before = job["path"], job["look"]
    with open(new, "xb") as out:
        facts = rewrite(path, job["form"], before, out)
        if facts["reason"]:
            raise Leave(CHANGED)    # the plan saw pictures and valid lines here
        out.flush()
        try:
            os.chown(new, before.owner, before.group)       # always: a folder can give its group to a new file
        except PermissionError:
            raise Leave(NO_RIGHT) from None
        shutil.copystat(path, new, follow_symlinks=False)
        os.fsync(out.fileno())
    hashes = check(path, new, job["form"], facts["pictures"])
    if look(path) != before:
        raise Leave(CHANGED)
    if look(new)[3:] != before[3:]:
        raise Failed("the owner, the mode or the file time differs")
    return [{"size": size, "sha256": value} for size, value in zip((before.size, facts["after"]), hashes)]


# --- The disk -------------------------------------------------------------------------------------------------------
# A file of a run has one place in the folder of the run: files/<number>. The new file and the session change places in
# one step, so that place holds the original afterwards. The states that a stop can leave, with S for the session:
#   1. files/<number>.unfinished                  S is the original. undo and drop remove the unfinished file.
#   2. the same, or files/<number> is the new file; "ready" is in the record. S is the original, as in 1.
#   3. files/<number> is the original             S is the new file. undo changes the places back, and is in 2 again.
#   4. files/<number> is another file, which a program put at S directly before the change. undo handles it as 3 when it
#      starts with the original. If not, undo and drop leave both files and name them.
# undo and drop compare bytes to see which file is which. A stop can come before the record says "replaced".

NOREPLACE, EXCHANGE = 1, 2      # flags of renameat2
UNFINISHED, UNKNOWN = ".unfinished", ".written-by-a-program"


def rename(old, new, flag=NOREPLACE):
    """Give a file a free name, or let two files change places in one step. This never overwrites a file."""
    # Open the folders first: an error "no such file" then always means that nothing moved.
    folders = [os.open(os.path.dirname(path), os.O_RDONLY | os.O_DIRECTORY) for path in (old, new)]
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.renameat2(-100, os.fsencode(old), -100, os.fsencode(new), flag):
            raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))
        for folder in folders:
            os.fsync(folder)
    finally:
        for folder in folders:
            os.close(folder)


def remove(path, known):
    """Delete a new file that is not at its session. Its bytes are known: `known` is the look at it from that time."""
    now = look(path)
    if now and now != known:
        raise Failed("a file of the run changed and stays: " + show(path))
    if now:
        os.unlink(path)


def open_files():
    """({(device, inode)} of the files that other programs have open, number of processes that this user cannot read)."""
    found, hidden = set(), 0
    for pid in {name for name in os.listdir("/proc") if name.isdigit()} - {str(os.getpid())}:
        folder = f"/proc/{pid}/fd"
        try:
            names = os.listdir(folder)
        except PermissionError:
            hidden += 1
            continue
        except OSError:
            continue
        for name in names:
            try:
                if os.readlink(f"{folder}/{name}").startswith("/"):
                    info = os.stat(f"{folder}/{name}")
                    found.add((info.st_dev, info.st_ino))
            except OSError:
                pass
    return found, hidden


def in_use(path, expected, used):
    """Why the file at a path is not the expected, closed file, or None. `used` is a look at the open files from just before."""
    return CHANGED if look(path) != expected else OPEN if expected[:2] in used else None


def delete(slot, path, expected, used):
    """Delete a file of a run after its bytes and the bytes of its session are compared.

    `expected` holds the looks at both files from before that comparison, `used` the open files from after it.
    """
    for name, old in zip((slot, path), expected):
        if why := in_use(name, old, used):
            raise Leave(why)
    os.unlink(slot)


def change_places(slot, path, expected):
    """Put the file `slot` at `path`. Then `slot` is the file that was there. Return the open files from after the change.

    The caller has looked at the open files before.
    When that is not the expected file, or a program has it open, both go back and Leave says why. A program can use the
    new file in this moment too. Then that file stays under a name of its own, and Failed ends the run.
    """
    mine = look(slot)
    if look(path) != expected:
        raise Leave(CHANGED)
    try:
        rename(slot, path, EXCHANGE)
    except FileNotFoundError:
        raise Leave(CHANGED) from None
    used = open_files()[0]
    why = in_use(slot, expected, used)
    if not why:
        return used
    try:
        rename(slot, path, EXCHANGE)
    except FileNotFoundError:
        raise Failed("a program removed a session in the moment of its change. Its last file stays: " + show(slot)) from None
    if in_use(slot, mine, open_files()[0]):
        rename(slot, slot + UNKNOWN)
        raise Failed("a program wrote to a session in the moment of its change. Both files stay, the second one here: "
                     + show(slot + UNKNOWN))
    raise Leave(why)


class Record:
    """The record of a run: one JSON line for each step, on the disk before the step."""

    def __init__(self, folder):
        self.file = open(os.path.join(folder, RECORD), "ab")
        if self.file.tell():
            self.file.write(b"\n")      # after a line that a stop cut off

    def add(self, state, **facts):
        self.file.write(json.dumps({"at": time.time(), "state": state, **facts}).encode() + b"\n")
        self.file.flush()
        os.fsync(self.file.fileno())


# --- The plan -------------------------------------------------------------------------------------------------------

def show(path):
    return "".join(c if c.isprintable() else c.encode("unicode_escape", "surrogatepass").decode() for c in str(path))


def progress(items):
    """Give each item of a list, and print a line each minute."""
    last = time.monotonic()
    for count, item in enumerate(items):
        if time.monotonic() - last >= 60:
            print(f"{count} of {len(items)} files are done.", flush=True)
            last = time.monotonic()
        yield item


def gb(size):
    return f"{size / 1e9:.2f} GB"


def open_store(name):
    """The real path of a store."""
    path = os.path.abspath(name)
    if os.path.islink(path):
        raise Refused("the store is a link. Name the folder that it points to")
    if not os.path.isdir(path):
        raise Refused("the store is no folder")
    path = os.path.realpath(path)
    for home in {"/", str(Path.home()), *(user.pw_dir for user in pwd.getpwall())}:
        home = os.path.realpath(home)
        if os.path.commonpath([home, path]) == path:
            raise Refused("the store is /, a home folder or a folder above it. Name the folder of the sessions")
    return path


def lock(store):
    """Take the lock of a store. It holds until the command ends, because nothing closes the handle."""
    try:
        fcntl.flock(os.open(store, os.O_RDONLY | os.O_DIRECTORY), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise Refused("another run, undo or drop works on this store") from None


def files_below(folder, closed):
    """The path of each file and link below a folder. `closed` gets the error of a folder that cannot be read."""
    for above, folders, names in os.walk(folder, onerror=closed):
        yield from (os.path.join(above, name) for name in names)
        yield from (path for path in (os.path.join(above, name) for name in folders) if os.path.islink(path))


def first_look(path):
    """The facts of one .jsonl file that show without reading all of it."""
    job = {"path": path, "look": look(path), "form": None, "ids": set(), "reason": None}
    if not job["look"] or not stat.S_ISREG(job["look"].mode):
        job["reason"] = NO_FILE
        return job
    try:
        job["form"], job["ids"] = form_of(path)
    except OSError:
        job["reason"] = NO_RIGHT
        return job
    if not job["form"]:
        job["reason"] = OTHER
    elif job["look"].links > 1:
        job["reason"] = SECOND_NAME
    elif os.geteuid() not in (0, job["look"].owner) or not os.access(os.path.dirname(path), os.W_OK):
        job["reason"] = NO_RIGHT
    return job


class Session:
    """The files that count for one session: its own, each one in its folder, and Claude Code files with its id."""

    def __init__(self):
        self.files, self.folders, self.reason, self.last = {}, set(), None, 0.0

    def in_use(self):
        """Look at the names and times again. Why must the session stay: a new, changed, missing or open file, or None?"""
        found = {path for folder in self.folders for path in files_below(folder, None)}
        if not found <= self.files.keys() or any(look(path) != old for path, old in self.files.items()):
            return CHANGED
        return OPEN if {old[:2] for old in self.files.values()} & open_files()[0] else None


def find_sessions(store):
    """(the facts of each .jsonl file that can be a session, all sessions, number of folders that cannot be read)."""
    closed, jobs = [], []
    paths = sorted(files_below(store, closed.append))
    for path in paths:
        if path.endswith(".jsonl") and not {"tool-results", "memory"} & set(path[len(store):].split(os.sep)):
            jobs.append(first_look(path))
    if not any(job["form"] for job in jobs):
        raise Refused("the store holds no Pi or Claude Code session")
    # A session file x.jsonl can have a folder x. All in this folder belongs to the session, also when x.jsonl is gone.
    folders = {job["path"].removesuffix(".jsonl") for job in jobs}
    folders |= {store + name.split("/subagents/")[0] for name in (folder[len(store):] for folder in folders) if "/subagents/" in name}

    def folder_of(path):
        path, folder = path.removesuffix(".jsonl"), None
        while len(path) > len(store):
            folder = path if path in folders else folder
            path = os.path.dirname(path)
        return folder           # the highest one
    same = {}                   # the folder or the id of a session -> another name of this session

    def first(name):
        while name in same:
            name = same[name]
        return name
    for job in jobs:
        folder = folder_of(job["path"])
        for name in job["ids"] and {os.path.basename(folder), *job["ids"]}:
            if first(name) != first(folder):
                same[first(name)] = first(folder)
    sessions = collections.defaultdict(Session)
    for path in paths:
        if folder := folder_of(path):
            session = sessions[first(folder)]
            session.folders.add(folder)
            session.files[path] = look(path)
            session.last = max(session.last, session.files[path].time / 1e9 if session.files[path] else time.time())
    for error in closed:
        if folder := folder_of(error.filename):
            sessions[first(folder)].reason = CLOSED
    for job in jobs:
        job["session"] = sessions[first(folder_of(job["path"]))]
    return jobs, sessions.values(), len(closed)


def make_plan(store, now):
    """All files of the store. A file without a reason would change."""
    jobs, sessions, closed = find_sessions(store)
    used, hidden = open_files()
    border = now - DAYS * DAY
    for session in sessions:
        if not session.reason and any(info and info[:2] in used for info in session.files.values()):
            session.reason = OPEN
    for job in progress(jobs):
        if job["form"] and job["session"].last <= border:
            facts = measure(job)
            job.update(facts, reason=job["reason"] or facts["reason"])
            job["session"].last = max(job["session"].last, facts.get("newest", 0))
    for job in jobs:
        if job["form"]:
            job["reason"] = USED if job["session"].last > border else job["session"].reason or job["reason"]
    return jobs, hidden, closed


def print_plan(jobs, hidden, closed, now, paths):
    chosen = [job for job in jobs if not job["reason"]]
    size_of = lambda part: sum(job["look"].size for job in part if job["look"])
    print(f"{len(jobs)} session files, {gb(size_of(jobs))}. These would change:")
    print(f"{'Last use':<20}{'Sessions':>9}{'Files':>7}{'Pictures':>10}{'Now':>12}{'After':>12}")

    def row(title, part):
        print(f"{title:<20}{len({job['session'] for job in part}):>9}{len(part):>7}{sum(job['pictures'] for job in part):>10}"
              f"{gb(size_of(part)):>12}{gb(sum(job['after'] for job in part)):>12}")
    for low, high in AGES:
        row(f"{low} to {high} days ago" if high else f"{low} days ago or more",
            [job for job in chosen if low <= (now - job["session"].last) / DAY < (high or float("inf"))])
    row("Total", chosen)
    reasons = collections.Counter(job["reason"] for job in jobs if job["reason"])
    if reasons:
        print("Files that stay as they are:")
        for reason, count in reasons.most_common():
            print(f"{count:>7}  {reason}")
    stay = sum((job.get("stay", collections.Counter()) for job in jobs if job["reason"] in (None, NO_PICTURE)), collections.Counter())
    if stay:
        print("Pictures that stay in the other files:")
        for reason, count in stay.most_common():
            print(f"{count:>7}  {reason}")
    if closed:
        print(f"This user cannot read {closed} folders of the store. The files in them do not count here.")
    if hidden:
        print(f"This user cannot see the open files of {hidden} processes. Close the programs that use the store.")
    if chosen:
        after = sum(job["after"] for job in chosen)
        print(f"While the originals stay, the disk holds {gb(after)} more. "
              f"After drop, it holds {gb(size_of(chosen) - after)} less than now.")
    if paths:
        for job in jobs:
            if job["reason"] not in (USED, NO_PICTURE):
                print(f"{'change' if not job['reason'] else 'stays: ' + job['reason']}\t{show(job['path'])}")
    return chosen


# --- The commands ---------------------------------------------------------------------------------------------------

def ask(question, yes):
    if yes:
        return
    if not sys.stdin.isatty():
        raise Refused("there is no terminal for the question. Start it in a terminal, or add --yes")
    try:
        answer = input(question + " Type yes: ")
    except EOFError:
        answer = ""
    if answer.strip() != "yes":
        raise Refused("the answer was not yes. Nothing changed")


def plan(args):
    store = open_store(args.store)
    now = time.time()
    print_plan(*make_plan(store, now), now, args.list)


def command(name, folder):
    return f"python3 {shlex.quote(os.path.abspath(__file__))} {name} {shlex.quote(folder)}"


def free(path):
    info = os.statvfs(path)
    return info.f_bavail * info.f_frsize


def is_own_folder(path):
    info = os.lstat(path)
    return stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid() and not stat.S_IMODE(info.st_mode) & 0o077


def make_run_folder(store):
    """A new folder beside the store, on its file system and for this user only."""
    runs = store + RUNS
    try:
        os.mkdir(runs, 0o700)
    except FileExistsError:
        pass
    if not is_own_folder(runs):
        raise Refused("the folder for the runs is a link, or other users can use it: " + show(runs))
    folder = os.path.join(runs, time.strftime("%Y%m%d-%H%M%S-") + str(os.getpid()))
    files, test = os.path.join(folder, "files"), os.path.join(folder, "test")
    for path in (folder, files, test):
        os.mkdir(path, 0o700)
    try:
        rename(files, test, EXCHANGE)
    except (OSError, AttributeError):
        for path in (files, test, folder):
            os.rmdir(path)
        raise Refused("this file system cannot let two files change places in one step") from None
    os.rmdir(test)
    return folder


def run(args):
    store = open_store(args.store)
    lock(store)
    now = time.time()
    jobs = print_plan(*make_plan(store, now), now, args.list)
    if not jobs:
        print("Nothing to change.")
        return
    largest = 2 * max(job["look"].size for job in jobs)
    parent = os.path.dirname(store)
    if {os.stat(parent).st_dev} != {job["look"].device for job in jobs}:
        raise Refused("the folder above the store is on another file system, so the originals cannot stay without a copy")
    if free(store) < largest + sum(job["after"] for job in jobs):
        raise Refused("the disk needs free space for the new files and twice the largest file")
    ask(f"Replace the pictures in {len(jobs)} files?", args.yes)
    folder = make_run_folder(store)
    print("Folder of this run: " + show(folder), flush=True)
    record, done, left = Record(folder), [], collections.Counter()
    record.add("start", version=2, store=store)
    for path in (parent, os.path.dirname(folder), folder):      # the names of the new folders and of the record
        handle = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
        os.fsync(handle)
        os.close(handle)
    try:
        for number, job in enumerate(progress(jobs), 1):
            path, session = job["path"], job["session"]
            slot, made = slot_of(folder, number), None
            if free(store) < largest:
                raise Failed("the disk has less free space than twice the largest file")
            try:
                before, after = prepare(job, slot + UNFINISHED)
                if why := CHANGED if os.path.realpath(path) != path else session.in_use():
                    raise Leave(why)
                made = look(slot + UNFINISHED)
                record.add("ready", number=number, name=os.path.relpath(path, store), before=before, after=after)
                rename(slot + UNFINISHED, slot)
                done.append(job)
                change_places(slot, path, job["look"])
                session.files[path] = made
                record.add("replaced", number=number)
            except (Leave, FileNotFoundError, RecursionError) as why:
                done = [other for other in done if other is not job]
                reason = str(why) if isinstance(why, Leave) else STRANGE if isinstance(why, RecursionError) else CHANGED
                remove(slot + UNFINISHED, look(slot + UNFINISHED))
                remove(slot, made)
                record.add("left", number=number, reason=reason)
                left[reason] += 1
        record.add("end")
    except BaseException:
        changed = sum(look(job["path"]) != job["look"] for job in done)
        print(f"The run ended early. {changed} files are changed, the others are as before.", file=sys.stderr)
        print("Bring the originals back with: " + command("undo", folder), file=sys.stderr)
        raise
    finally:
        record.file.close()
    size, after = sum(job["look"].size for job in done), sum(job["after"] for job in done)
    print(f"Changed: {len(done)} files, {sum(job['pictures'] for job in done)} pictures, {gb(size)} to {gb(after)}.")
    for reason, count in left.items():
        print(f"Left as it was: {count} files, {reason}.")
    print("Bring the originals back: " + command("undo", folder))
    print(f"Delete the originals after {DAYS} days: " + command("drop", folder))


def open_run(name):
    """(folder, store, {number: facts of the file}, time of the last change), with the lock of the store."""
    folder = os.path.abspath(name)
    runs = os.path.dirname(folder)
    if os.path.realpath(folder) != folder or not runs.endswith(RUNS) or not os.path.isfile(os.path.join(folder, RECORD)):
        raise Refused("this is no folder of a run, or there is a link in its path")
    if not all(map(is_own_folder, (runs, folder, os.path.join(folder, "files")))):
        raise Refused("a part of the folder of the run is a link, or other users can use it")
    store = open_store(runs.removesuffix(RUNS))
    lock(store)
    files, last, own = {}, 0.0, None
    with open_file(os.path.join(folder, RECORD)) as lines:
        for line in lines:
            try:
                step = json.loads(line)
            except ValueError:
                continue        # a stop cut this line off, so its step did not start
            if step["state"] == "dropped":
                raise Refused("the originals of this run are deleted")
            if step["state"] == "start":
                own = step.get("store")
            if step["state"] == "ready":
                files[step["number"]] = step
            elif step.get("number") in files:
                files[step["number"]]["state"] = step["state"]
            if step["state"] in ("start", "ready", "replaced"):
                last = max(last, step["at"])
    if not last:
        raise Refused("the record of the run is empty")
    if own != store:
        raise Refused(f"this run belongs to another store: {show(own)}")
    return folder, store, files, last


def slot_of(folder, number):
    return os.path.join(folder, "files", f"{number:06d}")


def starts_with(path, side):
    """Does the file start with all bytes of this side? A program can have added records to it."""
    rest, digest = side["size"], hashlib.sha256()
    with open_file(path) as file:
        while rest and (block := file.read(min(rest, 1 << 20))):
            digest.update(block)
            rest -= len(block)
    return not rest and digest.hexdigest() == side["sha256"]


def equals(path, side):
    return look(path).size == side["size"] and starts_with(path, side)


def session_path(store, facts):
    path = os.path.join(store, facts["name"])
    if os.path.realpath(path) != path or not path.startswith(store + os.sep):
        raise Leave("its path has a link now")
    if not look(path):
        raise Leave("the session is not there any more")
    return path


def bring_back(slot, path, facts):
    """Bring one original back. Return False when the session has it already."""
    before, after = facts["before"], facts["after"]
    old, new = look(slot), look(path)       # before the bytes are compared
    if starts_with(path, before):
        if old:
            if not equals(slot, before) and not equals(slot, after):
                raise Leave("the session has its original, but the file of the run is another one")
            delete(slot, path, (old, new), open_files()[0])
        return False
    if not equals(path, after):
        raise Leave("the session got new records after the run")
    if not old or equals(slot, after):
        raise Leave("its original is gone")
    if not starts_with(slot, before):
        raise Leave("the file of the run does not start with the original")
    if why := in_use(path, new, open_files()[0]):
        raise Leave(why)
    delete(slot, path, (new, old), change_places(slot, path, new))
    return True


def for_each_file(folder, store, files, step):
    """Do `step` for each file of a run that is still there. Name the files that stay, and return their number."""
    stay, known = [], set()
    for number, facts in progress(list(files.items())):
        slot = slot_of(folder, number)
        known.add(slot)
        try:
            step(number, slot, facts)
        except (Leave, Failed, OSError) as why:
            stay.append((facts["name"], why.strerror if isinstance(why, OSError) else why, slot))
    for path in sorted(files_below(os.path.join(folder, "files"), None)):
        number = os.path.basename(path).removesuffix(UNFINISHED)
        if number.isdecimal() and int(number) and path == slot_of(folder, int(number)) + UNFINISHED:
            remove(path, look(path))        # a new file that never got to its session
        elif path not in known:
            stay.append(("A file", "the run does not know it", path))
    for name, why, slot in stay:
        print(f"  {show(name)}: {why}" + (f". Its file stays: {show(slot)}" if look(slot) else ""))
    return len(stay)


def undo(args):
    folder, store, files, _ = open_run(args.run)
    record, results = Record(folder), collections.Counter()

    def step(number, slot, facts):
        if facts["state"] in ("ready", "replaced"):
            results[bring_back(slot, session_path(store, facts), facts)] += 1
            record.add("undone", number=number)
    stay = for_each_file(folder, store, files, step)
    print(f"Originals brought back: {results[True]}. Files that had their original already: {results[False]}. Not brought back: {stay}.")
    if stay:
        raise Failed("not each original is back")


def drop(args):
    folder, store, files, last = open_run(args.run)
    age = (time.time() - last) / DAY
    if age < DAYS:
        raise Refused(f"the originals stay for {DAYS} days. This run changed files {age:.1f} days ago")
    sizes = [info.size for number in files if (info := look(slot_of(folder, number)))]
    print(f"{len(sizes)} originals, {gb(sum(sizes))}.")
    print("Warning: after this step no command brings these pictures back.")
    ask(f"Delete the {len(sizes)} originals of this run?", args.yes)
    record, gone = Record(folder), []

    def step(number, slot, facts):
        old = look(slot)
        if not old:
            return
        if not equals(slot, facts["before"]) and not equals(slot, facts["after"]):
            raise Leave("its original changed after the run")
        path = session_path(store, facts)
        session = look(path)
        if not starts_with(path, facts["after"]) and not starts_with(path, facts["before"]):
            raise Leave("the session is not the one that the run left")
        delete(slot, path, (old, session), open_files()[0])
        gone.append(number)
    stay = for_each_file(folder, store, files, step)
    print(f"Deleted: {len(gone)} originals.")
    if stay:
        raise Failed("not each original is deleted")
    record.add("dropped")


def main():
    if sys.platform != "linux":
        raise Refused("this command needs Linux")
    if sys.version_info < (3, 11):
        raise Refused("this command needs Python 3.11 or later")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for function, target in ((plan, "store"), (run, "store"), (undo, "run"), (drop, "run")):
        sub = commands.add_parser(function.__name__)
        sub.set_defaults(function=function)
        sub.add_argument(target)
        if target == "store":
            sub.add_argument("--list", action="store_true", help="also print the paths of the files")
        if function in (run, drop):
            sub.add_argument("--yes", action="store_true", help="do not ask")
    args = parser.parse_args()
    os.umask(0o077)
    os.nice(19)
    args.function(args)


if __name__ == "__main__":
    try:
        main()
    except Refused as why:
        print(f"session_pictures: refused: {why}.", file=sys.stderr)
        sys.exit(2)
    except (Failed, OSError, KeyboardInterrupt) as why:
        print(f"session_pictures: failed: {getattr(why, 'strerror', None) or str(why) or 'stopped'}.", file=sys.stderr)
        sys.exit(1)
