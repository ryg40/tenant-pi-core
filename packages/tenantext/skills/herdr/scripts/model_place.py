#!/usr/bin/env python3
"""Show on which system a model runs or has room. It reads one file: it asks no system, and starts and wakes nothing.

Usage: model-place <model> [--json]

<model> is the id of a model in the file, or a part that only one id has (upper and lower case are the same). With no
such id, or with several, the command lists the ids and ends with exit code 2.

The answer is advice about size only. The file does not know if the model is installed on a system or how fast it is.

The rule:
1. A system is a place for the model when the model runs there or fits there now, and the setting opens the system.
2. A system without a rule in the setting is closed. A closed system is never a place, also when the model runs there.
3. A value that is not known never counts as room. When the file is older than 90 seconds, no value is known, also not
   the need of the model.
4. Without a known need, no room is known: "fits now" becomes "not known". A system where the model runs is still a
   place, because that is a fact and not room.

The setting is <XDG_CONFIG_HOME or ~/.config>/herdr-skill/model-place.json on the machine that runs the command
(model-place.example.json). An unknown key is an error. It has these keys:
  source   {"on": machine, "file": path}: the file with the reading of all systems. on is a name of `hc machine ls`;
           leave it out, or give null, for this machine
  systems  one rule for each system, under the id that the system has in the file. A rule has one of these forms:
             {"open": true}    always open
             {"open": false}   always closed
             {"max_need_gib": number, "open_until": time}
                               open until this time, and only for a model that needs at most this many GiB (2^30
                               bytes). The time is UTC, in exactly the form 2026-01-31T12:00:00Z. Without open_until,
                               or after it, the system is closed
  comment  a text for people

A collector writes the file each minute. These keys count: schema (1), checked_at (UTC, in the form above) and models.
A model has id, need_bytes and places. A place has system, gpus (names) and fit: running, now, after_unload (it fits
after another program leaves the GPU memory), no or unknown. Another value of fit means "not known", and so does now or
after_unload when need_bytes is not a number above 0. A file that is larger than 256 KiB, not readable or of another
form gives no value.
A machine is asked through `hc exec --on`, and only when herdr-core runs here and shows it as connected. It needs
python3. The read has 5 seconds.

--json prints one line: version, model (its id, or null when the file is not readable or of another form), need_bytes
(null when it is not known, also for an old file), checked_at, problem (why no value is known, else null), places (the
ids of the systems that are a place) and systems. A system has system, place (true or false), open (true or false, for
this model), closed_because (a text or null), fit (one of the five values) and gpus.

Exit codes: 0 at least one system is a place, 3 no system is a place, 2 bad input (an option, the model or the setting).
"""
import argparse
import json
import shutil
import sys
import time

sys.dont_write_bytecode = True  # it writes no file, also no __pycache__
import place  # noqa: E402
from place import BadInput, GIB, plain  # noqa: E402

FITS = {"running": "runs there now", "now": "fits now", "after_unload": "fits only after another program leaves the GPU memory",
        "no": "does not fit", "unknown": "not known"}
NOTE = "This is about size only: the file does not know if the model is installed there or how fast it is."


# --- The setting ----------------------------------------------------------------------------------------------------

def load_setting(path):
    data = place.read_setting(path)

    def check(good, text):
        if not good:
            raise BadInput(f"{path}: {text}")

    check(isinstance(data, dict) and set(data) - {"comment"} == {"source", "systems"}, "needs two keys, `source` and `systems`")
    source, systems = data["source"], data["systems"]
    check(isinstance(source, dict) and set(source) - {"on"} == {"file"} and place.is_file(source["file"])
          and (source.get("on") is None or place.is_machine(source["on"])),
          "`source` needs `file` (a path from / or ~/); `on` is a machine name or null")
    check(isinstance(systems, dict) and systems, "`systems` must be an object with an entry")
    for name, rule in systems.items():
        check(name and plain(name) == name, "a system has a name that is empty, too long or not printable")
        check(isinstance(rule, dict) and (
            set(rule) == {"open"} and type(rule["open"]) is bool
            or set(rule) - {"open_until"} == {"max_need_gib"} and place.is_amount(rule["max_need_gib"])
            and ("open_until" not in rule or place.utc_time(rule["open_until"]) is not None)),
            f"{name}: a rule is `open` (true or false), or `max_need_gib` (a number from 0 to 1000000) with `open_until` "
            "(a time such as 2026-01-31T12:00:00Z)")
    return source, systems


def closed_because(rule, need, now):
    """Why a system is closed for a model that needs this many bytes, or None when it is open."""
    if rule is None:
        return "no rule in the setting"
    if "open" in rule:
        return None if rule["open"] else "the setting says so"
    if "open_until" not in rule:
        return "no open time in the setting"
    if now >= place.utc_time(rule["open_until"]):
        return "its open time ended at " + rule["open_until"]
    if need is None:
        return "it is open only for small models, and the need is not known"
    if need > rule["max_need_gib"] * GIB:
        return f"it is open only for models up to {rule['max_need_gib']:g} GiB"
    return None


# --- The file -------------------------------------------------------------------------------------------------------

