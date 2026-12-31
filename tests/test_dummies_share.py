"""The share of the session log through a private Forgejo repository: share.py, and its use in page.py and state.py.

Offline: a fake Forgejo on 127.0.0.1 answers as the API description of Forgejo 17.0.1 says. Each computer is a home
directory with a checkout, both temporary. The access token is a random text of the run.
"""
import base64
import http.server
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "packages/tenantext/skills/coordinator-skills/dummies/scripts"
BODY = "**Important:** THE WORK OF {0} IS DONE.\n**Open:** None.\n**Next:** None.\n**Goal:** Do the work of {0}.\n"
REPOSITORY, COMMIT, API = "someone/logs", "a" * 40, "/api/v1/repos/someone/logs"
FOLDER = "projects/demo/DUMMIES/"
PAGE = 2  # the most names in one part of the file list


class Forgejo(http.server.ThreadingHTTPServer):
    """The state of the fake server. `fault` changes the answer of the next requests."""
    daemon_threads = True

    def __init__(self, expected=None):
        super().__init__(("127.0.0.1", 0), Handler)
        self.expected, self.files, self.private, self.fault, self.target = expected, {}, True, None, None
        self.requests, self.headers, self.guard, self.together = [], [], threading.Lock(), None
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def base(self):
        return f"http://127.0.0.1:{self.server_address[1]}/api/v1"


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def answer(self, status, value=None):
        data = b"" if value is None else json.dumps(value).encode()
        self.send_response(status)
        if status == 307:
            self.send_header("Location", self.server.target + API)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def lose(self):
        self.close_connection = True

    def contents(self, path):
        text = self.server.files[path]
        return {"type": "file", "path": path, "size": len(text), "encoding": "base64",
                "content": "!!!" if self.server.fault == "damaged" else base64.b64encode(text).decode()}

    def handle_one(self, body):
        server, (path, _, query) = self.server, self.path.partition("?")
        server.requests.append(self.command)
        server.headers.append(self.headers.get("Authorization"))
        if server.fault == "down":
            return self.lose()
        if server.target:
            return self.answer(307)
        if self.headers.get("Authorization") != "token " + server.expected:
            return self.answer(401, {"message": "refused"})
        if path == API:
            return self.answer(200, {"full_name": REPOSITORY, "private": server.private, "empty": False,
                                     "default_branch": "main"})
        if path == API + "/branches/main":
            return self.answer(200, {"name": "main", "commit": {"id": COMMIT}})
        if path == f"{API}/git/trees/{COMMIT}":
            tree = [{"path": name, "type": "blob", "size": len(text)} for name, text in sorted(server.files.items())]
            tree, number = [{"path": "projects", "type": "tree"}, *tree], int(urllib.parse.parse_qs(query)["page"][0])
            return self.answer(200, {"sha": COMMIT, "tree": tree[(number - 1) * PAGE:number * PAGE], "page": number,
                                     "truncated": number * PAGE < len(tree), "total_count": len(tree)})
        name = path.removeprefix(API + "/contents/")
        if self.command == "GET":
            return self.answer(200, self.contents(name)) if name in server.files else self.answer(404, {})
        if server.fault == "rejected push" and "-two-" in name:
            server.fault = None
            return self.answer(403, {"message": "PushRejected"})
        if name in server.files:
            return self.answer(422, {"message": "exists"})
        server.files[name] = base64.b64decode(json.loads(body)["content"])
        if server.fault == "lost answer":
            server.fault = None
            return self.lose()
        return self.answer(201, {"content": self.contents(name), "commit": {"sha": COMMIT}})

    def do_GET(self):
        with self.server.guard:
            self.handle_one(None)

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.server.together:  # The first requests of this kind wait for each other.
            try:
                self.server.together.wait(4)
                self.server.met = True
            except threading.BrokenBarrierError:
                pass
            self.server.together = None
        with self.server.guard:
            self.handle_one(body)


