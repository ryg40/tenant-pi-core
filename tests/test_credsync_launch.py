"""Each start of an agent by the kit passes credsync-launch.sh. The agent is a stand-in.

credsync is not part of the kit. The tests use a small stand-in for it; CREDSYNC_BIN=<path of its program> runs them
with the real one.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import kit_commands  # noqa: E402

WRAPPER = str(kit_commands.CREDSYNC_LAUNCH)
STAND_IN = '''#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys
if sys.argv[1] == 'check':
    print(json.dumps({'state': 'no file', 'names': []}))
    sys.exit(1)
command = sys.argv[sys.argv.index('--') + 1:]
top = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()
record = pathlib.Path(os.environ['HOME'], '.local/state/tenant-credsync/starts.jsonl')
record.parent.mkdir(parents=True, exist_ok=True)
with record.open('a') as out:
    out.write(json.dumps({'repository': top or None, 'program': os.path.basename(command[0])}) + '\\n')
os.execvp(command[0], command)
'''


class CredsyncLaunch(unittest.TestCase):
    def setUp(self):
        # A space in each path: the wrapper and the launchers must quote them.
        self.root = Path(tempfile.mkdtemp(prefix='credsync launch test ')).resolve()
        self.home, self.tools = self.root / 'home', self.root / 'bin'
        self.sub = self.root / 'repo/sub folder'
        for folder in (self.home, self.tools, self.sub):
            folder.mkdir(parents=True)
        subprocess.run(['git', 'init', '-q', str(self.sub.parent)], check=True)
        self.pi = self.program('pi', '#!/bin/sh\nprintf "%s\\n" "started" "$@"\n')
        self.launcher = self.program('pi-core', kit_commands.core_text(self.home, self.pi))
        self.env = {'PATH': f'{self.tools}:/usr/local/bin:/usr/bin:/bin', 'HOME': str(self.home)}
        self.config = self.home / '.config'

    def program(self, name, text):
        path = self.tools / name
        path.write_text(text)
        path.chmod(0o700)
        return path

    def credsync(self):
        real = os.environ.get('CREDSYNC_BIN')
        if real:
            (self.tools / 'credsync').symlink_to(real)
        else:
            self.program('credsync', STAND_IN)

    def start(self, *command, cwd=None, words=('two words',)):
        """The stderr of one start. The agent must run with its arguments in each case."""
        done = subprocess.run([*map(str, command), *words], cwd=cwd or self.sub, env=self.env,
                              capture_output=True, text=True, timeout=30)
        self.assertEqual((0, '\n'.join(['started', *words, ''])), (done.returncode, done.stdout), done.stderr)
        return done.stderr

    def lines(self):
        record = self.home / '.local/state/tenant-credsync/starts.jsonl'
        return [json.loads(line)['repository'] for line in record.read_text().splitlines()] if record.exists() else []

    def test_each_start_leaves_one_line_with_its_repository(self):
        self.credsync()
        repository = str(self.sub.parent)
        self.start(self.launcher, cwd=self.sub.parent)
        self.assertEqual([repository], self.lines())
        self.start(self.launcher)
        self.assertEqual([repository] * 2, self.lines())
        # spawn.py puts the wrapper before a launcher that uses the wrapper too: still one start.
        self.start('/bin/sh', WRAPPER, self.launcher)
        self.assertEqual([repository] * 3, self.lines())
        # An agent that starts another agent makes a second start.
        agent = self.program('agent', f'#!/bin/sh\n"{self.launcher}" "$@"\n')
        self.start('/bin/sh', WRAPPER, agent)
        self.assertEqual([repository] * 5, self.lines())

    def test_a_question_to_the_program_leaves_no_line(self):
        self.credsync()
        (self.sub / '.credsync.json').write_text('{}')
        for question in ('--help', '-h', '--version', '-v', '--list-models'):
            self.start(self.launcher, words=(question,))
        self.assertEqual([], self.lines())

    def test_without_credsync_a_start_is_quiet_unless_it_was_set_up(self):
        self.env['PATH'] = str(self.tools)  # the computer can have a credsync in a system folder
        self.assertEqual('', self.start(self.launcher))
        (self.config / 'tenant-credsync').mkdir(parents=True)
        self.assertNotEqual('', self.start(self.launcher))

    def test_the_setting_brings_the_starts_of_before_back(self):
        self.credsync()
        machine = self.config / 'herdr-skill/resources.json'
        machine.parent.mkdir(parents=True)
        machine.write_text(json.dumps({'launch': {'credsync_every_start': False}}, indent=2))
        self.assertEqual('', self.start(self.launcher))
        self.assertEqual([], self.lines())
        # Before, a project file in the start folder was the condition.
        (self.sub / '.credsync.json').write_text('{}')
        self.start(self.launcher)
        self.assertEqual(1, len(self.lines()))


if __name__ == '__main__':
    unittest.main()
