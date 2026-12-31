#!/usr/bin/env python3
"""Propose a machine for a new Herdr space. It only reads: it starts, fetches, clones and wakes nothing.

Usage: herdr-place [<folder>] [--sessions <n>] [--json]

<folder> is your clone of the repository on this machine (default: the current folder). --sessions is the number of
agent sessions that the space will have when it has fully grown (default 7: the coordinator and six task panes).

The rule:
1. A space needs 1 GB for each session and 4 GB for one full check.
2. The room is the available memory minus the reserve of the machine. With a limit for the panes, it is at most that
   limit minus the memory that the panes use now. With host_memory, it is at most the available memory of the host
   minus the reserve of the host.
3. A machine fits when the room covers the need, enough disk is free, its clone has the last commit of <folder>, its
   free_check, when it has one, says that no model test runs, and its open_until, when it has one, is still to come.
4. The first machine of the setting that fits is the proposal. Load is not a reason.
5. A fact that is missing means "does not fit", and the output names the fact.

The setting is <XDG_CONFIG_HOME or ~/.config>/herdr-skill/place.json on the machine that runs the command
(place.example.json). `machines` is a list in the order of the proposal. An amount in GB counts 10^9 bytes, an amount
in GiB 2^30 bytes. Each entry has these keys:
  name           the name in the output
  on             a name of `hc machine ls`; leave it out for this machine
  reserve_gb     memory that stays free
  pane_limit_gb  the memory limit of each group of panes (MemoryMax of the systemd units hc-hold-*); the fullest group
                 counts. Leave it out when the machine has no limit
  disk_gb        disk that must be free (default 30)
  clones         the folders that hold the clones, for example ["~/git"]; needed with `on`
  free_check     {"command": [program, arguments], "free": text}: the machine is free only when the command exits 0
                 and one whole line of its output is the text
  open_until     the machine is open only until this time, in UTC and in exactly the form 2026-01-31T12:00:00Z. At this
                 time and after it, the machine is closed: it does not fit. null means closed until you set a time.
                 The clock of the machine that runs herdr-place counts. Leave the key out for a machine that is always
                 open. This differs from model-place: there, a system without a rule is closed
  host_memory    {"file": path, "reserve_gib": number}, for a container: its own memory can look free while the host
                 under it is nearly full. reserve_gib (GiB, not GB) stays free on the host. The optional key on names
                 the machine that holds the file. Leave it out when that is the machine of the entry, give a name of
                 `hc machine ls` for another machine, and give null for the machine that runs herdr-place.
                 A collector writes this JSON into the file each minute: checked_at (UTC, in exactly the form
                 2026-01-31T12:00:00Z), state ("ready") and host.available_bytes. The key fixture marks a stored
                 reading: only a sample without it, or with false, is live. No other key counts. A sample that is not
                 live, older than 90 seconds, more than 5 seconds in the future, larger than 256 KiB, not readable or
                 of another form means "host memory not known". With the key on, the text also names the cause
Without the file, only this machine is in the list, with a reserve of 4 GB, 30 GB of disk and no limit for the panes.

The available memory comes from /proc/meminfo, so a machine without it (macOS) does not fit: "memory not known".
A machine is asked through `hc exec --on`, and only when herdr-core runs here and shows it as connected. It needs
python3 and git; a machine that only holds the file of a host_memory needs no git. Each machine has 5 seconds, side
by side, and each read of a host_memory with the key on has its own 5 seconds beside them.

--json prints one line: version, sessions, need_gb, commit, proposal (a name or null) and machines. A machine has
name, on, fits, room_gb, sessions_fit, problem (why it gave no answer, else null), reasons (each with a code and a
text; [] when it fits; the code closed comes from open_until) and facts (null without an answer): mem_bytes,
disk_bytes, panes_bytes, clone, has_commit, free, free_answer. A fact that is not known is null. The rule compares
bytes; an amount in GB is rounded down. room_gb and sessions_fit do not look at the open time.
Only a machine with host_memory also has the fact host_mem_bytes and the key limit, which names the limit that gave the
room: memory (of the machine), panes, host, or null when the room is not known. The text names a known limit too, also
when the machine does not fit for another reason.

Exit codes: 0 a proposal, 3 no machine fits, 2 bad input (an option, the folder or the setting).
"""
# This file also runs on the other machine, sent through standard input: it uses only the standard library, and
# nothing of its own folder. No value from outside counts before a check: load_machines checks the setting, checked
# an answer, repository and repo_name what Git says, hc_env and machine_states what herdr-core says.
# model_place.py uses the setting check, the read of a file and the call through hc of this file.
import argparse
import datetime
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

