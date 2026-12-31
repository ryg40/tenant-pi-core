"""Tests for Travelr session job creation, secret scrubbing, outbox delivery, seen marks, and put validation."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SERVER_DIR = ROOT / 'packages/servr/server'
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

import edition  # noqa: E402
import travelr_job  # noqa: E402

# The harnesses of the edition of this tree: a job test of another harness does not run in it.
EDITION = edition.harnesses()
SERVR = ROOT / 'packages/servr/skills/servr/scripts/servr'
ARTIFACTR = ROOT / 'packages/servr/skills/artifactr/scripts/artifactr'

FAKE_SSH = """#!/bin/sh
echo call >> "$FAKE_SSH_LOG"
if [ -n "$FAKE_SSH_INSIDE" ] || [ -n "$FAKE_SSH_EXIT" ]; then exit "${FAKE_SSH_EXIT:-255}"; fi
export FAKE_SSH_INSIDE=1
while [ $# -gt 0 ] && [ "$1" != "--" ]; do shift; done
cd "$FAKE_SSH_HOME" || exit 255
unset XDG_STATE_HOME XDG_CONFIG_HOME XDG_DATA_HOME
HOME="$FAKE_SSH_HOME" exec sh -c "$3"
"""


def _iso(dt):
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _set_old_mtime(path, minutes=15):
    ts = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).timestamp()
    os.utime(path, (ts, ts))


def _pi_dir_name(cwd):
    return '--' + re.sub(r'[/\\:]', '-', re.sub(r'^[/\\]', '', str(cwd))) + '--'


def _claude_dir_name(cwd):
    return re.sub(r'[/.]', '-', str(cwd))


def _write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(json.dumps(row) for row in rows) + '\n', encoding='utf-8')


class DummiesReportTests(unittest.TestCase):
    def test_detailed_syntax_2_gives_its_first_paragraph(self):
        text = ('The fix is merged.\n\n> **Warning:** The tag is public.\n\n## ✓ Done\n\n'
                '1. **Fix** - The fix is on main.\n\n---\n\n## Agent\n\n- **[A]** Read the log.')
        self.assertEqual('The fix is merged.', travelr_job.extract_dummies_report(text))

    def test_shared_reader_cases_give_the_same_class(self):
        cases = json.loads((ROOT / 'packages/tenantext/test/report-reader-cases.json').read_text(encoding='utf-8'))
        for case in cases['cases']:
            with self.subTest(case['name']):
                found = travelr_job.extract_dummies_report(case['text']) is not None
                self.assertEqual(case['class'] == 'report', found)


class ProjectScopeTests(unittest.TestCase):
    """Only the sessions of this project are chosen: the excerpts go to a model provider under its name."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='travelr-scope-test-')
        self.addCleanup(temp.cleanup)
        self.base = Path(os.path.realpath(temp.name))
        self.home = self.base / 'home'
        self.demo = self.base / 'demo'
        self.wt = self.base / 'trees' / 'demo-topic'
        self.neighbours = (self.base / 'demo-private', self.base / 'trees' / 'demo-topic-private')
        for folder in (self.demo / 'sub', self.wt.parent, *self.neighbours):
            folder.mkdir(parents=True)
        identity = ('-c', 'user.name=test', '-c', 'user.email=test@example.invalid')
        for words in (('init', '-q'), (*identity, 'commit', '-q', '--allow-empty', '-m', 'first'),
                      ('worktree', 'add', '-q', str(self.wt), '-b', 'topic')):
            subprocess.run(['git', *words], cwd=self.demo, check=True, capture_output=True)
        env = {'HOME': str(self.home), 'PI_CODING_AGENT_DIR': str(self.home / '.pi' / 'agent')}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)

    def chosen(self, harness, cwd):
        main_root, _name, has_git, worktrees = travelr_job.resolve_repo(str(cwd))
        return {sid for _mtime, _path, sid in
                travelr_job.find_candidate_transcripts(harness, str(cwd), main_root, has_git, worktrees)}

    def check(self, harness, expected):
        for cwd in (self.demo, self.demo / 'sub', self.wt):
            with self.subTest(harness=harness, cwd=cwd.name):
                self.assertEqual(expected, self.chosen(harness, cwd))

    def test_pi_takes_no_session_of_a_neighbour(self):
        profiles = (self.home / '.pi' / 'agent', self.home / '.pi' / 'profiles' / 'other')

        def session(profile, folder, sid, cwd):
            path = profile / 'sessions' / _pi_dir_name(folder) / f'x_{sid}.jsonl'
            header = {'type': 'session', 'id': sid}
            _write_jsonl(path, [{**header, 'cwd': str(cwd)} if cwd else header])
            _set_old_mtime(path)

        for number, profile in enumerate(profiles):
            session(profile, self.demo, f'main-{number}', self.demo)
            session(profile, self.demo / 'sub', f'sub-{number}', self.demo / 'sub')
            session(profile, self.wt, f'wt-{number}', self.wt)
            for neighbour in self.neighbours:
                session(profile, neighbour, f'{neighbour.name}-{number}', neighbour)
        # The same folder name as demo/private, and a session that names no folder.
        session(profiles[0], self.demo / 'private', 'same-name', self.base / 'demo-private')
        session(profiles[0], self.demo, 'no-cwd', None)
        self.check('pi', {f'{kind}-{number}' for kind in ('main', 'sub', 'wt') for number in (0, 1)})

    def test_only_git_says_which_repository_a_folder_belongs_to(self):
        # Defect: the path decided, so another repository below the checkout, or in the old place of a worktree, and
        # a gone folder behind a link to the outside counted as this project.
        nested = self.demo / 'nested'
        subprocess.run(['git', 'worktree', 'remove', str(self.wt)], cwd=self.demo, check=True, capture_output=True)
        for other in (nested, self.wt):
            subprocess.run(['git', 'init', '-q', str(other)], check=True, capture_output=True)
        # Git still lists the old place as a worktree of demo.
        subprocess.run(['git', 'worktree', 'add', '-q', '-f', str(self.base / 'moved'), 'topic'], cwd=self.demo,
                       check=True, capture_output=True)
        (self.demo / '.git' / 'worktrees' / 'moved' / 'gitdir').write_text(f'{self.wt}/.git\n', encoding='utf-8')
        self.assertIn(str(self.wt), travelr_job.resolve_repo(str(self.demo))[3])
        (self.demo / 'alias').symlink_to(self.neighbours[0])
        folders = {'gone': self.demo / 'gone' / 'sub', 'nested': nested, 'replaced': self.wt,
                   'behind-link': self.demo / 'alias' / 'gone', 'not-a-path': f'{self.demo}/x\0y'}
        for sid, cwd in folders.items():
            path = self.home / '.pi' / 'agent' / 'sessions' / _pi_dir_name(self.demo) / f'x_{sid}.jsonl'
            _write_jsonl(path, [{'type': 'session', 'id': sid, 'cwd': str(cwd)}])
            _set_old_mtime(path)
        self.assertEqual({'gone'}, self.chosen('pi', self.demo))

    @unittest.skipUnless('claude' in EDITION, 'this edition has no Claude Code')
    def test_claude_takes_no_session_of_a_project_with_the_same_folder_name(self):
        # Claude Code writes `/` and `.` as `-`: both folders of the pair have one session folder.
        other = self.base / 'trees-demo-topic'
        other.mkdir()
        self.assertEqual(_claude_dir_name(self.wt), _claude_dir_name(other))
        for sid, cwd in (('own', self.wt), ('other', other), ('none', None)):
            path = self.home / '.claude' / 'projects' / _claude_dir_name(self.wt) / f'{sid}.jsonl'
            # A `cd` of the session changes the later `cwd`; the first one names the start folder.
            _write_jsonl(path, [{'type': 'mode'}, *([{'type': 'user', 'cwd': str(cwd)},
                                                     {'type': 'user', 'cwd': str(self.wt)}] if cwd else [])])
            _set_old_mtime(path)
        self.check('claude', {'own'})

    def test_without_git_only_the_start_folder_counts(self):
        # Defect: a start in a folder above other projects, for example the home folder, took all of them.
        above = self.base / 'above'
        for sid, cwd in (('own', above), ('inside', above / 'project')):
            cwd.mkdir()
            path = self.home / '.pi' / 'agent' / 'sessions' / _pi_dir_name(cwd) / f'x_{sid}.jsonl'
            _write_jsonl(path, [{'type': 'session', 'id': sid, 'cwd': str(cwd)}])
            _set_old_mtime(path)
        self.assertEqual({'own'}, self.chosen('pi', above))
        if 'agy' in EDITION:
            root = self.home / '.gemini' / 'antigravity-cli'
            _write_jsonl(root / 'history.jsonl', [{'conversationId': 'own', 'workspace': str(above)},
                                                  {'conversationId': 'inside', 'workspace': str(above / 'project')}])
            for sid in ('own', 'inside', 'none'):
                path = root / 'brain' / sid / '.system_generated' / 'logs' / 'transcript.jsonl'
                _write_jsonl(path, [{'type': 'USER_INPUT'}])
                _set_old_mtime(path)
            with self.subTest(harness='agy'):
                self.assertEqual({'own'}, self.chosen('agy', above))


class TravelrJobTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='travelr-job-test-')
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.home = self.base / 'home'
        self.home.mkdir(mode=0o700)
        self.repo = self.base / 'sample-repo'
        self.repo.mkdir()
        self.pi_dir = self.home / '.pi' / 'agent'
        self.pi_dir.mkdir(parents=True)
        self.env = {
            'HOME': str(self.home),
            'PATH': os.environ.get('PATH', ''),
            'PI_CODING_AGENT_DIR': str(self.pi_dir),
            'PYTHONDONTWRITEBYTECODE': '1',
            'PYTHONIOENCODING': 'utf-8',
            'SERVR_TRAVELR_NO_RUN': '1',
        }
        self.travelr_dir = self.home / '.local' / 'state' / 'tenant-servr' / 'travelr'

    def run_servr(self, *args, stdin_bytes=None, extra_env=None):
        env = dict(self.env)
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            [str(SERVR), *args],
            input=stdin_bytes,
            capture_output=True,
            env=env,
            timeout=60,
        )

    def write_pi_session(self, session_id, user_lines, role_line=None, minutes_ago=15,
                         report='**OUTCOME** Finished the sample work cleanly\n- **[1]** Done: Updated module.\n**Next:** None. Work complete.'):
        now = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
        sess_dir = self.pi_dir / 'sessions' / _pi_dir_name(self.repo)
        path = sess_dir / f'2026-11-28T10-00-00-000Z_{session_id}.jsonl'
        rows = [
            {'type': 'session', 'version': 3, 'id': session_id, 'timestamp': _iso(now - timedelta(minutes=5)),
             'cwd': str(self.repo)},
        ]
        if role_line:
            rows.append({
                'type': 'message',
                'timestamp': _iso(now - timedelta(minutes=4)),
                'message': {'role': 'system', 'sections': {'addendum': role_line}, 'content': []},
            })
        for idx, line in enumerate(user_lines):
            rows.append({
                'type': 'message',
                'timestamp': _iso(now - timedelta(minutes=3 - idx)),
                'message': {'role': 'user', 'content': [{'type': 'text', 'text': line}]},
            })
        rows.append({
            'type': 'message',
            'timestamp': _iso(now),
            'message': {
                'role': 'assistant',
                'content': [{'type': 'text', 'text': report}],
            },
        })
        _write_jsonl(path, rows)
        _set_old_mtime(path, minutes=minutes_ago)
        return path

    def test_task_session_makes_no_job_and_coordinator_makes_one(self):
        self.write_pi_session('worker-sess-1', ['Start task one.', 'Finish task one.'],
                              role_line='# Role: worker\nYou implement one bounded change.', minutes_ago=20)
        self.write_pi_session('coord-sess-1', ['Plan the next milestone.', 'Check the diff and wrap up.'],
                              role_line=None, minutes_ago=15)

        done = self.run_servr('travelr', 'job', '--harness', 'pi', '--cwd', str(self.repo))
        self.assertEqual(0, done.returncode, done.stderr.decode('utf-8', 'replace'))

        jobs = sorted((self.travelr_dir / 'jobs').glob('*.json'))
        self.assertEqual(1, len(jobs))
        job = json.loads(jobs[0].read_text(encoding='utf-8'))
        self.assertEqual('pi', job['harness'])
        self.assertEqual('sample-repo', job['repo'])
        self.assertEqual(['pi', 'coord-sess-1'], job['sessionKey'].split(':')[-2:])
        self.assertEqual(1, job['schemaVersion'])
        self.assertIsNotNone(job['outcome'])
        self.assertGreaterEqual(len(job['events']), 2)

    def test_lone_surrogate_in_report_does_not_stop_the_job(self):
        self.write_pi_session('coord-sess-2', ['Plan the next milestone.', 'Check the diff and wrap up.'],
                              report='**OUTCOME** The check name is \ud800.\n- **[1]** Done: The check passed.\n'
                                     '**Next:** None. No work is left.')

        done = self.run_servr('travelr', 'job', '--harness', 'pi', '--cwd', str(self.repo))
        self.assertEqual(0, done.returncode, done.stderr.decode('utf-8', 'replace'))
        jobs = sorted((self.travelr_dir / 'jobs').glob('*.json'))
        self.assertEqual(1, len(jobs))
        self.assertIn('The check name is', json.loads(jobs[0].read_text(encoding='utf-8'))['outcome'])

    @unittest.skipUnless('claude' in EDITION, 'this edition has no Claude Code')
    def test_credential_shaped_user_line_is_dropped(self):
        now = datetime.now(timezone.utc) - timedelta(minutes=15)
        token = ''.join(['gh', 'p_', 'a1B2c3' * 6])
        sess_dir = self.home / '.claude' / 'projects' / _claude_dir_name(self.repo)
        path = sess_dir / 'claude-coord-1.jsonl'
        rows = [
            {
                'type': 'user', 'isSidechain': False, 'sessionId': 'claude-coord-1', 'cwd': str(self.repo),
                'timestamp': _iso(now - timedelta(minutes=4)),
                'message': {'role': 'user', 'content': 'Please review the queue layout.'},
            },
            {
                'type': 'user', 'isSidechain': False, 'sessionId': 'claude-coord-1',
                'timestamp': _iso(now - timedelta(minutes=3)),
                'message': {'role': 'user', 'content': 'Use this key ' + token + ' for the check.'},
            },
            {
                'type': 'assistant', 'isSidechain': False, 'sessionId': 'claude-coord-1',
                'timestamp': _iso(now),
                'message': {
                    'id': 'msg-1', 'role': 'assistant',
                    'content': [{'type': 'text', 'text': 'Reviewed the queue layout and left no secrets.'}],
                },
            },
        ]
        _write_jsonl(path, rows)
        _set_old_mtime(path, minutes=15)

        done = self.run_servr('travelr', 'job', '--harness', 'claude', '--cwd', str(self.repo))
        self.assertEqual(0, done.returncode, done.stderr.decode('utf-8', 'replace'))

        jobs = sorted((self.travelr_dir / 'jobs').glob('*.json'))
        self.assertEqual(1, len(jobs))
        job = json.loads(jobs[0].read_text(encoding='utf-8'))
        owner_texts = [ev['text'] for ev in job['events'] if ev['type'] == 'owner']
        self.assertEqual(['Please review the queue layout.'], owner_texts)
        self.assertNotIn(token, jobs[0].read_text(encoding='utf-8'))

    def test_failed_send_keeps_outbox_and_next_run_sends_it(self):
        remote_home = self.base / 'remote-home'
        (remote_home / '.local' / 'bin').mkdir(parents=True)
        (remote_home / '.local' / 'bin' / 'servr').symlink_to(SERVR)
        fake_ssh = self.base / 'fake-ssh'
        fake_ssh.write_text(FAKE_SSH, encoding='utf-8')
        fake_ssh.chmod(0o755)
        call_log = self.base / 'ssh-calls'

        cfg_path = self.home / '.config' / 'tenant-servr' / 'config.json'
        cfg_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        cfg_path.write_text(json.dumps({'remote': 'remote-host'}) + '\n', encoding='utf-8')
        cfg_path.chmod(0o600)

        self.write_pi_session('remote-sess-1', ['Check outbox behavior.', 'Queue this session.'], minutes_ago=15)

        # A plain PATH: the fake remote side must find the servr of this tree in ~/.local/bin, not an installed one.
        base_ssh_env = {
            'PATH': '/usr/bin:/bin',
            'SERVR_SSH_COMMAND': shlex.quote(str(fake_ssh)),
            'FAKE_SSH_HOME': str(remote_home),
            'FAKE_SSH_LOG': str(call_log),
        }
        # First run: SSH fails with 255 -> exits 0 and keeps job in outbox.
        first = self.run_servr(
            'travelr', 'job', '--harness', 'pi', '--cwd', str(self.repo),
            extra_env={**base_ssh_env, 'FAKE_SSH_EXIT': '255'},
        )
        self.assertEqual(0, first.returncode, first.stderr.decode('utf-8', 'replace'))
        outbox = self.travelr_dir / 'outbox'
        self.assertEqual(1, len(list(outbox.glob('*.json'))))
        remote_jobs_dir = remote_home / '.local' / 'state' / 'tenant-servr' / 'travelr' / 'jobs'
        self.assertFalse(remote_jobs_dir.exists())

        # Second run: SSH succeeds -> sends outbox job to remote jobs/ and clears outbox/.
        second = self.run_servr(
            'travelr', 'job', '--harness', 'pi', '--cwd', str(self.repo),
            extra_env=base_ssh_env,
        )
        self.assertEqual(0, second.returncode, second.stderr.decode('utf-8', 'replace'))
        self.assertEqual([], list(outbox.glob('*.json')))
        remote_jobs = sorted(remote_jobs_dir.glob('*.json'))
        self.assertEqual(1, len(remote_jobs))
        remote_job = json.loads(remote_jobs[0].read_text(encoding='utf-8'))
        self.assertEqual(['pi', 'remote-sess-1'], remote_job['sessionKey'].split(':')[-2:])

    @unittest.skipUnless('agy' in EDITION, 'this edition has no agy')
    def test_seen_mark_prevents_second_job(self):
        now = datetime.now(timezone.utc) - timedelta(minutes=15)
        agy_root = self.home / '.gemini' / 'antigravity-cli'
        conv_id = 'agy-conv-1'
        _write_jsonl(agy_root / 'history.jsonl', [
            {'conversationId': conv_id, 'workspace': str(self.repo)},
        ])
        transcript = agy_root / 'brain' / conv_id / '.system_generated' / 'logs' / 'transcript.jsonl'
        _write_jsonl(transcript, [
            {
                'step_index': 1, 'source': 'USER_EXPLICIT', 'type': 'USER_INPUT', 'status': 'DONE',
                'created_at': _iso(now - timedelta(minutes=4)),
                'content': '<USER_REQUEST>\nInspect the docs.\n</USER_REQUEST>',
            },
            {
                'step_index': 2, 'type': 'PLANNER_RESPONSE', 'status': 'DONE',
                'created_at': _iso(now - timedelta(minutes=3)),
                'content': 'Checked the docs.',
            },
            {
                'step_index': 3, 'source': 'USER_EXPLICIT', 'type': 'USER_INPUT', 'status': 'DONE',
                'created_at': _iso(now - timedelta(minutes=2)),
                'content': '<USER_REQUEST>\nSummarize the result.\n</USER_REQUEST>',
            },
            {
                'step_index': 4, 'type': 'PLANNER_RESPONSE', 'status': 'DONE',
                'created_at': _iso(now),
                'content': 'Summary complete.\n\n## Next\n\n- **[A]** Owner: Review.',
            },
        ])
        _set_old_mtime(transcript, minutes=15)

        first = self.run_servr('travelr', 'job', '--harness', 'agy', '--cwd', str(self.repo))
        self.assertEqual(0, first.returncode, first.stderr.decode('utf-8', 'replace'))
        jobs = list((self.travelr_dir / 'jobs').glob('*.json'))
        self.assertEqual(1, len(jobs))
        # Simulate the runner consuming the queued job; the seen mark must still prevent a second job.
        jobs[0].unlink()

        second = self.run_servr('travelr', 'job', '--harness', 'agy', '--cwd', str(self.repo))
        self.assertEqual(0, second.returncode, second.stderr.decode('utf-8', 'replace'))
        self.assertEqual([], list((self.travelr_dir / 'jobs').glob('*.json')))

    def test_a_harness_outside_the_edition_makes_and_takes_no_job(self):
        # Defect: the core edition, which has only Pi, reads the sessions of Claude Code or agy, or queues or runs a
        # job of them, also from a job file that names one.
        core = self.base / 'core-kit'
        core.mkdir()
        store = self.base / 'store'
        now_iso = _iso(datetime.now(timezone.utc))

        def job(harness):
            return json.dumps({'schemaVersion': 1, 'sessionKey': f'workstation:{harness}:edition-1',
                               'repo': 'sample-repo', 'host': 'workstation', 'endedAt': now_iso, 'outcome': None,
                               'events': [], 'harness': harness, 'createdAt': now_iso}).encode('utf-8')

        with mock.patch.object(edition, 'KIT', core), \
                mock.patch.object(travelr_job, 'find_candidate_transcripts') as scan:
            for harness in ('claude', 'agy'):
                for refused in (lambda: travelr_job.put_job(job(harness), store=store),
                                lambda: travelr_job.parse_job_bytes(job(harness)),
                                lambda: travelr_job.run_job(harness, str(self.repo), here=True, store=store)):
                    with self.assertRaises(travelr_job.records_lib.JobError):
                        refused()
            scan.assert_not_called()
            # A Pi job goes in, so the refusals above are not a refusal of each job.
            self.assertEqual('stored', travelr_job.put_job(job('pi'), store=store)[0])
        self.assertEqual(['workstation:pi:edition-1'],
                         [item['sessionKey'] for item in travelr_job.list_jobs(store=store)])

    def test_an_outbox_of_an_earlier_edition_sends_only_its_jobs_of_this_edition(self):
        # Defect: the outbox of the core sent each saved job, also one of Claude Code from the last core, and the
        # sender removed the local copy after the remote took it.
        now_iso = _iso(datetime.now(timezone.utc))
        outbox = self.travelr_dir / 'outbox'
        outbox.mkdir(mode=0o700, parents=True, exist_ok=True)
        files = {}
        for harness in ('claude', 'agy', 'pi'):
            job = {'schemaVersion': 1, 'sessionKey': f'workstation:{harness}:outbox-edition', 'repo': 'sample-repo',
                   'host': 'workstation', 'endedAt': now_iso, 'outcome': None,
                   'events': [{'id': 'E1', 'type': 'owner', 'text': 'Check the outbox edition.'}],
                   'harness': harness, 'createdAt': now_iso}
            files[harness] = outbox / f'{travelr_job.job_name(job["sessionKey"])}.json'
            files[harness].write_text(json.dumps(job) + '\n', encoding='utf-8')
            files[harness].with_suffix('.remote').write_text('remote-host\n', encoding='utf-8')
        saved = {harness: path.read_bytes() for harness, path in files.items()}
        sent = self.base / 'sent'
        fake_ssh = self.base / 'fake-ssh-record'
        fake_ssh.write_text(f'#!/bin/sh\ncat >> {shlex.quote(str(sent))}\nexit 0\n', encoding='utf-8')
        fake_ssh.chmod(0o755)
        core = self.base / 'core-kit'
        core.mkdir()
        with mock.patch.object(edition, 'KIT', core), \
                mock.patch.dict(os.environ, {'SERVR_SSH_COMMAND': shlex.quote(str(fake_ssh))}):
            stats = travelr_job.flush_outbox(self.travelr_dir, 'remote-host')
        self.assertEqual({'sent': 1, 'failed': 0, 'rejected': 2}, stats)
        self.assertEqual(saved['pi'], sent.read_bytes())
        self.assertFalse(files['pi'].exists())
        rejected = outbox / 'rejected'
        for harness in ('claude', 'agy'):
            with self.subTest(harness=harness):
                self.assertFalse(files[harness].exists())
                self.assertEqual(saved[harness], (rejected / files[harness].name).read_bytes())
                self.assertTrue((rejected / f'{files[harness].stem}.reason.txt').read_text(encoding='utf-8').strip())

    def test_waiting_job_goes_only_to_the_computer_it_was_made_for(self):
        # Defect: after a change of `remote`, the excerpts that waited for host A went to host B.
        self.write_pi_session('dest-sess-1', ['Check the destination.', 'Queue this session.'])
        sent = self.base / 'sent-to'
        fake_ssh = self.base / 'fake-ssh-dest'
        # Records the host, the word after `--`, and gives the exit code of the test.
        fake_ssh.write_text('#!/bin/sh\nwhile [ "$1" != "--" ]; do shift; done\ncat >/dev/null\n'
                            f'echo "$2" >> {shlex.quote(str(sent))}\nexit "$FAKE_SSH_EXIT"\n', encoding='utf-8')
        fake_ssh.chmod(0o755)
        outbox = self.travelr_dir / 'outbox'

        def job_run(host, code):
            sent.write_text('', encoding='utf-8')
            setup = subprocess.run([str(ARTIFACTR), 'setup', '--remote', host], capture_output=True, env=self.env,
                                   timeout=60)
            self.assertEqual(0, setup.returncode, setup.stderr.decode('utf-8', 'replace'))
            done = self.run_servr('travelr', 'job', '--harness', 'pi', '--cwd', str(self.repo), extra_env={
                'SERVR_SSH_COMMAND': shlex.quote(str(fake_ssh)), 'FAKE_SSH_EXIT': code})
            self.assertEqual(0, done.returncode, done.stderr.decode('utf-8', 'replace'))
            return sent.read_text(encoding='utf-8').split()

        self.assertEqual(['host-a'], job_run('host-a', '255'))
        waiting = {path.name: path.read_bytes() for path in outbox.glob('*.json')}
        self.assertTrue(waiting)
        # A job of an earlier version has no recorded computer.
        old = outbox / 'old-job.json'
        old_bytes = next(iter(waiting.values()))
        old.write_bytes(old_bytes)
        # A stop before the `seen` mark: the next run finds the same session again, now with another `remote`.
        for mark in (self.travelr_dir / 'seen').iterdir():
            mark.unlink()
        # A record that cannot be read stops no other job.
        (outbox / 'bad-record.json').write_bytes(old_bytes)
        (outbox / 'bad-record.remote').mkdir()
        self.assertEqual([], job_run('host-b', '0'))
        (outbox / 'bad-record.json').unlink()
        self.assertEqual({**waiting, old.name: old_bytes},
                         {path.name: path.read_bytes() for path in outbox.glob('*.json')})
        self.assertEqual(['host-a'], job_run('host-a', '0'))
        self.assertEqual([old], list(outbox.glob('*.json')))

    def test_put_rejects_event_text_over_300_chars(self):
        now_iso = _iso(datetime.now(timezone.utc))
        bad_job = {
            'schemaVersion': 1,
            'sessionKey': 'workstation:pi:too-long-1',
            'repo': 'sample-repo',
            'host': 'workstation',
            'endedAt': now_iso,
            'outcome': None,
            'events': [{'id': 'E1', 'type': 'owner', 'text': 'x' * 301}],
            'harness': 'pi',
            'createdAt': now_iso,
        }
        done = self.run_servr('travelr', 'put', '-', stdin_bytes=json.dumps(bad_job).encode('utf-8'))
        self.assertEqual(4, done.returncode)
        self.assertIn(b'refused', done.stderr)
        jobs_dir = self.travelr_dir / 'jobs'
        self.assertEqual([], list(jobs_dir.glob('*.json')) if jobs_dir.exists() else [])

    def test_flush_outbox_keeps_file_on_exit_2_and_rejects_on_exit_4(self):
        now_iso = _iso(datetime.now(timezone.utc))
        job = {
            'schemaVersion': 1,
            'sessionKey': 'workstation:pi:outbox-exit-1',
            'repo': 'sample-repo',
            'host': 'workstation',
            'endedAt': now_iso,
            'outcome': None,
            'events': [{'id': 'E1', 'type': 'owner', 'text': 'Check outbox exit handling.'}],
            'harness': 'pi',
            'createdAt': now_iso,
        }
        outbox = self.travelr_dir / 'outbox'
        outbox.mkdir(mode=0o700, parents=True, exist_ok=True)
        outbox_file = outbox / f'{travelr_job.job_name(job["sessionKey"])}.json'
        outbox_file.write_text(json.dumps(job) + '\n', encoding='utf-8')
        outbox_file.chmod(0o600)
        outbox_file.with_suffix('.remote').write_text('remote-host\n', encoding='utf-8')

        fake_ssh = self.base / 'fake-ssh-exit'
        fake_ssh.write_text('#!/bin/sh\nexit "${FAKE_SSH_EXIT:-2}"\n', encoding='utf-8')
        fake_ssh.chmod(0o755)

        with mock.patch.dict(os.environ, {'SERVR_SSH_COMMAND': shlex.quote(str(fake_ssh)), 'FAKE_SSH_EXIT': '2'}):
            stats_2 = travelr_job.flush_outbox(self.travelr_dir, 'remote-host')
        self.assertEqual({'sent': 0, 'failed': 1, 'rejected': 0}, stats_2)
        self.assertTrue(outbox_file.is_file())
        self.assertFalse((outbox / 'rejected').exists())

        with mock.patch.dict(os.environ, {'SERVR_SSH_COMMAND': shlex.quote(str(fake_ssh)), 'FAKE_SSH_EXIT': '4'}):
            stats_4 = travelr_job.flush_outbox(self.travelr_dir, 'remote-host')
        self.assertEqual({'sent': 0, 'failed': 0, 'rejected': 1}, stats_4)
        self.assertFalse(outbox_file.exists())
        self.assertTrue((outbox / 'rejected' / outbox_file.name).is_file())

    def test_credential_near_length_limit_is_dropped(self):
        token = ''.join(['gh', 'p_', 'x9Y8z7' * 6])
        padded_secret = ('note ' * 58) + token
        self.write_pi_session(
            'coord-trunc-1',
            ['Check the session job queue.', padded_secret],
            role_line=None,
            minutes_ago=15,
        )

        done = self.run_servr('travelr', 'job', '--harness', 'pi', '--cwd', str(self.repo))
        self.assertEqual(0, done.returncode, done.stderr.decode('utf-8', 'replace'))

        jobs = sorted((self.travelr_dir / 'jobs').glob('*.json'))
        self.assertEqual(1, len(jobs))
        raw = jobs[0].read_text(encoding='utf-8')
        job = json.loads(raw)
        owner_texts = [ev['text'] for ev in job['events'] if ev['type'] == 'owner']
        self.assertEqual(['Check the session job queue.'], owner_texts)
        self.assertNotIn(token[:10], raw)

    def test_unattributed_scanner_exit_fails_closed_even_when_regex_flags_file(self):
        scanner = self.base / 'scan-unattributed.sh'
        scanner.write_text('#!/bin/sh\nexit 1\n', encoding='utf-8')
        scanner.chmod(0o755)
        token = ''.join(['gh', 'p_', 'k1L2m3' * 6])
        commit_ev = {'type': 'commit', 'text': 'Add queue validation', 'ref': 'a1b2c3d'}
        events = [
            {'type': 'owner', 'text': 'Rotate ' + token + ' before release.'},
            {'type': 'owner', 'text': 'Follow up on the second branch.'},
            commit_ev,
        ]
        outcome = '**OUTCOME** Finished validation work.'

        with mock.patch.dict(os.environ, {'ARTIFACTR_SCAN_COMMAND': shlex.quote(str(scanner))}):
            clean_events, clean_outcome = travelr_job.scrub_secrets(events, outcome)

        self.assertEqual([commit_ev], clean_events)
        self.assertIsNone(clean_outcome)


if __name__ == '__main__':
    unittest.main()
