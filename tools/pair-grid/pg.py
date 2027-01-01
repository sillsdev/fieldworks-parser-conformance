"""Parses the same generated words, on the same grammars, with PanGloss. usage: pg.py --out DIR --worker PairGrid.dll
--pangloss BIN [--jobs 4] [--unit REGEX] [--replay]. Generation is still Machine's synthesis (the worker, generate
only). One JSON file per unit goes to DIR/pg; report.py adds the PanGloss columns from them. Raw answers go to
DIR/raw/pangloss, as in run.py."""
import argparse
import concurrent.futures
import json
import os
import queue
import re
import subprocess
import tempfile

from formulas import KINDS, configs, grammar_kind, units
from meet import meetings
from raw import Raw, engine_id
from run import GRAMMAR_SECONDS, UNIT_SECONDS, Worker, unit_name, watch
from steps import grammar_xml


def pangloss_parse(binary, grammar, words, tmp):
    """surface -> set of morpheme sequences, or None for a word PanGloss did not finish; or an error string."""
    with open(tmp + ".words", "w", encoding="utf-8") as f:
        f.write("".join(w + "\n" for w in words))
    try:
        r = subprocess.run([binary, "batch", grammar, tmp + ".words", "--out", tmp + ".tsv", "--threads", "1",
                            "--guess=false", "--word-timeout-ms", "5000"], capture_output=True, text=True,
                           encoding="utf-8", timeout=GRAMMAR_SECONDS)
    except subprocess.TimeoutExpired:
        return "timeout"
    if r.returncode:
        return (r.stderr.strip().splitlines() or ["exit %d" % r.returncode])[-1][:200]
    got = {}
    with open(tmp + ".tsv", encoding="utf-8") as f:
        for line in f:
            row = line.rstrip("\n").split("\t")
            if len(row) >= 5 and row[0].isdigit():
                got[row[1]] = {x.split("|")[0] for x in row[4].split(";") if "|" in x} if row[3] == "ok" else None
    return got


def run_unit(unit, worker, out, binary, replay=False):
    path = os.path.join(out, "pg", unit_name(unit) + ".json")
    if os.path.exists(path):
        return
    raw = Raw(os.path.join(out, "raw", "pangloss"), unit_name(unit),
              engine_id(getattr(worker, "dll", None), binary), replay)
    spent = 0.0
    cfgs = configs(unit)
    kinds = {k: dict(configs=0, done=0, unfinished=0, error_configs=0, errors=[], failed={}, examples={}) for k in KINDS}
    for cfg in cfgs:
        kinds[grammar_kind(cfg)]["configs"] += 1
    with tempfile.TemporaryDirectory() as t:
        tmp = os.path.join(t, "g")
        for index, cfg in enumerate(cfgs):
            left = UNIT_SECONDS - spent
            if left <= 0:
                break
            xml = grammar_xml(cfg)

            def call():
                with open(tmp + ".xml", "w") as f:
                    f.write(xml)
                result = worker.ask(tmp + ".xml", min(GRAMMAR_SECONDS, left), generate_only=True)
                if result is None:
                    return None
                words = sorted({r["surface"] for r in result["gen"]})
                got = pangloss_parse(binary, tmp + ".xml", words, tmp) if words else {}
                if not isinstance(got, str):
                    got = {w: None if v is None else sorted(v) for w, v in got.items()}
                return dict(gen=result["gen"], errors=result["errors"], got=got)

            record = raw.ask(xml, call)
            if record is None:
                continue
            spent += record["s"]
            value = record["value"]
            b = kinds[grammar_kind(cfg)]
            failed, examples, errors = b["failed"], b["examples"], b["errors"]
            if value is None:
                b["unfinished"] += 1
                continue
            if value["errors"]:  # generation was partial, so what follows is not the whole grammar
                b["error_configs"] += 1
                if len(errors) < 5:
                    errors.append([index, value["errors"][:3]])
            readings, got = value["gen"], value["got"]
            if isinstance(got, str):
                b["error_configs"] += 1
                if len(errors) < 5:
                    errors.append([index, got])
                continue
            b["done"] += 1
            slow = watch(unit, index)
            for reading in readings:
                parsed = got.get(reading["surface"])
                if parsed is None:  # capped, timed out or no row at all: neither read nor missed
                    b["unfinished"] += 1
                    continue
                if reading["sig"] in parsed:
                    continue
                found, _ = meetings(reading, cfg, unit)
                for key in [f"{a} {b} {p}" for a, b, p in found] or ["no meeting"]:
                    failed[key] = failed.get(key, 0) + 1
                    item = dict(config=index, word=reading["surface"], sig=reading["sig"], parsed=sorted(parsed))
                    size = [len(cfg["phon"]) + len(cfg["morph"]), len(item["word"]) + len(item["sig"]), index]
                    examples.setdefault(key, []).append([size, item])
                    examples[key] = sorted(examples[key], key=lambda x: x[0])[:3]
            slow.cancel()
    for b in kinds.values():
        b["examples"] = {k: [i for _, i in v] for k, v in b["examples"].items()}
    with open(path + ".tmp", "w") as f:
        json.dump(dict(kinds, unit=unit, seconds=round(spent, 1)), f)
    os.replace(path + ".tmp", path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--worker", required=True)
    p.add_argument("--pangloss", required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--unit", default="")
    p.add_argument("--replay", action="store_true")
    args = p.parse_args()
    os.makedirs(os.path.join(args.out, "pg"), exist_ok=True)
    # stem-name, co-occurrence, template, feature, truncate, stratum, and spelling units need both engines at once, through run.py
    todo = [u for u in units() if u[4] not in ("stem", "cooccur", "template", "feature", "truncate", "stratum", "spelling")
            and re.search(args.unit, unit_name(u))]
    workers = queue.Queue()
    for _ in range(args.jobs):
        workers.put(Worker(args.worker))

    def one(unit):
        w = workers.get()
        try:
            run_unit(unit, w, args.out, args.pangloss, args.replay)
        finally:
            workers.put(w)
        print(unit_name(unit), flush=True)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(one, todo))
    while not workers.empty():
        workers.get().close()


if __name__ == "__main__":
    main()