LIMIT = 5  # seconds for each machine
READ_LIMIT = 4  # seconds for the commands of one read, so a slow command costs one fact and not the whole answer
CHECK_GB = 4
GB = 10**9
GIB = 2**30
SAMPLE_AGE, SAMPLE_AHEAD = 90, 5  # seconds that a sample of the host memory can be old, or in the future
SAMPLE_BYTES = 256 * 1024
SAMPLE_TIME = "%Y-%m-%dT%H:%M:%SZ"
# The facts of a machine and the type of each one; a fact can also be None.
FACTS = {"mem_bytes": int, "disk_bytes": int, "panes_bytes": int, "clone": str, "has_commit": bool, "free": bool,
         "free_answer": str}
HOST = {"host_mem_bytes": int}
HOST_FACTS = {**FACTS, **HOST}  # of a machine with host_memory
LIMITS = {"memory": "memory of the machine", "panes": "memory of the panes", "host": "memory of the host"}
READER = "import sys; exec(sys.stdin.read(), {'__name__': 'reader'})"
DEFAULT = {"name": "this machine", "reserve_gb": 4}
KEYS = {"name", "on", "reserve_gb", "pane_limit_gb", "disk_gb", "clones", "free_check", "host_memory", "open_until",
        "comment"}


class BadInput(Exception):
    pass


# --- The rule -------------------------------------------------------------------------------------------------------

def judge(machine, facts, sessions, problem=None, host_problem=None):
    """The entry of one machine in the output. facts None: it gave no answer, and problem says why. host_problem says
    why the memory of the host is not known."""
    need, reasons, room, counted = sessions + CHECK_GB, [], None, None  # room: bytes, counted: a key of LIMITS
    host = machine.get("host_memory")

    def no(code, text):
        reasons.append({"code": code, "text": text})

    if "open_until" in machine:
        until = machine["open_until"]
        if until is None:
            no("closed", "closed: the setting gives no open time")
        elif time.time() >= utc_time(until):
            no("closed", f"closed: its open time ended at {until}")
    if facts is None:
        no("answer", "no answer" + (f" ({problem})" if problem else ""))
    else:
        if facts["clone"] is None:
            no("clone", "no clone of this repository")
        elif facts["has_commit"] is None:
            no("commit", "not known if its clone has your last commit")
        elif not facts["has_commit"]:
            no("commit", "its clone does not have your last commit")
        limit, missing = machine.get("pane_limit_gb"), []
        if facts["mem_bytes"] is None:
            missing.append(("memory", "memory not known"))
        elif limit is not None and facts["panes_bytes"] is None:
            missing.append(("panes", "memory of the panes not known"))
        if host and facts["host_mem_bytes"] is None:
            missing.append(("host_memory", "host memory not known" + (f" ({host_problem})" if host_problem else "")))
        for code, text in missing:
            no(code, text)
        if not missing:
            rooms = {"memory": facts["mem_bytes"] - int(machine["reserve_gb"] * GB)}
            if limit is not None:
                rooms["panes"] = int(limit * GB) - facts["panes_bytes"]
            if host:
                rooms["host"] = facts["host_mem_bytes"] - int(host["reserve_gib"] * GIB)
            counted = min(rooms, key=rooms.get)
            room = rooms[counted]
            fit = max(0, room // GB - CHECK_GB)
            if room < need * GB:
                no("memory", f"{max(0, room // GB)} GB for a space that needs {need} "
                             f"({fit} session{'' if fit == 1 else 's'} would fit)")
        disk = machine.get("disk_gb", 30)
        if facts["disk_bytes"] is None:
            no("disk", "disk not known")
        elif facts["disk_bytes"] < disk * GB:
            no("disk", f"{facts['disk_bytes'] // GB} GB of disk free, {disk:g} needed")
        if machine.get("free_check") and facts["free"] is not True:
            no("free_check", "model tests: " + (facts["free_answer"] or "not known"))
    return {"name": machine["name"], "on": machine.get("on"), "fits": not reasons,
            "room_gb": None if room is None else room // 10**8 / 10,
            "sessions_fit": None if room is None else fit, **({"limit": counted} if host else {}),
            "problem": problem, "reasons": reasons, "facts": facts}


def text_of(result):
    lines = [f"Proposal: {result['proposal']}" if result["proposal"] else "No machine fits."]
    for entry in result["machines"]:
        facts = entry["facts"]
        lines.append(f"  {entry['name']}: " + (", ".join(reason["text"] for reason in entry["reasons"]) or
                     f"{facts['mem_bytes'] // GB} GB memory and {facts['disk_bytes'] // GB} GB disk free, has the repository"
                     + (f", room {entry['room_gb']:g} GB" if "limit" in entry else ""))
                     + (f", limit: {LIMITS[entry['limit']]}" if entry.get("limit") else ""))
    return "\n".join(lines)


# --- The setting ----------------------------------------------------------------------------------------------------

def setting_path(name="place.json"):
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "herdr-skill", name)


