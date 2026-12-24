"""Where Machine passes a cell and PanGloss does not read its words, runs the word's last rule alone on the recorded
intermediate shape. Another surface means the rule did something else inside the derivation than on the same sounds
spelled as a root: HermitCrab generated a wrong word (machine#650).
usage: crosscheck.py --out DIR --worker PairGrid.dll -> DIR/crosscheck.json"""
import argparse
import glob
import json
import os
import tempfile

from formulas import configs
from run import Worker, run_config


def sounds(tokens):
    """The shape a trace step recorded, without boundaries and deleted segments."""
    return "".join(t for t in tokens if t != "+" and not t.startswith("~"))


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
        alone = run_config(worker, dict(cfg, phon=rules, morph=[], roots=[shape], rule_first=False), tmp, 60)
        return shape, recorded, sorted({g["surface"] for g in alone["gen"]}) if alone else []
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--worker", required=True)
    args = p.parse_args()
    worker, tmp = Worker(args.worker), os.path.join(tempfile.mkdtemp(), "c.xml")
    out = []
    for path in sorted(glob.glob(os.path.join(args.out, "pg", "*.json"))):
        with open(path) as f:
            pg = json.load(f)
        with open(os.path.join(args.out, "units", os.path.basename(path))) as f:
            machine = json.load(f)
        cfgs = configs(tuple(pg["unit"]))
        for key, items in pg["examples"].items():
            if key == "no meeting" or machine["failed"].get(key):
                continue
            item = items[0]
            got = check(worker, cfgs[item["config"]], item["word"], item["sig"], tmp)
            record = dict(unit=os.path.basename(path)[:-5], key=key, word=item["word"], sig=item["sig"],
                          wrong_generation=False)
            if got:
                shape, recorded, alone = got
                record.update(shape=shape, recorded=recorded, alone=alone, wrong_generation=recorded not in alone)
            out.append(record)
    worker.close()
    with open(os.path.join(args.out, "crosscheck.json"), "w") as f:
        json.dump(out, f)
    for r in out:
        print(r["unit"], r["key"], r["word"], r.get("shape"), "->", r.get("recorded"), "alone", r.get("alone"), r["wrong_generation"])


if __name__ == "__main__":
    main()
