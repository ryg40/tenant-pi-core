"""model-place: only a known fit on a system that the setting opens is a place.

Each test runs the program with a file of this machine, so it starts no hc and touches no network.
Run: python3 -m unittest discover -s skills/herdr/tests
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
sys.path.insert(0, SCRIPTS)
import model_place  # noqa: E402

GIB = 2**30


def utc(seconds):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + seconds))


def model(name="alpha", need=9 * GIB, system="desk", **more):
    return {"id": name, "need_bytes": need, "places": [{"system": system, "fit": "now", "gpus": ["card"], **more}]}


class ModelPlace(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="model-place-test-")
        self.addCleanup(folder.cleanup)
        self.base = folder.name
        os.makedirs(os.path.join(self.base, "herdr-skill"))

    def write(self, name, data):
        with open(os.path.join(self.base, name), "w", encoding="utf-8") as handle:
            json.dump(data, handle)

    def run_it(self, *args, models=None, age=0, schema=1, rule=None, setting=None):
        self.write("systems.json", {"schema": schema, "checked_at": utc(-age), "models": models or [model()]})
        self.write("herdr-skill/model-place.json", setting or {
            "source": {"file": os.path.join(self.base, "systems.json")}, "systems": {"desk": rule or {"open": True}}})
        return subprocess.run([sys.executable, "-B", os.path.join(SCRIPTS, "model_place.py"), *(args or ["alpha"])],
                              env={"PATH": os.environ.get("PATH", ""), "HOME": self.base, "XDG_CONFIG_HOME": self.base},
                              capture_output=True, text=True, timeout=30)

    def answer(self, **more):
        done = self.run_it("alpha", "--json", **more)
        result = json.loads(done.stdout)
        if result["problem"]:  # no value is known, so also not the need
            self.assertIsNone(result["need_bytes"])
        return done.returncode, result

    def test_only_a_known_fit_in_a_fresh_file_is_a_place(self):
        # Defect: an old reading, or a value that is not known, counts as room.
        for name, more, good in (
                ("fits now", {}, True), ("runs", {"models": [model(fit="running")]}, True),
                ("runs, the need is not known", {"models": [model(need=None, fit="running")]}, True),
                ("fits now, the need is not known", {"models": [model(need=None)]}, False),
                ("after unload", {"models": [model(fit="after_unload")]}, False),
                ("too large", {"models": [model(fit="no")]}, False),
                ("not known", {"models": [model(fit="unknown")]}, False),
                ("a new value of fit", {"models": [model(fit="soon")]}, False),
                ("a list as fit", {"models": [model(fit=["now"])]}, False),
                ("an old file", {"age": 100}, False), ("a file from the future", {"age": -60}, False),
                ("another schema", {"schema": 2}, False)):
            with self.subTest(name):
                code, result = self.answer(**more)
                self.assertEqual((code, result["places"]), (0, ["desk"]) if good else (3, []))

    def test_only_a_system_that_the_setting_opens_is_a_place(self):
        # Defect: the program proposes a system that the owner closed, or opened only for a time or for small models.
        for name, more, good in (
                ("closed", {"rule": {"open": False}}, False),
                ("closed, and the model runs there", {"rule": {"open": False}, "models": [model(fit="running")]}, False),
                ("no rule", {"models": [model(system="other")]}, False),
                ("no open time", {"rule": {"max_need_gib": 9}}, False),
                ("the open time ended", {"rule": {"max_need_gib": 9, "open_until": utc(-5)}}, False),
                ("open, exactly the limit", {"rule": {"max_need_gib": 9, "open_until": utc(600)}}, True),
                ("open, one byte above the limit", {"rule": {"max_need_gib": 9, "open_until": utc(600)},
                                                    "models": [model(need=9 * GIB + 1)]}, False),
                ("open, the need is not known", {"rule": {"max_need_gib": 9, "open_until": utc(600)},
                                                 "models": [model(need=None)]}, False),
                ("open, the need is of an old file", {"rule": {"max_need_gib": 9, "open_until": utc(600)}, "age": 100}, False)):
            with self.subTest(name):
                code, result = self.answer(**more)
                asked = more.get("models", [model()])[0]["places"][0]["system"]
                opened = {system["system"]: system["open"] for system in result["systems"]}
                self.assertEqual((code, result["places"], opened[asked]), (0, ["desk"], True) if good else (3, [], False))

    def test_a_name_must_mean_one_model(self):
        # Defect: the answer is about another model than the one that the user meant.
        models = [model("alpha"), model("alpha-large", fit="no"), model("beta")]
        for name, code in (("alpha", 0), ("LARGE", 3), ("alph", 2), ("gamma", 2), ("", 2)):
            with self.subTest(name):
                self.assertEqual(self.run_it(name, models=models).returncode, code)

    def test_a_control_character_of_the_file_is_not_printed(self):
        # Defect: a text of the file changes the terminal, or a cleaned name gets the rule of another system.
        for name, models, code in (("card", [model(gpus=["card\x1b[2J"])], 0), ("system", [model(system="desk\x1b")], 3),
                                   ("model", [model("alpha\x1b")], 3)):
            with self.subTest(name):
                done = self.run_it(models=models)
                self.assertEqual((done.returncode, "\x1b" in done.stdout + done.stderr), (code, False))

    def test_a_bad_setting_exits_2(self):
        # Defect: a misspelt limit or a bad time means "no limit".
        source = {"file": "/m"}
        for name, setting in (
                ("a misspelt key", {"source": source, "systems": {"desk": {"max_need": 9, "open_until": utc(600)}}}),
                ("an open time without a limit", {"source": source, "systems": {"desk": {"open_until": utc(600)}}}),
                ("open and a limit", {"source": source, "systems": {"desk": {"open": True, "max_need_gib": 9}}}),
                ("a time without a zone", {"source": source, "systems": {
                    "desk": {"max_need_gib": 9, "open_until": utc(600)[:-1]}}}),
                ("a text as open", {"source": source, "systems": {"desk": {"open": "false"}}}),
                ("no source", {"systems": {"desk": {"open": True}}}),
                ("an option as the machine", {"source": {**source, "on": "--x"}, "systems": {"desk": {"open": True}}})):
            with self.subTest(name):
                self.assertEqual(self.run_it(setting=setting).returncode, 2)

    def test_the_example_is_a_valid_setting(self):
        self.assertTrue(model_place.load_setting(os.path.join(os.path.dirname(SCRIPTS), "model-place.example.json")))


if __name__ == "__main__":
    unittest.main()