def read_setting(path, missing=None):
    """The JSON of a setting. Without the file it is missing, or an error when missing is None."""
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle, object_pairs_hook=unique)
    except FileNotFoundError:
        if os.path.islink(path):
            raise BadInput(f"{path}: the link has no target") from None
        if missing is None:
            raise BadInput(f"{path}: this setting is not there") from None
        return missing
    except (OSError, ValueError, RecursionError) as error:
        raise BadInput(f"{path}: {error}") from None


def is_amount(value):
    return type(value) in (int, float) and 0 <= value <= 10**6


def is_machine(value):
    # A name that starts with "-" would be an option of hc.
    return isinstance(value, str) and bool(re.match(r"[^\s-]\S*\Z", value))


def is_file(value):
    return isinstance(value, str) and bool(re.match(r"~?/[^\0]*\Z", value))


def load_machines(path):
    """The machines of the setting, checked. An unknown key is an error: a misspelt limit must not mean "no limit"."""
    data = read_setting(path, {"machines": [DEFAULT]})

    def check(good, text):
        if not good:
            raise BadInput(f"{path}: {text}")

    def texts(value):
        return isinstance(value, list) and value and all(isinstance(item, str) and item for item in value)

    check(isinstance(data, dict) and not set(data) - {"comment", "machines"}, "needs one key, `machines`")
    machines = data.get("machines")
    check(isinstance(machines, list) and machines, "`machines` must be a list with an entry")
    for number, machine in enumerate(machines, 1):
        check(isinstance(machine, dict), f"machine {number} is not an object")
        name = machine.get("name")
        check(isinstance(name, str) and name.isprintable() and name.strip(), f"machine {number} has no `name`")
        check(not set(machine) - KEYS, f"{name}: unknown key {', '.join(sorted(set(machine) - KEYS))}")
        check("reserve_gb" in machine, f"{name}: `reserve_gb` is missing")
        for key in ("reserve_gb", "pane_limit_gb", "disk_gb"):
            check(is_amount(machine.get(key, 0)), f"{name}: `{key}` is not a number from 0 to 1000000")
        if "on" in machine:
            check(is_machine(machine["on"]), f"{name}: `on` is not a name")
        check(texts(machine["clones"]) if "clones" in machine else "on" not in machine,
              f"{name}: `clones` must be a list of folders")
        if "free_check" in machine:
            free = machine["free_check"]
            check(isinstance(free, dict) and set(free) == {"command", "free"} and texts(free["command"])
                  and isinstance(free["free"], str) and free["free"].strip(),
                  f"{name}: `free_check` needs `command` (a list) and `free` (a text)")
        check(machine.get("open_until") is None or utc_time(machine["open_until"]) is not None,
              f"{name}: `open_until` is not a time such as 2026-01-31T12:00:00Z, or null")
        if "host_memory" in machine:
            host = machine["host_memory"]
            check(isinstance(host, dict) and set(host) - {"on"} == {"file", "reserve_gib"} and is_file(host["file"])
                  and is_amount(host["reserve_gib"]) and (host.get("on") is None or is_machine(host["on"])),
                  f"{name}: `host_memory` needs `file` (a path from / or ~/) and `reserve_gib` (a number from 0 to "
                  "1000000); `on` is a machine name or null")
    check(len({machine["name"] for machine in machines}) == len(machines), "two machines have the same name")
    return machines


