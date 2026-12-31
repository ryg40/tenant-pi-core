"""The known values of the model fields of the Configuratr app page: GET /api/v1/configuratr/known.

A list is what a program or a table of this computer names now, for each harness of the edition (edition.harnesses):

- Pi: `pi --list-models` with the profile of the page: the providers that Pi can use, each with its models. A pair
  outside the list can still start: Pi also takes a model of its cached catalogue that the account of the provider
  leaves out, or one that it finds only at a start (findInitialModel of its dist/core/model-resolver.js).
- Claude Code: no command lists its models. The full model IDs are those of the model table of the Herdr skill
  (model_table.py), and a short name is a name of a row that is also a word of its model ID (opus of
  claude-opus-5-6): the table's own names, such as opus5.6, mean nothing to Claude Code.
- agy: the first column of `agy models`.
- `herdr` of each harness: the names of the model table, which spawn.py takes in the role table.

A harness whose list cannot be read is left out, and the page then shows its text field. The same happens to a harness
that the caller does not name: no program of it runs. A list limits no save:
configuratr_write.py takes each text as before. The lists run programs, so the page asks for them after its first paint,
and the server keeps them as it keeps the inventory (configuratr_page.Inventory with `read`).

The programs run with fixed arguments, no shell, TIMEOUT and OUTPUT_LIMIT. Only the names of providers and models leave
their output, and only from a line that has the form of a row. Python 3 standard library only.
"""
from concurrent.futures import ThreadPoolExecutor
import contextlib
import importlib.util
import os
from pathlib import Path
import re
import select
import shutil
import signal
import subprocess
import threading
import time

import configuratr_page as page
import edition

TIMEOUT = 20
OUTPUT_LIMIT = 1024 * 1024
# The runtime line of a launcher of the kit (LAUNCHER_RUNTIME of scripts/kit_inventory.py).
RUNTIME_LINE = '# tenant-pi runtime: '
# A row of `pi --list-models` (dist/cli/list-models.js): provider, model, context, max-out, thinking, images. The columns
# are two spaces or more apart, so a name can hold a space.
PI_NAME = r'([^\x00-\x20\x7f][^\x00-\x1f\x7f]{0,199}?)'
PI_ROW = re.compile(rf'{PI_NAME} {{2,}}{PI_NAME}(?: {{2,}}\d+(?:\.\d+)?[KM]?){{2}}(?: {{2,}}(?:yes|no)){{2}} *')
AGY_SLUG = re.compile(r'([a-z0-9][a-z0-9._-]*)\t+\S')  # as AGY_SLUG of spawn.py
# The programs that run now, for stop(). None after it: no program starts any more.
lock = threading.Lock()
running = set()


def end_group(child):
    """End the process group of a program. Whether something of it was still there."""
    try:
        os.killpg(child.pid, signal.SIGKILL)
        return True
    except (ProcessLookupError, PermissionError):  # macOS gives the second one for a group that has only exited.
        return False


def stop():
    """End the programs that run now and start no other: this process ends, and it waits for its reads."""
    global running
    with lock:
        for child in running or ():
            end_group(child)
        running = None


def output(args, env=os.environ, **options):
    """The output of a program, or None: it is missing, fails, is late, prints more than OUTPUT_LIMIT or leaves a child
    behind. It has a process group of its own, and nothing of the group stays. It does not get edition.PRIVATE_ENV."""
    end = time.monotonic() + TIMEOUT
    env = {name: value for name, value in env.items() if name != edition.PRIVATE_ENV}
    with lock:
        if running is None:
            return None
        try:
            child = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     start_new_session=True, env=env, **options)
        except OSError:
            return None
        running.add(child)
    text, chunk, code = b'', None, None
    try:
        with child.stdout as pipe:
            while chunk != b'' and len(text) <= OUTPUT_LIMIT and select.select(
                    [pipe], [], [], max(0, end - time.monotonic()))[0]:
                chunk = os.read(pipe.fileno(), 65536)
                text += chunk
        if chunk == b'':
            with contextlib.suppress(subprocess.TimeoutExpired):
                code = child.wait(max(0, end - time.monotonic()))
    finally:  # Also when the read raises: select takes no descriptor above 1023.
        if end_group(child):
            code = None  # The program itself or a child of it was still there.
        with lock:
            if running is not None:
                running.discard(child)
        child.wait()
    return text.decode('utf-8', 'replace') if code == 0 else None


