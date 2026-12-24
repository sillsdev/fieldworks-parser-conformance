"""The stem-name units. Generation and parsing share HermitCrab's stem-name check, so parsing back cannot see it wrong
(machine#663). Here the words to try are also every word the same forms make with the stem names removed, and both
engines parse each on the real grammar: a reading one gives and the other does not is a failure of the one without it.
PanGloss follows the owner's ruling on machine#663, so it is the one expected to read more."""
import json
import os
import tempfile

from formulas import STEM_ROOTS, configs
from pg import pangloss_parse
from raw import Raw, engine_id
from run import GRAMMAR_SECONDS, UNIT_SECONDS, unit_name
from steps import STEPS, grammar_xml


def places(sig, cfg, unit):
    """The formula places a reading realises: the slot of a stem-named root, once the other step is in the word."""
    second = unit[2]
    ids = sig.split("+")
    roots = [i[2:] for i in ids if i.startswith("r.")]
    if not any(r in STEM_ROOTS for r in roots):
        return []
    if second == "K":
        if len(roots) < 2:
            return []
        shape = dict(cfg["morph"])["M1"]
        slots = ("head", "nonhead") if shape == "cmp:head" else ("nonhead", "head")
        return sorted({slot for slot, r in zip(slots, roots) if r in STEM_ROOTS})
    if STEPS[second]["kind"] == "morph" and "M1" not in ids:
        return []
    return ["on"]


def ask_engines(worker, cfg, binary, tmp):
    """Every engine answer for one grammar; None when the worker or the parse ran out of time."""
    real, bare = os.path.join(tmp, "real.xml"), os.path.join(tmp, "bare.xml")
    for file, c in ((real, cfg), (bare, dict(cfg, bare=True))):
        with open(file, "w") as f:
            f.write(grammar_xml(c))
    made = worker.ask(real, GRAMMAR_SECONDS, generate_only=True)
    spelled = made and worker.ask(bare, GRAMMAR_SECONDS, generate_only=True)
    if made is None or spelled is None:
        return None
    words = sorted({g["surface"] for g in made["gen"] + spelled["gen"]})
    machine = worker.ask(f"P\t{real}\t{' '.join(words)}", GRAMMAR_SECONDS) if words else {"parse": {"1": {}}, "errors": []}
    if machine is None:
        return None
    other = pangloss_parse(binary, real, words, os.path.join(tmp, "pg")) if words else {}
    if not isinstance(other, str):
        other = {w: None if v is None else sorted(v) for w, v in other.items()}
    return dict(made=made, spelled=spelled, words=words, machine=machine, other=other)


def run_unit(unit, worker, out, binary, replay=False):
    path = os.path.join(out, "units", unit_name(unit) + ".json")
    if os.path.exists(path):
        return
    cfgs = configs(unit)
    raw = Raw(os.path.join(out, "raw", "stem"), unit_name(unit),
              engine_id(getattr(worker, "dll", None), binary), replay)
    spent = 0.0
    totals = dict(realised={}, failed={}, examples={}, pg_failed={}, pg_examples={})
    errors, pg_errors = [], []
    done = timeouts = crashed = unfinished = 0

    def count(table, sig, cfg, item=None):
        for place in places(sig, cfg, unit):
            key = f"N {unit[2]} {place}"
            totals[table][key] = totals[table].get(key, 0) + 1
            if item and len(totals[table.replace("failed", "examples")].setdefault(key, [])) < 3:
                totals[table.replace("failed", "examples")][key].append(item)

    with tempfile.TemporaryDirectory() as t:
        for index, cfg in enumerate(cfgs):
            if spent >= UNIT_SECONDS:
                break
            record = raw.ask(grammar_xml(cfg), lambda: ask_engines(worker, cfg, binary, t))
            if record is None:
                continue
            spent += record["s"]
            value = record["value"]
            if value is None:
                timeouts += 1
                continue
            made, machine, other = value["made"], value["machine"], value["other"]
            failures = made["errors"] + value["spelled"]["errors"] + machine["errors"]
            if failures:
                errors.append([index, failures[:3]])
            if "worker died" in failures:
                crashed += 1
                continue
            done += 1
            if isinstance(other, str):
                pg_errors.append([index, [other]])
                continue
            own = {(g["surface"], g["sig"]) for g in made["gen"]}
            for word in value["words"]:
                mine, theirs = set(machine["parse"]["1"].get(word, [])), other.get(word)
                unfinished += theirs is None
                theirs_set = set(theirs or ())
                for sig in mine | theirs_set | {s for w, s in own if w == word}:
                    count("realised", sig, cfg)
                    item = dict(config=index, word=word, sig=sig, generated=(word, sig) in own,
                                machine=sig in mine, pangloss=sig in theirs_set)
                    if sig not in mine:
                        count("failed", sig, cfg, item)
                    if theirs is not None and sig not in theirs_set:
                        count("pg_failed", sig, cfg, item)
    common = dict(unit=unit, configs=len(cfgs), done=done, seconds=round(spent, 1))
    with open(os.path.join(out, "pg", unit_name(unit) + ".json"), "w") as f:
        json.dump(dict(common, unfinished=unfinished, error_configs=len(errors) + len(pg_errors),
                       errors=(errors + pg_errors)[:5], failed=totals["pg_failed"], examples=totals["pg_examples"]), f)
    # words PanGloss could not be asked about hold no comparison, so they keep the cell from passing too
    with open(path, "w") as f:
        json.dump(dict(common, timeouts=timeouts, crashed=crashed, never_run=len(cfgs) - done - timeouts - crashed,
                       error_configs=len(errors) + len(pg_errors), errors=(errors + pg_errors)[:5],
                       realised=totals["realised"], failed=totals["failed"], hard=totals["failed"], extras={},
                       examples=totals["examples"]), f)