# --- One read, on the machine itself --------------------------------------------------------------------------------

def read_facts(ask):
    """The facts of the machine that runs this. ask: commit, name, clones, folder, panes, free_check, host_file."""
    end = time.monotonic() + READ_LIMIT

    def left():
        return max(0.1, end - time.monotonic())

    def run(*command):
        code, out, _ = call(command, "", left())
        return out if code == 0 else None

    facts = dict.fromkeys(HOST_FACTS if ask.get("host_file") else FACTS)
    try:
        with open("/proc/meminfo", encoding="ascii") as handle:
            facts["mem_bytes"] = int(re.search(r"^MemAvailable:\s+(\d+) kB$", handle.read(), re.M)[1]) * 1024
    except (OSError, TypeError, ValueError):
        pass
    if ask.get("host_file"):
        facts["host_mem_bytes"] = host_memory(ask["host_file"])
    if ask["panes"]:
        units = [line.split()[0] for line in (run("systemctl", "--user", "list-units", "hc-hold-*", "--no-legend",
                                                  "--plain") or "").splitlines() if line.strip()]
        used = re.findall(r"^MemoryCurrent=([0-9]+)$", run("systemctl", "--user", "show", "-p", "MemoryCurrent", *units)
                          or "", re.M) if units else []
        # A group with an unknown size could be the fullest one.
        if used and len(used) == len(units):
            facts["panes_bytes"] = max(map(int, used))

    # Not abspath(): it drops a `..` together with the name before it, and that name can be a link to another folder.
    roots = [os.path.join(os.getcwd(), os.path.expanduser(root)) for root in ask["clones"]]
    for clone in [ask["folder"]] if ask["folder"] else clones_in(roots, ask["name"]):
        said = git(clone, "cat-file", "--batch-check", given=ask["commit"] + "\n", seconds=left())
        has = {(ask["commit"], "commit"): True, (ask["commit"], "missing"): False}.get(tuple(said.split()[:2]))
        if facts["clone"] is None or has:
            facts["clone"], facts["has_commit"] = clone, has
        if has:
            break
    place = facts["clone"] or next((root for root in roots if os.path.isdir(root)), None)
    try:
        disk = os.statvfs(place) if place else None
        facts["disk_bytes"] = disk.f_bavail * disk.f_frsize if disk else None
    except OSError:
        pass
    if ask["free_check"]:
        said = run(*map(os.path.expanduser, ask["free_check"]["command"]))
        if said is not None:
            lines = [line.strip() for line in said.splitlines() if line.strip()]
            facts["free"] = ask["free_check"]["free"].strip() in lines
            facts["free_answer"] = plain(lines[0]) if lines else None
    return facts


def read_text(path):
    """The text of a plain file of at most SAMPLE_BYTES, or None."""
    try:
        # O_NONBLOCK: the open of a pipe without a writer would wait.
        with open(os.open(os.path.expanduser(path), os.O_RDONLY | os.O_NONBLOCK), "rb") as handle:
            raw = handle.read(SAMPLE_BYTES + 1) if stat.S_ISREG(os.fstat(handle.fileno()).st_mode) else b""
        return raw.decode("utf-8") if len(raw) <= SAMPLE_BYTES else None
    except (OSError, ValueError):
        return None