def program(name):
    """The path of a program in PATH or in ~/.local/bin, which the PATH of a service can lack."""
    return shutil.which(name) or shutil.which(name, path=str(Path.home() / '.local' / 'bin'))


def pi_program():
    """The Pi runtime that the `pi` launcher of the kit records, else `pi`. The launcher itself always takes its own
    profile, and the page can have another one."""
    launcher = Path.home() / '.local' / 'bin' / 'pi'
    if page.launcher_profile(Path.home()) is not None:
        for line in launcher.read_text(encoding='utf-8', errors='replace').splitlines():
            if line.startswith(RUNTIME_LINE):
                return program(line[len(RUNTIME_LINE):].strip())
    return program('pi')


def pi_groups(profile):
    """[{provider, models}] of `pi --list-models` in its order, or None. The profile is also the working folder, so no
    project settings count."""
    found = pi_program()
    if not found:
        return None
    # Node is beside the runtime, and the PATH of a service can lack that folder (the launcher adds it too).
    path = os.pathsep.join((os.path.dirname(found), os.environ.get('PATH', os.defpath)))
    text = output([found, '--list-models'], cwd=str(profile),
                  env={**os.environ, 'PI_CODING_AGENT_DIR': str(profile), 'PATH': path})
    groups = {}
    for row in filter(None, map(PI_ROW.fullmatch, (text or '').splitlines())):
        groups.setdefault(row[1], []).append(row[2])
    return [{'provider': provider, 'models': names(groups[provider])} for provider in names(groups)]


def agy_groups():
    found = program('agy')
    text = output([found, 'models']) if found else None
    slugs = [match.group(1) for match in map(AGY_SLUG.match, (text or '').splitlines()) if match]
    return [{'provider': '', 'models': names(slugs)}] if slugs else None


def table_rows():
    """The rows of the model table of the Herdr skill, checked by its model_table.py; none without a valid table."""
    path = edition.KIT.joinpath(*edition.MARKERS, 'model_table.py')
    try:
        spec = importlib.util.spec_from_file_location('herdr_model_table', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except OSError:
        return []
    try:
        table = module.load()
    except module.TableError:
        return []
    return table['rows'] if table else []


def names(found):
    """Each name once, without a name that the scrub of the page changes: the rest of it is no name."""
    return [name for name in dict.fromkeys(found) if page.scrub(name) == name]


def claude_lists(rows):
    """(short names, groups or None) of Claude Code from the rows of the model table."""
    short, models = [], []
    for row in (row for row in rows if row['harness'] == 'claude'):
        for account in row['accounts'].values():
            models.append(account['model'])
            short += [name for name in (row['alias'], *row.get('also', [])) if name in account['model'].split('-')]
    return names(short), [{'provider': '', 'models': names(models)}] if models else None


def lists(profile, harnesses=None):
    """[{harness, short, herdr, groups}] for each harness of the edition whose list was read. `harnesses`: only these,
    for a caller with an edition of its own."""
    kept = [harness for harness in edition.harnesses() if harnesses is None or harness in harnesses]
    rows = [row for row in table_rows() if row['harness'] in kept]
    short, claude = claude_lists(rows)
    with ThreadPoolExecutor() as pool:
        try:
            reads = {harness: pool.submit(*run) for harness, run in (('pi', (pi_groups, profile)),
                                                                     ('agy', (agy_groups,))) if harness in kept}
            groups = {'claude': claude, **{harness: read.result() for harness, read in reads.items()}}
        except (KeyboardInterrupt, SystemExit):  # A caller that reads in its main thread is told to end.
            stop()
            raise
    return [{'harness': harness, 'short': short if harness == 'claude' else [],
             'herdr': names(name for row in rows if row['harness'] == harness
                            for name in (row['alias'], *row.get('also', []))),
             'groups': groups[harness]} for harness in kept if groups[harness]]


def read(kit, profile):
    """The run of a configuratr_page.Inventory that keeps the lists: its `items` are {harness: list}. No list is a
    result too, and it replaces the lists of before."""
    return {'items': {one['harness']: one for one in lists(profile)}, 'error': None}