class Computer:
    """A home directory, and a checkout of the project `demo`."""

    def __init__(self, work, name, token):
        self.name, self.home, self.root = name, work / name, work / name / "demo"
        self.root.mkdir(parents=True)
        self.token_file, self.config = self.home / "access", self.home / ".config/dummies-skill"
        self.token_file.write_text(token + "\n", encoding="utf-8")
        self.token_file.chmod(0o600)
        self.log = self.root / ".local/DUMMIES.md"
        self.ceiling = str(work.parent)
        self.git("init", "-q")

    def env(self, minute=0):
        return {"PATH": os.environ["PATH"], "HOME": str(self.home), "LANG": "C.UTF-8", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CEILING_DIRECTORIES": self.ceiling, "DUMMIES_NOW": f"2026-01-05T20:{minute:02d}:00+00:00"}

    def git(self, *args, cwd=None):
        subprocess.run(["git", *args], cwd=cwd or self.root, env=self.env(), check=True, capture_output=True)

    def start(self, script, *args, minute=0):
        return subprocess.Popen([sys.executable, str(SCRIPTS / script), *args], cwd=self.root, env=self.env(minute),
                                encoding="utf-8", stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def run(self, script, *args, minute=0, stdin=""):
        process = self.start(script, *args, minute=minute)
        out, err = process.communicate(stdin, timeout=40)
        return subprocess.CompletedProcess([], process.returncode, out, err)

    def turn_on(self, server, minute=0, **options):
        values = {"url": server.base, "repository": REPOSITORY, "token-file": str(self.token_file), "name": "demo",
                  "computer": self.name, **options}
        return self.run("share.py", "on", *(part for key, value in values.items() for part in ("--" + key, value)), minute=minute)

    def add_arguments(self, summary):
        return "page.py", "add", "--harness", "pi", "--session", f"{self.name}-{summary}", "--summary", summary

    def add(self, summary, minute):
        return self.run(*self.add_arguments(summary), minute=minute, stdin=BODY.format(summary.upper()))

    def summaries(self, minute=59):
        """The (summary, computer) pairs of `recent`, in its order."""
        out = self.run("page.py", "recent", "--entries", "99", minute=minute).stdout
        return [(heading.rsplit(" | ", 1)[1], computer.split()[0])
                for computer, heading in re.findall(r"(?m)^Computer: (.*)\n(### .*)$", out)]

    def lose_copies(self):
        """A new folder of the share with only the settings and the ignore file. The paths of the folders that are gone."""
        share, old = self.config / "share", self.home / "moved"
        share.rename(old)
        share.mkdir(mode=0o700)
        for name in ("share.json", ".gitignore"):
            shutil.copy2(old / name, share)
        return [share / path.name for path in old.iterdir() if path.is_dir()]

    def files(self):
        return {str(path.relative_to(self.home)): path.read_bytes() for path in self.home.rglob("*")
                if path.is_file() and ".git" not in path.parts}


@unittest.skipUnless(shutil.which("git"), "no git command")
class ShareTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="tenantpi-share-")
        self.addCleanup(temp.cleanup)
        self.work, self.token = Path(temp.name).resolve(), secrets.token_hex(20)
        self.server = self.forgejo(self.token)
        self.one, self.two = (Computer(self.work, name, self.token) for name in ("one", "two"))

    def forgejo(self, token):
        server = Forgejo(token)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server

    def token_file_outside(self, computer):
        computer.token_file = computer.token_file.rename(self.work / f"access-{computer.name}")

    def both_on(self):
        for computer in (self.one, self.two):
            result = computer.turn_on(self.server)
            self.assertEqual(0, result.returncode, result.stderr)

    def test_with_the_share_off_nothing_changes(self):
        # Defect: a computer with no share, or with the share turned off, opens a connection or gets another output.
        self.assertEqual(0, self.one.turn_on(self.server).returncode)
        self.assertEqual(0, self.one.run("share.py", "off").returncode)
        count, before = len(self.server.requests), set(self.one.files())
        for computer in (self.one, self.two):
            added, recent = computer.add("First", 1), computer.run("page.py", "recent")
            self.assertEqual((0, 0), (added.returncode, recent.returncode))
            status = computer.run("state.py", "status", "--harness", "pi")
            self.assertNotIn("share", "".join(one.stdout + one.stderr for one in (added, recent, status)))
        self.assertEqual(count, len(self.server.requests))
        self.assertEqual({"access", "demo/.local/DUMMIES.md"}, set(self.two.files()))
        self.assertEqual({"demo/.local/DUMMIES.md"}, set(self.one.files()) - before)
        self.two.log.write_bytes(b"\xff")  # A log that cannot be read is no fault here: nothing needs it.
        self.assertEqual([0, 0], [self.two.run("share.py", word).returncode for word in ("status", "sync")])

    def test_an_entry_of_one_computer_is_in_recent_of_the_other_one(self):
        # Defects: an old entry leaves the computer, the file is not the text of the entry, an entry shows two times.
        self.assertEqual(0, self.one.add("Old", 0).returncode)
        self.both_on()
        self.assertEqual(0, self.one.add("New", 1).returncode)
        [(path, content)] = self.server.files.items()
        self.assertRegex(path, r"\Aprojects/demo/DUMMIES/2026/01/20260105T200100Z-one-[0-9a-f]{16}\.md\Z")
        self.assertIn(content.decode() + "\n", self.one.log.read_text(encoding="utf-8"))
        # A damaged answer is not the entry: the next fetch gets it again.
        self.server.fault = "damaged"
        self.assertEqual([], self.two.summaries())
        self.server.fault = None
        self.assertEqual([("New", "one")], self.two.summaries())
        self.assertEqual(0, self.two.add("Reply", 2).returncode)
        for _ in range(2):
            self.assertEqual([("Reply", "two"), ("New", "one"), ("Old", "one")], self.one.summaries())
            self.assertEqual([("Reply", "two"), ("New", "one")], self.two.summaries())
        self.assertIn(f"| share: on ({REPOSITORY}) | format: ", self.one.run("state.py", "status", "--harness", "pi").stdout)
        for path in (self.one.config / "share").rglob("*"):
            self.assertEqual(0o700 if path.is_dir() else 0o600, path.stat().st_mode & 0o777, path)

    def test_two_computers_and_two_sessions_in_the_same_second(self):
        # Defects: one entry replaces another one, two sessions send a waiting entry two times, a push that the server
        # rejected (403) counts as a refused key: then the entry of computer `two` is not there before the sync.
        self.both_on()
        self.server.fault, self.server.together = "rejected push", threading.Barrier(3)
        running = [(computer.start(*computer.add_arguments(name), minute=1), name)
                   for computer, name in ((self.one, "A"), (self.one, "B"), (self.two, "C"))]
        for process, name in running:
            process.stdin.write(BODY.format(name))
            process.stdin.close()
            process.stdin = None
        for process, _ in running:
            _, err = process.communicate(timeout=40)
            self.assertEqual(0, process.returncode, err)
        self.assertTrue(self.server.met, "the sends did not overlap")
        self.assertEqual((None, 3), (self.server.fault, len(self.server.files)))
        for computer in (self.one, self.two):
            self.assertEqual(0, computer.run("share.py", "sync").returncode)
            self.assertEqual([("A", "one"), ("B", "one"), ("C", "two")], sorted(computer.summaries()))
        self.assertEqual(3, len(self.server.files))

    def test_a_lost_answer_after_a_good_write_makes_no_second_file(self):
        self.both_on()
        self.server.fault = "lost answer"
        self.assertEqual(0, self.one.add("First", 1).returncode)
        self.assertEqual(1, len(self.server.files))
        # The entry counts as sent: also without the file on the server, no later send makes it again.
        self.server.files.clear()
        self.assertEqual(0, self.one.add("Second", 2).returncode)
        [(_, content)] = self.server.files.items()
        self.assertIn(b"| Second\n", content)

    def test_without_a_network_the_entry_waits_for_the_next_add(self):
        self.both_on()
        self.assertEqual(0, self.two.add("Early", 1).returncode)
        self.assertEqual([("Early", "two")], self.one.summaries())
        self.server.fault = "down"
        self.assertEqual(0, self.one.add("First", 2).returncode)
        self.assertEqual(1, len(self.server.files))
        self.assertEqual([("First", "one"), ("Early", "two")], self.one.summaries())
        self.assertEqual(4, self.one.run("share.py", "sync").returncode)
        self.server.fault = None
        self.assertEqual(0, self.one.add("Second", 3).returncode)
        self.assertEqual([("Second", "one"), ("First", "one"), ("Early", "two")], self.two.summaries())
        # A folder of the copies that cannot be used does not hide the entries of this computer.
        for path in self.one.lose_copies():
            path.write_text("", encoding="utf-8")
        recent = self.one.run("page.py", "recent")
        self.assertEqual((0, 1, 0), (recent.returncode, *(recent.stdout.count(f"| {name}\n") for name in ("Second", "Early"))))

    def test_another_text_at_the_path_stays_as_it_is(self):
        # The first send gives the path. Then the computer loses its copies, and the file gets another text.
        self.both_on()
        self.assertEqual(0, self.one.add("First", 1).returncode)
        [path] = self.server.files
        self.one.lose_copies()
        self.server.files[path] = b"another text"
        result = self.one.run("share.py", "sync")
        self.assertEqual(4, result.returncode)
        self.assertIn(path, result.stdout)
        self.assertEqual({path: b"another text"}, self.server.files)

    def test_another_repository_at_the_path_sends_nothing(self):
        # Defect: the share belongs to a folder, so a new project in it sends its private text to the old target.
        self.assertEqual(0, self.one.turn_on(self.server).returncode)
        moved = self.one.home / "moved"
        self.one.root.rename(moved)
        self.one.root.mkdir()
        self.one.git("init", "-q")
        count = len(self.server.requests)
        self.assertEqual(0, self.one.add("Private", 1).returncode)
        self.assertEqual(0, self.one.run("page.py", "recent").returncode)
        self.assertNotEqual(0, self.one.run("share.py", "sync").returncode)
        self.assertEqual((count, {}), (len(self.server.requests), self.server.files))
        # The first project moved: it says so, and `on` turns the share on again, also from a linked worktree.
        self.one.root = moved
        self.assertNotEqual(0, self.one.run("share.py", "status").returncode)
        self.one.git("-c", "user.name=x", "-c", "user.email=x", "commit", "-q", "--allow-empty", "-m", "x")
        self.one.git("worktree", "add", "-q", str(self.one.home / "linked"))
        self.one.root = self.one.home / "linked"
        self.assertEqual(0, self.one.turn_on(self.server).returncode)
        self.one.root = moved
        self.assertEqual(0, self.one.add("Again", 2).returncode)
        self.assertEqual([("Again", "one")], self.one.summaries())
        self.assertEqual(1, len(self.server.files))

    def test_a_home_folder_in_git_keeps_the_settings_out_and_gives_none(self):
        # Defects: a checkout around the config folder takes the private copies; its files turn the share on.
        self.token_file_outside(self.one)
        self.one.git("init", "-q", cwd=self.one.home)
        share = self.one.config / "share"
        share.mkdir(parents=True)
        (share / ".gitignore").write_text("*.tmp\n", encoding="utf-8")
        self.assertNotEqual(0, self.one.turn_on(self.server).returncode)
        self.assertEqual("*.tmp\n", (share / ".gitignore").read_text(encoding="utf-8"))
        (share / ".gitignore").unlink()
        self.assertEqual(0, self.one.turn_on(self.server).returncode)
        count = len(self.server.requests)
        (share / ".gitignore").write_text("*.tmp\n", encoding="utf-8")
        self.assertEqual((0, count), (self.one.run("page.py", "recent").returncode, len(self.server.requests)))
        (share / ".gitignore").unlink()
        self.assertEqual(0, self.one.add("First", 1).returncode)
        self.one.git("add", ".config", cwd=self.one.home)
        staged = subprocess.run(["git", "ls-files", "--", str(share)], cwd=self.one.home, env=self.one.env(), check=True,
                                capture_output=True, encoding="utf-8").stdout
        self.assertEqual("", staged)
        self.one.git("add", "-f", str(self.one.config / "share/share.json"), cwd=self.one.home)
        self.assertEqual(0, self.one.add("Second", 2).returncode)
        self.assertNotEqual(0, self.one.run("share.py", "sync").returncode)
        self.assertEqual(1, len(self.server.files))

    def test_a_clock_that_was_ahead_at_on_loses_no_entry(self):
        # Defect: the time of `on` decides, so later entries with a correct clock never go.
        self.assertEqual(0, self.one.add("Old", 0).returncode)
        self.assertEqual(0, self.one.turn_on(self.server, minute=50).returncode)
        self.assertEqual(0, self.one.add("New", 1).returncode)
        [content] = self.server.files.values()
        self.assertIn(b"| New\n", content)

    def test_refusals_and_the_token(self):
        def refused(**options):
            result = self.one.turn_on(self.server, **options)
            self.assertEqual("", result.stdout)
            self.assertFalse((self.one.config / "share/share.json").exists())
            texts.append(result.stderr)
            return result.returncode

        texts = []
        self.server.private = False
        self.assertEqual(2, refused())
        self.server.private = True
        for url in ("ssh://git@host.invalid:2222/Someone/Logs.git", "host.invalid:someone/logs"):
            self.one.git("remote", "add", "origin", url)
            self.assertEqual(2, refused())
            self.one.git("remote", "remove", "origin")
        count = len(self.server.requests)
        self.one.token_file.chmod(0o640)
        self.assertEqual(2, refused())
        self.one.token_file.chmod(0o600)
        link, inside = self.one.home / "link", self.one.root / "access"
        link.symlink_to(self.one.token_file)
        self.assertEqual(3, refused(**{"token-file": str(link)}))
        shutil.copy2(self.one.token_file, inside)
        self.assertEqual(2, refused(**{"token-file": str(inside)}))
        inside.unlink()
        # A sandbox of an agent can read the folder of the skill.
        readable = self.one.config / "own"
        readable.mkdir(parents=True)
        shutil.copy2(self.one.token_file, readable / "access")
        self.assertEqual(2, refused(**{"token-file": str(readable / "access")}))
        (readable / "access").unlink()
        self.assertEqual(2, refused(url="http://host.invalid/api/v1"))
        self.assertEqual(count, len(self.server.requests))
        # A redirect: the other server gets no request at all.
        other = self.forgejo(self.token)
        self.server.target = other.base.removesuffix("/api/v1")
        self.assertEqual(4, refused())
        self.assertEqual([], other.requests)
        self.server.target = None
        # The repository becomes public after `on`: no entry goes there.
        self.assertEqual(0, self.one.turn_on(self.server).returncode)
        self.server.private = False
        result = self.one.add("First", 1)
        self.assertEqual((0, {}), (result.returncode, self.server.files))
        texts += [result.stdout, result.stderr, *(self.one.run("share.py", word).stdout for word in ("status", "sync"))]
        self.assertIn("token " + self.token, self.server.headers)
        self.assertNotIn(self.token, "".join(texts))
        for name, content in self.one.files().items():
            self.assertEqual(name in ("access", "link"), self.token.encode() in content, name)

    def test_a_strange_file_of_the_server_stays_out_and_stops_no_other_file(self):
        self.both_on()
        self.assertEqual(0, self.one.add("Good\x1b[31m", 1).returncode)
        [(path, content)] = self.server.files.items()
        name = path.rsplit("/", 1)[1]
        outside = [FOLDER + "../../../../escape.md", f"{FOLDER}2026/01/../{name}", f"{FOLDER}2027/01/{name}",
                   FOLDER + "/etc/escape.md", f"{FOLDER}2026/01/{name}\n"]
        # A wrong time with the id of the good file, and a wrong id. Neither hides the good file.
        inside = [path.replace("200100Z", "200000Z"), path[:-4] + ("0" if path[-4] != "0" else "1") + ".md",
                  f"{FOLDER}2026/01/20260105T200300Z-four-{'0' * 16}.md"]
        self.server.files.update(dict.fromkeys(outside + inside, content))
        self.server.files[inside[2]] = b"x" * 200_000
        before = set(self.two.files())
        result = self.two.run("page.py", "recent")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertFalse(re.search(r"[\x00-\x08\x0b-\x1f\x7f]", result.stdout))
        [(summary, computer)] = self.two.summaries()
        self.assertEqual(("Good", "one"), (summary[:4], computer))
        new = set(self.two.files()) - before
        self.assertEqual(set(), {one for one in new if not one.startswith(".config/dummies-skill/share/")})


if __name__ == "__main__":
    unittest.main()