def text_and_time(path):
    """The text of a file and the time on the machine that holds it: the collector wrote its time with this clock."""
    return {"text": read_text(path), "now": time.time()}


def utc_time(text):
    """The seconds of a time in exactly the form of SAMPLE_TIME, or None."""
    try:
        taken = datetime.datetime.strptime(text, SAMPLE_TIME).replace(tzinfo=datetime.timezone.utc)
        # strptime also takes 2026-1-1T12:0:0Z, so the time must be the same text when it is written again.
        return taken.timestamp() if taken.strftime(SAMPLE_TIME) == text else None
    except (ValueError, TypeError, OverflowError):
        return None


def fresh(checked_at, now):
    taken = utc_time(checked_at)
    return taken is not None and -SAMPLE_AHEAD <= now - taken <= SAMPLE_AGE


def host_memory(path):
    """The available bytes of the host in the sample of the collector, or None when the sample does not count."""
    try:
        # parse_constant: NaN and Infinity are no JSON, and int() refuses them.
        sample = parsed(read_text(path) or "", parse_constant=int)
        size = sample["host"]["available_bytes"]
        good = (fresh(sample["checked_at"], time.time()) and sample["state"] == "ready"
                and sample.get("fixture", False) is False)
    except (KeyError, TypeError):
        return None
    return size if good and type(size) is int and 0 <= size <= 2**63 else None


def host_facts(path):
    return {"host_mem_bytes": host_memory(path)}


def clones_in(roots, name):
    """The main checkouts in the folders whose folder name or remote gives the name."""
    for root in roots:
        try:
            entries = sorted(os.listdir(root))
        except OSError:
            continue
        for entry in entries:
            folder = os.path.join(root, entry)
            if not os.path.isdir(os.path.join(folder, ".git")):
                continue
            try:
                with open(os.path.join(folder, ".git/config"), encoding="utf-8", errors="replace") as handle:
                    urls = re.findall(r"^\s*url\s*=\s*(\S+)", handle.read(), re.M)
            except OSError:
                urls = []
            if name and name in (entry, *map(repo_name, urls)):
                yield folder


def safe_name(name):
    name = name[:-4] if name.endswith(".git") else name
    return name if re.fullmatch(r"[A-Za-z0-9._-]+", name) else None


def repo_name(address):
    """The name of the repository in the path of a Git address, or None. An address can hold a user, a password or a
    key: only the last part of its path counts, and an address of another form has no name."""
    found = re.fullmatch(r"(?:[a-z][a-z0-9+.-]*://[^/?#]*/|[^/:?#]+:(?!:|//))?([^?#@:]*)(?:[?#][^@]*)?",
                         address.strip(), re.I)
    return safe_name(found[1].rstrip("/").split("/")[-1]) if found else None


def plain(text):
    return "".join(char if char.isprintable() else " " for char in text)[:120].strip()


# --- Ask the machines -----------------------------------------------------------------------------------------------

def call(command, given, seconds, env=None):
    """(exit code, stdout, stderr); the code is None at the time limit, which ends the command and its children."""
    try:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True, errors="replace", start_new_session=True, env=env)
    except (OSError, ValueError) as error:
        return 127, "", str(error)
    try:
        out, err = process.communicate(given, timeout=seconds)
        return process.returncode, out, err
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except OSError:
            pass
        process.communicate()
        return None, "", ""


