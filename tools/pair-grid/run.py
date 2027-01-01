"""Runs the grid. usage: run.py --out DIR --worker PairGrid.dll [--jobs 4] [--unit REGEX] [--replay]

One JSON file per unit goes to DIR/units; a unit whose file is there is skipped. report.py makes grid.tsv from them.
The engine's raw answers go to DIR/raw/machine; a grammar recorded there is not run again, so after a change to the
counting, delete DIR/units and run with --replay."""
import argparse
import concurrent.futures
import json
import os
import queue
import re
import select
import subprocess
import tempfile
import threading
import time

from formulas import KINDS, configs, grammar_kind, units
from meet import meetings
from raw import Raw, engine_id
from steps import grammar_xml

GRAMMAR_SECONDS = 30
UNIT_SECONDS = 300
KEEP = 3
SLOW_SECONDS = 30


def watch(unit, index):
    """A started timer that says so if counting this grammar (our own code, which has no time cap) takes long."""
    timer = threading.Timer(SLOW_SECONDS, print, [f"{unit_name(unit)}: counting grammar {index} takes over {SLOW_SECONDS} s"],
                            {"flush": True})
    timer.daemon = True
    timer.start()
    return timer


class Worker:
    def __init__(self, dll):
        self.dll, self.proc, self.buf = dll, None, b""

    def ask(self, path, seconds, generate_only=False):
        if self.proc is None:
            self.proc = subprocess.Popen(["dotnet", self.dll], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.buf = b""
        self.proc.stdin.write((("G\t" if generate_only else "") + path + "\n").encode())
        self.proc.stdin.flush()
        end = time.time() + seconds
        while b"\n" not in self.buf:
            left = end - time.time()
            if left <= 0 or not select.select([self.proc.stdout], [], [], left)[0]:
                self.close()
                return None
            chunk = os.read(self.proc.stdout.fileno(), 1 << 20)
            if not chunk:
                self.close()
                return {"gen": [], "parse": {}, "errors": ["worker died"]}
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def close(self):
        if self.proc:
            self.proc.kill()
            self.proc.wait()
            self.proc = None


def unit_name(unit):
    a, da, b, db, group = unit
    return f"{a}{da}_{b}{db}_{group}"


def run_config(worker, cfg, path, seconds=GRAMMAR_SECONDS):
    with open(path, "w") as f:
        f.write(grammar_xml(cfg))
    return worker.ask(path, seconds)


def recorded_config(raw, worker, cfg, path, seconds):
    xml = grammar_xml(cfg)

    def call():
        with open(path, "w") as f:
            f.write(xml)
        return worker.ask(path, seconds)
    return raw.ask(xml, call)


def failures_of(result):
    """(kind, reapps, surface, signature, reading or None). kind: missed = generated and not parsed; extra."""
    gen = {}
    for r in result["gen"]:
        gen.setdefault((r["surface"], r["sig"]), []).append(r)
    by_surface = {}
    for s, sig in gen:
        by_surface.setdefault(s, set()).add(sig)
    for reapps, parsed in result["parse"].items():
        if reapps == "4":
            continue
        for (s, sig), readings in gen.items():
            if s in parsed and sig not in parsed[s]:
                for r in readings:
                    yield "missed", reapps, s, sig, r
        for s, sigs in parsed.items():
            for sig in sigs:
                if sig not in by_surface.get(s, ()):
                    yield "extra", reapps, s, sig, None


def writes_deleted(steps):
    """A phonological rule that rewrites a deleted node is wrong in synthesis (machine#691)."""
    return any(s["rule"].startswith("P") and len(s["in"]) == len(s["out"])
               and any(a.startswith("~") and a != b for a, b in zip(s["in"], s["out"]))
               for s in steps)


def run_unit(unit, worker, out, replay=False):
    path = os.path.join(out, "units", unit_name(unit) + ".json")
    if os.path.exists(path):
        return
    cfgs = configs(unit)
    raw = Raw(os.path.join(out, "raw", "machine"), unit_name(unit), engine_id(getattr(worker, "dll", None)), replay)
    spent = 0.0
    kinds = {k: dict(configs=0, done=0, timeouts=0, crashed=0, errors=[], error_configs=0, realised={}, failed={},
                     hard={}, examples={}, extras={}) for k in KINDS}
    for cfg in cfgs:
        kinds[grammar_kind(cfg)]["configs"] += 1
    tmp = os.path.join(tempfile.gettempdir(), f"pair-grid-{os.getpid()}-{unit_name(unit)}.xml")
    for index, cfg in enumerate(cfgs):
        left = UNIT_SECONDS - spent  # engine time, as recorded, so a replay stops where the run did
        if left <= 0:
            break
        record = recorded_config(raw, worker, cfg, tmp, min(GRAMMAR_SECONDS, left))
        if record is None:
            continue
        spent += record["s"]
        result = record["value"]
        b = kinds[grammar_kind(cfg)]
        realised, failed, hard, examples, extras = (b[k] for k in ("realised", "failed", "hard", "examples", "extras"))
        if result is None:
            b["timeouts"] += 1
            continue
        if result["errors"]:
            b["errors"].append([index, result["errors"][:3]])
            b["error_configs"] += 1
        if result["errors"] == ["worker died"]:
            b["crashed"] += 1
            continue
        b["done"] += 1
        slow = watch(unit, index)
        cache = {}

        def meet(reading):
            if id(reading) not in cache:
                cache[id(reading)] = meetings(reading, cfg, unit)
            return cache[id(reading)]

        for reading in result["gen"]:
            for first, second, place in meet(reading)[0]:
                key = f"{first} {second} {place}"
                realised[key] = realised.get(key, 0) + 1
        counted = set()
        for kind, reapps, surface, sig, reading in failures_of(result):
            if (surface, sig, id(reading)) in counted:  # once per word, however many of the passes miss it
                continue
            counted.add((surface, sig, id(reading)))
            cured = sig in result["parse"].get("4", {}).get(surface, result["parse"]["1"].get(surface, []))
            item = dict(config=index, reapps=reapps, word=surface, sig=sig, cured_at_4=cured,
                        parsed=result["parse"][reapps].get(surface, []), rules=[s["rule"] for s in reading["steps"]] if reading else [],
                        steps=[[s["rule"], "".join(s["in"]), "".join(s["out"])] for s in reading["steps"]] if reading else [],
                        writes_deleted=bool(reading) and writes_deleted(reading["steps"]))
            size = (len(cfg["phon"]) + len(cfg["morph"]), len(surface) + len(sig), index)
            if kind == "extra":
                extras.setdefault("n", 0)
                extras["n"] += 1
                if "example" not in extras or size < tuple(extras["size"]):
                    extras.update(example=item, size=list(size))
                continue
            found, applied = meet(reading)
            keys = [f"{f} {s} {p}" for f, s, p in found] or ["no meeting"]
            for key in keys:
                failed[key] = failed.get(key, 0) + 1
                if not cured:
                    hard[key] = hard.get(key, 0) + 1
                    key_hard = key + " !"
                    examples.setdefault(key_hard, []).append((size, item))
                    examples[key_hard] = sorted(examples[key_hard], key=lambda x: x[0])[:KEEP]
                examples.setdefault(key, []).append((size, item))
                examples[key] = sorted(examples[key], key=lambda x: x[0])[:KEEP]
        slow.cancel()
    if os.path.exists(tmp):
        os.remove(tmp)
    for b in kinds.values():
        b.update(never_run=b["configs"] - b["done"] - b["timeouts"] - b["crashed"], errors=b["errors"][:10],
                 examples={k: [i for _, i in v] for k, v in b["examples"].items()})
    with open(path + ".tmp", "w") as f:
        json.dump(dict(kinds, unit=unit, seconds=round(spent, 1)), f)
    os.replace(path + ".tmp", path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--worker", required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--pangloss", help="needed for stem.py, cooccur.py, template.py, feature.py, truncate.py, stratum.py, and spelling.py")
    p.add_argument("--unit", default="")
    p.add_argument("--replay", action="store_true")
    args = p.parse_args()
    for sub in ("units", "pg"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)
    todo = [u for u in units() if re.search(args.unit, unit_name(u))]
    workers = queue.Queue()
    for _ in range(args.jobs):
        workers.put(Worker(args.worker))

    def one(unit):
        w = workers.get()
        try:
            if unit[4] == "stem":
                import stem  # it imports this module
                stem.run_unit(unit, w, args.out, args.pangloss, args.replay)
            elif unit[4] == "cooccur":
                import cooccur  # it imports this module
                cooccur.run_unit(unit, w, args.out, args.pangloss, args.replay)
            elif unit[4] == "template":
                import template  # it imports this module
                template.run_unit(unit, w, args.out, args.pangloss, args.replay)
            elif unit[4] == "feature":
                import feature  # it imports this module
                feature.run_unit(unit, w, args.out, args.pangloss, args.replay)
            elif unit[4] == "truncate":
                import truncate  # it imports this module
                truncate.run_unit(unit, w, args.out, args.pangloss, args.replay)
            elif unit[4] == "stratum":
                import stratum  # it imports this module
                stratum.run_unit(unit, w, args.out, args.pangloss, args.replay)
            elif unit[4] == "spelling":
                import spelling  # it imports this module
                spelling.run_unit(unit, w, args.out, args.pangloss, args.replay)
            else:
                run_unit(unit, w, args.out, args.replay)
        finally:
            workers.put(w)
        print(unit_name(unit), flush=True)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(one, todo))
    while not workers.empty():
        workers.get().close()


if __name__ == "__main__":
    main()
