"""session_pictures.py with invented sessions: only old pictures change, and each original comes back."""
import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from scripts import session_pictures

SCRIPT = Path(session_pictures.__file__)
RAW = b"\x89PNG" + b"q" * 9000
PICTURE = base64.b64encode(RAW).decode()
LINE = f"[removed: picture image/png, {len(RAW)} bytes, sha256 {hashlib.sha256(RAW).hexdigest()[:16]}]"
CLAUDE_IMAGE = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": PICTURE}}
PI_IMAGE = {"type": "image", "data": PICTURE, "mimeType": "image/png"}
READ_IMAGE = {"type": "image", "file": {"base64": PICTURE, "type": "image/png", "originalSize": 9004}}
DAY = 86400


def text(value):
    return {"type": "text", "text": value}


def dumps(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def result(tool, content, second):
    return {"type": "user", "sessionId": "s", "uuid": "u" + tool, "timestamp": "2026-01-01T00:00:01.000Z", "message": {
        "role": "user", "content": [{"tool_use_id": tool, "type": "tool_result", "content": content}]}, "toolUseResult": second}


MORE_KEYS = {**CLAUDE_IMAGE, "cache_control": {"type": "ephemeral"}}


def pi(name, message):
    return {"type": "message", "id": name, "parentId": None, "timestamp": "2026-01-01T00:00:01.000Z", "message": message}


def tool(content, name="read", **more):
    return {"role": "toolResult", "toolCallId": "c", "toolName": name, "content": content, "isError": False, **more}


# Each row: the record and its new form, or None when it stays.
CLAUDE = [
    ({"type": "assistant", "sessionId": "s", "uuid": "a", "message": {"role": "assistant", "usage": {"input_tokens": 7}, "content": [
        {"type": "thinking", "thinking": "grüße", "signature": "s"},
        {"type": "tool_use", "id": "ask", "name": "AskUserQuestion", "input": {"x": CLAUDE_IMAGE}}]}}, None),
    (result("t1", [CLAUDE_IMAGE, text("words " * 2000)], READ_IMAGE),
     result("t1", [text(LINE), text("words " * 2000)], {"type": "image", "file": {**READ_IMAGE["file"], "base64": LINE}})),
    (result("ask", [CLAUDE_IMAGE], {"answers": {"q": "a"}}), None),
    (result("t2", [CLAUDE_IMAGE], {"page": "http://host.example/v/page"}), None),
    (result("t3", [MORE_KEYS, CLAUDE_IMAGE], {"other": CLAUDE_IMAGE}), result("t3", [MORE_KEYS, text(LINE)], {"other": CLAUDE_IMAGE})),
    ({"type": "api-request-blob", "hash": "h", "message": {"role": "user", "content": [CLAUDE_IMAGE]}},
     {"type": "api-request-blob", "hash": "h", "message": {"role": "user", "content": [text(LINE)]}}),
    # No tool result, so no known place.
    ({"type": "user", "sessionId": "s", "message": {"role": "user", "content": [{"type": "extension", "content": [CLAUDE_IMAGE]}]}}, None),
]
PI = [
    ({"type": "session", "id": "s", "version": 3, "timestamp": "2026-01-01T00:00:00.000Z"}, None),
    (pi("1", {"role": "user", "content": [text("words"), PI_IMAGE]}), pi("1", {"role": "user", "content": [text("words"), text(LINE)]})),
    (pi("2", tool([PI_IMAGE, {**PI_IMAGE, "caption": "words"}], details={"images": [PI_IMAGE]})),
     pi("2", tool([text(LINE), {**PI_IMAGE, "caption": "words"}], details={"images": [PI_IMAGE]}))),
    (pi("3", tool([PI_IMAGE], "ask_user_question")), None),
    (pi("4", {"role": "assistant", "content": [text("words")], "usage": {"input": 3}}), None),
    ({"type": "user", "message": {"role": "user", "content": [PI_IMAGE]}}, None),      # a place of Claude Code only
]


def lines(rows, new=False):
    return "\n".join(dumps(after if new and after else before) for before, after in rows).encode()


@unittest.skipUnless(sys.platform.startswith("linux"), "the command needs Linux")
class SessionPictures(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Path(folder.name).resolve() / "store"

    def session(self, name="p/s.jsonl", rows=PI, days=20.0):
        path = self.store / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(lines(rows))
        path.chmod(0o640)
        os.utime(path, (time.time() - days * DAY,) * 2)
        return path

    def command(self, *words, code=0):
        done = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, words)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def run_folder(self):
        folder, = Path(f"{self.store}.removed-pictures").iterdir()
        return folder

    def run_here(self):
        """`run` in this process, so that a test can change a step of it."""
        with mock.patch.object(os, "nice"), mock.patch.object(session_pictures, "lock"), \
                mock.patch.object(sys, "argv", ["x", "run", str(self.store), "--yes"]), \
                contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(out):
            umask = os.umask(0o077)
            try:
                session_pictures.main()
            finally:
                os.umask(umask)
        return out.getvalue()

    def test_only_pictures_change_and_undo_brings_each_byte_back(self):
        for form, rows in (("claude", CLAUDE), ("pi", PI)):
            with self.subTest(form=form):
                self.store = self.store.with_name(form)
                path, before = self.session(rows=rows), lines(rows)
                old = path.stat()
                self.assertNotIn("p/s.jsonl", self.command("plan", self.store))
                self.assertEqual(path.read_bytes(), before)
                self.assertIn("refused", self.command("run", self.store, code=2))
                self.command("run", self.store, "--yes")
                self.assertEqual(path.read_bytes(), lines(rows, new=True))
                new = path.stat()
                self.assertEqual((new.st_mode, new.st_uid, new.st_gid, new.st_mtime_ns), (old.st_mode, old.st_uid, old.st_gid, old.st_mtime_ns))
                self.command("undo", self.run_folder())
                self.assertEqual(path.read_bytes(), before)

    def test_only_sessions_without_use_for_14_days_change(self):
        minute = 1 / 1440
        now = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() - (14 - minute) * DAY))
        young_record = [*PI, ({**pi("9", {"role": "user", "content": []}), "timestamp": now}, None)]
        old = self.session("p/old.jsonl", days=14 + minute)
        stay = [self.session("p/young.jsonl", days=14 - minute), self.session("p/record.jsonl", young_record),
                self.session("p/main.jsonl", CLAUDE, days=1), self.session("p/main/subagents/agent.jsonl", CLAUDE)]
        before = [path.read_bytes() for path in stay]
        self.command("run", self.store, "--yes")
        self.assertEqual(old.read_bytes(), lines(PI, new=True))
        self.assertEqual([path.read_bytes() for path in stay], before)

    def test_a_new_file_of_a_session_while_the_command_waits_keeps_the_session(self):
        path = self.session()
        with mock.patch.object(session_pictures, "ask", lambda *_: self.session("p/s/subagents/new.jsonl", days=0)):
            self.run_here()
        self.assertEqual(path.read_bytes(), lines(PI))

    def test_an_open_file_a_link_and_a_file_with_a_broken_line_stay(self):
        path, broken = self.session(), self.session("p/broken.jsonl", [*PI, ({"type": "last"}, None)])
        cut = broken.read_bytes()[:-3]
        broken.write_bytes(cut)
        outside = self.store.parent / "outside.jsonl"
        outside.write_bytes(lines(PI))
        for old in (broken, outside):
            os.utime(old, (1.7e9, 1.7e9))
        (self.store / "link.jsonl").symlink_to(outside)
        with path.open("rb"):
            self.command("run", self.store, "--yes")
        self.assertEqual((path.read_bytes(), broken.read_bytes(), outside.read_bytes()), (lines(PI), cut, lines(PI)))

    def around_the_exchange(self, before=lambda path: None, after=lambda path: None):
        """Run, and do something directly before and after the first exchange of a session."""
        path, rename, done = self.session(), session_pictures.rename, []

        def step(old, new, *flag):
            first = new == str(path) and not done
            if first:
                done.append(1)
                before(path)
            rename(old, new, *flag)
            if first:
                after(path)
        with mock.patch.object(session_pictures, "rename", step):
            try:
                self.run_here()
            except session_pictures.Failed:
                pass
        return path

    def test_a_program_that_writes_at_the_exchange_loses_nothing(self):
        more, held = b"\n" + dumps(PI[1][0]).encode(), []

        def replace(path):
            other = path.with_name("other")
            other.write_bytes(lines(PI) + more)
            other.rename(path)

        def write(path):
            with path.open("ab") as file:
                file.write(more)

        def hold(path):
            held.append(path.open("ab"))
        path = self.around_the_exchange(before=replace)
        self.assertEqual(path.read_bytes(), lines(PI) + more)

        # One program has the original open and writes late. Another one writes to the new file. Both files stay.
        def late(path):
            held[0].write(more)
            held[0].flush()
            write(path)
        self.store = self.store.with_name("late")
        path = self.around_the_exchange(before=hold, after=late)
        held[0].close()
        self.assertEqual(path.read_bytes(), lines(PI) + more)
        self.assertEqual([file.read_bytes() for file in (self.run_folder() / "files").iterdir()], [lines(PI, new=True) + more])

    def test_a_failed_check_leaves_the_original_and_ends_the_run(self):
        path = self.session()
        real = session_pictures.new_line

        def wrong(line, *rest):
            new, *facts = real(line, *rest)
            return new.replace(b"words", b"wurds"), *facts
        with mock.patch.object(session_pictures, "new_line", wrong), self.assertRaises(session_pictures.Failed):
            self.run_here()
        self.assertEqual(path.read_bytes(), lines(PI))

    def test_a_stop_between_the_steps_leaves_whole_files_and_undo_works(self):
        class Stop(BaseException):
            pass

        rename = session_pictures.rename
        for after in (False, True):
            with self.subTest(after=after):
                self.store = self.store.with_name(f"stop-{after}")
                paths = [self.session(f"p/{n}.jsonl") for n in range(3)]

                def step(old, new, *flag):
                    if new == str(paths[1]) and not after:
                        raise Stop
                    rename(old, new, *flag)
                    if new == str(paths[1]):
                        raise Stop
                with mock.patch.object(session_pictures, "rename", step), self.assertRaises(Stop):
                    self.run_here()
                self.assertEqual(paths[1].read_bytes(), lines(PI, new=after))
                for path in paths:
                    self.assertIn(path.read_bytes(), (lines(PI), lines(PI, new=True)))
                self.command("undo", self.run_folder())
                self.assertEqual([path.read_bytes() for path in paths], [lines(PI)] * 3)

    def test_undo_keeps_both_files_when_the_file_of_the_run_is_unknown_after_a_stop(self):
        def other(path):
            path.write_bytes(b"{}")

        def stop(path):
            raise session_pictures.Failed("a stop before the record says that the file is replaced")
        path = self.around_the_exchange(before=other, after=stop)
        self.assertIn("p/s.jsonl:", self.command("undo", self.run_folder(), code=1))
        self.assertEqual(path.read_bytes(), lines(PI, new=True))
        self.assertEqual([file.read_bytes() for file in (self.run_folder() / "files").iterdir()], [b"{}"])

    def test_undo_leaves_a_session_with_new_records_and_names_it(self):
        grown, other = self.session("p/grown.jsonl"), self.session("p/other.jsonl")
        self.command("run", self.store, "--yes")
        with grown.open("ab") as file:
            file.write(b"\n{}")
        shown = self.command("undo", self.run_folder(), code=1)
        self.assertIn("p/grown.jsonl:", shown)
        self.assertEqual((grown.read_bytes(), other.read_bytes()), (lines(PI, new=True) + b"\n{}", lines(PI)))
        self.assertEqual([path.read_bytes() for path in (self.run_folder() / "files").iterdir()], [lines(PI)])

    def age(self, days):
        record = self.run_folder() / "record.ndjson"
        steps = [json.loads(line) for line in record.read_text().splitlines()]
        record.write_text("".join(json.dumps({**step, "at": time.time() - days * DAY}) + "\n" for step in steps))

    def test_drop_waits_14_days(self):
        path = self.session()
        self.command("run", self.store, "--yes")
        folder = self.run_folder()
        for days, code, left in ((13.99, 2, 1), (14.01, 0, 0)):
            self.age(days)
            self.command("drop", folder, "--yes", code=code)
            self.assertEqual(len(list((folder / "files").iterdir())), left)
        self.assertEqual(path.read_bytes(), lines(PI, new=True))
        self.assertIn("deleted", self.command("undo", folder, code=2))

    def test_drop_keeps_the_original_of_a_session_that_is_not_whole(self):
        missing, cut, replaced, grown = paths = [self.session(f"p/{n}.jsonl") for n in range(4)]
        self.command("run", self.store, "--yes")
        self.age(15)
        missing.unlink()
        cut.write_bytes(cut.read_bytes()[:-1])
        replaced.write_bytes(b"x" * replaced.stat().st_size)
        with grown.open("ab") as file:
            file.write(b"\n{}")
        shown = self.command("drop", self.run_folder(), "--yes", code=1)
        self.assertEqual([path.read_bytes() for path in (self.run_folder() / "files").iterdir()], [lines(PI)] * 3)
        self.assertEqual([f"p/{path.name}:" in shown for path in paths], [True, True, True, False])


if __name__ == "__main__":
    unittest.main()