def read_source(source):
    """(the answer of place.text_and_time, None), or (None, the problem)."""
    hc, env = shutil.which("herdr-core") or shutil.which("hc"), place.hc_env()
    answer, problem = place.run_on(source.get("on"), place.text_and_time, source["file"], hc, env,
                                   lambda: place.machine_states(hc, env))
    if problem:
        return None, problem
    said = place.parsed(answer[1]) if answer[0] == 0 else None
    if not (isinstance(said, dict) and set(said) == {"text", "now"} and type(said["now"]) is float
            and isinstance(said["text"], (str, type(None)))):
        return None, place.failure(*answer)
    return (said, None) if said["text"] is not None else (None, "the file is missing, too large or not readable")


def models_of(text):
    """(the time of the file, {id: model}) with checked values, or None when the file has another form. Each text of
    the result is printable. One bad id refuses the whole file: a rule must not count for another system."""
    data = place.parsed(text, parse_constant=int)
    if not isinstance(data, dict) or type(data.get("schema")) is not int or data["schema"] != 1:
        return None

    def named(rows, key):
        """{name: row}, or None when a row has no good name or two rows have the same one."""
        if not isinstance(rows, list) or not all(isinstance(row, dict) and isinstance(row.get(key), str) and row[key]
                                                 and plain(row[key]) == row[key] for row in rows):
            return None
        found = {row[key]: row for row in rows}
        return found if len(found) == len(rows) else None

    models = named(data.get("models"), "id")
    if not models or place.utc_time(data.get("checked_at")) is None:
        return None
    result = {}
    for name, model in models.items():
        places, need = named(model.get("places"), "system"), model.get("need_bytes")
        need = need if type(need) is int and 0 < need <= 2**63 else None
        if places is None:
            return None
        rows = {}
        for system, row in places.items():
            fit, gpus = row.get("fit"), row.get("gpus")
            fit = fit if isinstance(fit, str) and fit in FITS else "unknown"
            if need is None and fit in ("now", "after_unload"):
                fit = "unknown"  # room is a comparison with the need; `running` is a fact without it
            good = isinstance(gpus, list) and all(isinstance(gpu, str) for gpu in gpus)
            rows[system] = {"fit": fit, "gpus": [plain(gpu) for gpu in gpus] if good else []}
        result[name] = {"need_bytes": need, "places": rows}
    return data["checked_at"], result


def find(name, models):
    if name in models:
        return name
    part = name.strip().casefold()
    found = [known for known in models if part and part in known.casefold()]
    if len(found) == 1:
        return found[0]
    raise BadInput(f"{'several models have' if found else 'no model has'} the name {plain(name) or '(empty)'}. The ids are:\n"
                   + "\n".join("  " + plain(known) for known in found or models))


# --- The answer -----------------------------------------------------------------------------------------------------

def answer_of(name, systems, said, problem, now):
    """The answer for a model; said is the answer of read_source. BadInput when the name is not one model."""
    checked_at, model, need, rows = None, None, None, {}
    known = models_of(said["text"]) if said else None
    if said and not known:
        problem = "the file has another form"
    if known:
        checked_at, models = known
        model = find(name, models)
        rows = models[model]["places"]
        if place.fresh(checked_at, said["now"]):
            need = models[model]["need_bytes"]
        else:
            problem = f"the file is not from the last {place.SAMPLE_AGE} seconds"
    entries = []
    for system in [*rows, *(system for system in systems if system not in rows)]:
        row = rows[system] if system in rows and not problem else {"fit": "unknown", "gpus": []}
        closed = closed_because(systems.get(system), need, now)
        entries.append({"system": system, "place": closed is None and row["fit"] in ("running", "now"),
                        "open": closed is None, "closed_because": closed, **row})
    return {"version": 1, "model": model, "need_bytes": need, "checked_at": checked_at,
            "problem": problem and plain(problem), "places": [entry["system"] for entry in entries if entry["place"]],
            "systems": entries}


def text_of(result, name):
    need = result["need_bytes"]
    lines = [plain(result["model"] or name) + (f", needs {need / GIB:.1f} GiB" if need else ", need not known"),
             "Runs or fits now on: " + plain(", ".join(result["places"])) if result["places"]
             else "No open system is known to run it or to have room for it now."]
    if result["problem"]:
        lines.append(f"No value is known: {result['problem']}" + (f" (its time is {result['checked_at']})" if result["checked_at"] else ""))
    for entry in result["systems"]:
        gpus = f" ({plain(', '.join(entry['gpus']))})" if entry["gpus"] else ""
        lines.append(f"  {plain(entry['system'])}: " + (FITS[entry["fit"]] + gpus if entry["open"]
                                                         else f"closed, not a place: {entry['closed_because']}"))
    return "\n".join([*lines, NOTE])


def main(argv):
    parser = argparse.ArgumentParser(prog="model-place", formatter_class=argparse.RawDescriptionHelpFormatter,
                                     description=__doc__.split("\n\nUsage:")[0], epilog=__doc__.split("\n\n", 2)[2])
    parser.add_argument("model")
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args(argv)
    try:
        source, systems = load_setting(place.setting_path("model-place.json"))
        result = answer_of(options.model, systems, *read_source(source), time.time())
    except BadInput as error:
        print(f"model-place: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result) if options.json else text_of(result, options.model))
    return 0 if result["places"] else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