def git(folder, *args, given="", seconds=LIMIT):
    """What a read of Git prints, or "" when it fails. It fetches no missing object, asks nothing and writes no lock
    file. No GIT_ variable of the caller counts: one can name another repository, or a trace file to write. The
    trace2 targets in the Git setting of the user are off too."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="none", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C",
               GIT_TRACE2="0", GIT_TRACE2_EVENT="0", GIT_TRACE2_PERF="0")
    code, out, _ = call(["git", "-C", folder, *args], given, seconds, env)
    return out.strip() if code == 0 else ""


def unique(pairs):
    """An object of JSON. json alone keeps the last value of a key that is there two times."""
    if len(dict(pairs)) != len(pairs):
        raise ValueError("a key is there two times")
    return dict(pairs)


def parsed(text, **more):
    try:
        return json.loads(text, object_pairs_hook=unique, **more)
    except (ValueError, RecursionError):
        return None


def checked(code, out, names=FACTS):
    """The facts in the answer of a machine, or None when the answer is not exactly what read_facts prints."""
    facts = parsed(out)
    if code != 0 or not isinstance(facts, dict) or set(facts) != set(names):
        return None
    known = {key: value for key, value in facts.items() if value is not None}
    # type() and not isinstance(): True is no number here, and NaN is no int.
    good = all(type(value) is names[key] and (type(value) is not int or 0 <= value <= 2**63) for key, value in known.items())
    # Facts that belong together: a commit needs a clone, an answer needs a result, and "free" needs an answer.
    good = good and re.match(r"/[^\0-\x1f\x7f-\x9f]*\Z", known.get("clone", "/")) and not (
        "has_commit" in known and "clone" not in known or "free_answer" in known and "free" not in known
        or known.get("free") and "free_answer" not in known)
    return facts if good and plain(known.get("free_answer", "")) == known.get("free_answer", "") else None


def failure(code, out, err):
    if code is None:
        return f"{LIMIT} seconds passed"
    if code == 0:
        return "its answer is not valid"
    for text in (out, err):
        try:
            return plain(str(parsed(text)["error"]["message"]))
        except (KeyError, TypeError):
            pass
    return plain((err.strip().splitlines() or [f"exit {code}"])[-1])


def hc_env():
    """The environment for `hc`, or None when no herdr-core runs here. An hc that finds no core starts one, but not when
    it cannot make its state folder; the socket of the running core comes from the lock file of that core."""
    state = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    try:
        with open(os.path.join(state, "herdr-core", os.environ.get("HC_SESSION") or "default", "core.lock"),
                  encoding="utf-8") as handle:
            path = handle.read().strip()
    except (OSError, ValueError):
        return None
    return {**os.environ, "XDG_STATE_HOME": os.devnull, "HC_SOCKET": path} if os.path.isabs(path) else None


def machine_states(hc, env):
    """({name: state}, None), or (None, the problem)."""
    if not hc:
        return None, "hc is not installed here"
    if not env:
        return None, "herdr-core does not run here"
    code, out, err = call([hc, "machine", "ls", "--json"], "", LIMIT, env)
    try:
        states = {machine["name"]: machine["state"] for machine in parsed(out)["machines"]}
    except (KeyError, TypeError):
        states = None
    if code != 0 or states is None or not all(isinstance(text, str) for pair in states.items() for text in pair):
        return None, "hc machine ls: " + failure(code, out, err)
    return states, None


def run_on(on, function, value, hc, env, states):
    """((exit code, stdout, stderr), None) of one function of this file that ran on a machine, or (None, the problem).
    on: a name of `hc machine ls`, or None for this machine. states() gives what machine_states gives."""
    with open(__file__, encoding="utf-8") as handle:
        source = handle.read()
    # The question goes with the source, so no option of this program reads a question from outside.
    given = f"{source}\nprint(json.dumps({function.__name__}(json.loads({json.dumps(value)!r}))))\n"
    command = [sys.executable, "-B", "-I", "-c", READER]
    if on is None:
        return call(command, given, LIMIT), None
    known, problem = states()
    if problem:
        return None, problem
    if known.get(on) != "connected":
        return None, f"hc machine ls: {plain(known.get(on, 'not in the list'))}"
    command = [hc, "exec", "-i", "--on", on, "--timeout", str(LIMIT), "--", "python3", *command[1:]]
    return call(command, given, LIMIT + 1, env), None


def ask_machine(machine, ask, hc, env, states):
    """(facts, None), or (None, the problem)."""
    answer, problem = run_on(machine.get("on"), read_facts, ask, hc, env, states)
    if problem:
        return None, problem
    facts = checked(*answer[:2], HOST_FACTS if ask["host_file"] else FACTS)
    return facts, None if facts else failure(*answer)


def ask_host(host, hc, env, states):
    """(the facts of HOST, None or why the memory is not known), from the machine that `on` of host_memory names."""
    answer, problem = run_on(host["on"], host_facts, host["file"], hc, env, states)
    facts = None if problem else checked(*answer[:2], HOST)
    if facts is None:
        problem = problem or failure(*answer)
    elif facts["host_mem_bytes"] is None:
        problem = f"no valid sample of the last {SAMPLE_AGE} seconds in its file"
    return facts or dict.fromkeys(HOST), problem and plain(f"{host['on'] or 'this machine'}: {problem}")


def repository(folder):
    """(the folder, its last commit, the name of its repository or None)."""
    commit, common = git(folder, "rev-parse", "-q", "--verify", "HEAD^{commit}"), git(folder, "rev-parse", "--git-common-dir")
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit) or not common:
        raise BadInput(f"{folder}: no Git repository with a commit")
    # A linked worktree has its own name; the remote, or else the folder of the main checkout, names the repository.
    common = os.path.realpath(os.path.join(folder, common))
    main_folder = os.path.dirname(common) if os.path.basename(common) == ".git" else common
    name = repo_name(git(folder, "config", "--get", "remote.origin.url")) or safe_name(os.path.basename(main_folder))
    return os.path.abspath(folder), commit, name


def main(argv):
    parser = argparse.ArgumentParser(prog="herdr-place", formatter_class=argparse.RawDescriptionHelpFormatter,
                                     description=__doc__.split("\n\nUsage:")[0], epilog=__doc__.split("\n\n", 2)[2])
    parser.add_argument("folder", nargs="?", default=".")
    parser.add_argument("--sessions", type=int, default=7)
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args(argv)
    try:
        if options.sessions < 1:
            raise BadInput("--sessions must be 1 or more")
        machines = load_machines(setting_path())
        folder, commit, name = repository(os.path.expanduser(options.folder))
    except BadInput as error:
        print(f"herdr-place: {error}", file=sys.stderr)
        return 2
    # A host_memory with the key `on` is a read of its own, beside the read of its machine.
    hosts = [machine["host_memory"] if "on" in machine.get("host_memory", {}) else None for machine in machines]
    hc, env = shutil.which("herdr-core") or shutil.which("hc"), hc_env()
    with ThreadPoolExecutor(2 * len(machines) + 1) as pool:
        named = any("on" in machine for machine in machines) or any(host and host["on"] for host in hosts)
        states = pool.submit(machine_states, hc, env).result if named else None

        def ask(machine, host):
            return ask_machine(machine, {"commit": commit, "name": name, "clones": machine.get("clones", []),
                                         "folder": None if "on" in machine else folder,
                                         "panes": machine.get("pane_limit_gb") is not None,
                                         "free_check": machine.get("free_check"),
                                         "host_file": None if host else machine.get("host_memory", {}).get("file")},
                               hc, env, states)
        samples = [pool.submit(ask_host, host, hc, env, states) if host else None for host in hosts]
        answers = list(pool.map(ask, machines, hosts))
    entries = []
    for machine, (facts, problem), sample in zip(machines, answers, samples):
        host, host_problem = sample.result() if sample else ({}, None)
        entries.append(judge(machine, facts and {**facts, **host}, options.sessions, problem, host_problem))
    result = {"version": 1, "sessions": options.sessions, "need_gb": options.sessions + CHECK_GB, "commit": commit,
              "proposal": next((entry["name"] for entry in entries if entry["fits"]), None), "machines": entries}
    print(json.dumps(result) if options.json else text_of(result))
    return 0 if result["proposal"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
