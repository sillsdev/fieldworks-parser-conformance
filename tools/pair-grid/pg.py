"""Parses the same generated words, on the same grammars, with PanGloss. usage: pg.py --out DIR --worker PairGrid.dll
--pangloss BIN [--jobs 4] [--unit REGEX]. Generation is still Machine's synthesis (the worker, generate only). One
JSON file per unit goes to DIR/pg; report.py adds the PanGloss columns from them."""
import argparse
import concurrent.futures
import json
import os
import queue
import re
import subprocess
import tempfile
import time

from formulas import configs, units
from meet import meetings
from run import GRAMMAR_SECONDS, UNIT_SECONDS, Worker, unit_name
from steps import grammar_xml


def pangloss_parse(binary, grammar, words, tmp):
    """surface -> set of morpheme sequences, or None for a word PanGloss did not finish; or an error string."""
    with open(tmp + ".words", "w") as f:
        f.write("".join(w + "\n" for w in words))
    try:
        r = subprocess.run([binary, "batch", grammar, tmp + ".words", "--out", tmp + ".tsv", "--threads", "1",
                            "--guess=false", "--word-timeout-ms", "5000"], capture_output=True, text=True, timeout=GRAMMAR_SECONDS)
    except subprocess.TimeoutExpired:
        return "timeout"
    if r.returncode:
        return (r.stderr.strip().splitlines() or ["exit %d" % r.returncode])[-1][:200]
    got = {}
    with open(tmp + ".tsv") as f:
        for line in f:
            row = line.rstrip("\n").split("\t")
            if len(row) >= 5 and row[0].isdigit():
                got[row[1]] = {x.split("|")[0] for x in row[4].split(";") if "|" in x} if row[3] == "ok" else None
    return got


def run_unit(unit, worker, out, binary):
    path = os.path.join(out, "pg", unit_name(unit) + ".json")
    if os.path.exists(path):
        return
    started = time.time()
    cfgs = configs(unit)
    failed, examples, errors = {}, {}, []
    done = unfinished = error_configs = 0
    with tempfile.TemporaryDirectory() as t:
        tmp = os.path.join(t, "g")
        for index, cfg in enumerate(cfgs):
            left = UNIT_SECONDS - (time.time() - started)
            if left <= 0:
                break
            with open(tmp + ".xml", "w") as f:
                f.write(grammar_xml(cfg))
            result = worker.ask(tmp + ".xml", min(GRAMMAR_SECONDS, left), generate_only=True)
            if result is None:
                unfinished += 1
                continue
            readings = [r for r in result["gen"]]
            words = sorted({r["surface"] for r in readings})
            got = pangloss_parse(binary, tmp + ".xml", words, tmp) if words else {}
            if isinstance(got, str):
                error_configs += 1
                if len(errors) < 5:
                    errors.append([index, got])
                continue
            done += 1
            for reading in readings:
                parsed = got.get(reading["surface"])
                if parsed is None:  # capped or timed out: neither read nor missed
                    unfinished += reading["surface"] in got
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
    with open(path + ".tmp", "w") as f:
        json.dump(dict(unit=unit, configs=len(cfgs), done=done, unfinished=unfinished, error_configs=error_configs,
                       errors=errors, failed=failed, seconds=round(time.time() - started, 1),
                       examples={k: [i for _, i in v] for k, v in examples.items()}), f)
    os.replace(path + ".tmp", path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--worker", required=True)
    p.add_argument("--pangloss", required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--unit", default="")
    args = p.parse_args()
    os.makedirs(os.path.join(args.out, "pg"), exist_ok=True)
    todo = [u for u in units() if re.search(args.unit, unit_name(u))]
    workers = queue.Queue()
    for _ in range(args.jobs):
        workers.put(Worker(args.worker))

    def one(unit):
        w = workers.get()
        try:
            run_unit(unit, w, args.out, args.pangloss)
        finally:
            workers.put(w)
        print(unit_name(unit), flush=True)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(one, todo))
    while not workers.empty():
        workers.get().close()


if __name__ == "__main__":
    main()
