"""Where Machine passes a cell and PanGloss does not read its words, runs the word's last rule alone on the recorded
intermediate shape. Another surface means the rule did something else inside the derivation than on the same sounds
spelled as a root: HermitCrab generated a wrong word (machine#650).
usage: crosscheck.py --out DIR --worker PairGrid.dll [--jobs 4] -> DIR/crosscheck.json"""
import argparse
import concurrent.futures
import json
import os
import queue
import tempfile
import threading

from formulas import configs
from report import load
from run import Worker, run_config


def sounds(tokens):
    """The shape a trace step recorded, without boundaries and deleted segments."""
    return "".join(t for t in tokens if t != "+" and not t.startswith("~"))


def single_rule_cfg(cfg, rules, shape):
    """Minimal single-rule config for crosscheck, stripping Stage 2 morphological wrapper fields."""
    clean_rules = [{k: v for k, v in p.items() if k not in ("req_mpr", "excl_mpr")} for p in rules]
    out = dict(phon=clean_rules, morph=[], roots=[shape], rule_first=False)
    if cfg.get("spelling"):
        out["spelling"] = cfg["spelling"]
    return out


def check(worker, cfg, word, sig, tmp):
    """(intermediate, recorded output, surfaces of the last rule alone), or None when the last step is not a
    phonological rule."""
    r = run_config(worker, cfg, tmp, 60)
    for reading in r["gen"] if r else []:
        if reading["surface"] != word or reading["sig"] != sig or not reading["steps"]:
            continue
        last = reading["steps"][-1]
        rules = [p for p in cfg["phon"] if p["name"] == last["rule"]]
        if not rules:
            return None
        shape, recorded = sounds(last["in"]), sounds(last["out"])
        alone = run_config(worker, single_rule_cfg(cfg, rules, shape), tmp, 60)
        return shape, recorded, sorted({g["surface"] for g in alone["gen"]}) if alone and not alone["errors"] else []
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--worker", required=True)
    p.add_argument("--jobs", type=int, default=4)
    args = p.parse_args()
    todo = []
    machines = load(args.out)
    for name, pg in sorted(load(args.out, "pg").items()):
        machine = machines[name]
        for key, items in pg["examples"].items():
            if key != "no meeting" and not machine["failed"].get(key):
                todo.append((name, tuple(pg["unit"]), key, items[0]))
    workers = queue.Queue()
    for _ in range(args.jobs):
        workers.put(Worker(args.worker))
    tmpdir = tempfile.mkdtemp()

    def one(case):
        name, unit, key, item = case
        cfg = configs(unit)[item["config"]]
        worker = workers.get()
        try:
            got = check(worker, cfg, item["word"], item["sig"], os.path.join(tmpdir, f"{name}.{threading.get_ident()}.xml"))
        finally:
            workers.put(worker)
        record = dict(unit=name, key=key, word=item["word"], sig=item["sig"], wrong_generation=False)
        if got:
            shape, recorded, alone = got
            record.update(shape=shape, recorded=recorded, alone=alone, wrong_generation=bool(alone) and recorded not in alone)
        return record

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        out = list(pool.map(one, todo))
    while not workers.empty():
        workers.get().close()
    with open(os.path.join(args.out, "crosscheck.json"), "w") as f:
        json.dump(out, f)
    for r in out:
        print(r["unit"], r["key"], r["word"], r.get("shape"), "->", r.get("recorded"), "alone", r.get("alone"), r["wrong_generation"])


if __name__ == "__main__":
    main()
