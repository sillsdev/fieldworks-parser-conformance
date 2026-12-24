"""report.py --out DIR: grid.tsv (one row per formula) and summary.txt from the unit files run.py wrote."""
import argparse
import collections
import json
import os

from formulas import formulas
from run import unit_name


def load(out):
    units = {}
    for name in os.listdir(os.path.join(out, "units")):
        if name.endswith(".json"):
            with open(os.path.join(out, "units", name)) as f:
                units[name[:-5]] = json.load(f)
    return units


def cell(formula, units, known):
    if formula["not_writable"]:
        return dict(status="not writable", words=0, failures=0, group=formula["not_writable"])
    u = units.get(unit_name(tuple(formula["unit"])))
    if u is None:
        return dict(status="not finished", words=0, failures=0, group="not run")
    key = f"{formula['first']} {formula['second']} {formula['place']}"
    words, failures = u["realised"].get(key, 0), u["failed"].get(key, 0)
    group = known.get(formula["id"], "")
    if failures and not u.get("hard", {}).get(key, 0) and not group:
        group = "K679"
    if failures:
        status = "failed known" if group and not group.startswith("U") else "failed unexplained"
    elif u["timeouts"] or u["done"] < u["configs"]:
        status, group = "not finished", f"{u['done']}/{u['configs']} grammars, {u['timeouts']} timed out"
    elif words:
        status, group = "passed", ""
    else:
        status, group = "not exercised", ""
    return dict(status=status, words=words, failures=failures, group=group)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    args = p.parse_args()
    units = load(args.out)
    known = {}
    path = os.path.join(args.out, "cell-groups.json")
    if os.path.exists(path):
        with open(path) as f:
            known = json.load(f)
    counts = collections.Counter()
    with open(os.path.join(args.out, "grid.tsv"), "w") as f:
        f.write("formula\tstatus\twords\tfailures\tissue or group\n")
        for formula in formulas():
            c = cell(formula, units, known)
            counts[c["status"]] += 1
            f.write(f"{formula['id']}\t{c['status']}\t{c['words']}\t{c['failures']}\t{c['group']}\n")
    lines = [f"cells {sum(counts.values())}"] + [f"  {k}: {v}" for k, v in sorted(counts.items())]
    lines.append(f"units run {len(units)}; grammars {sum(u['done'] for u in units.values())}; "
                 f"timed out {sum(u['timeouts'] for u in units.values())}; with engine errors {sum(u['error_configs'] for u in units.values())}")
    lines.append(f"units with failures where the steps did not meet: {sum(1 for u in units.values() if u['failed'].get('no meeting'))}")
    lines.append(f"units with extra parses: {sum(1 for u in units.values() if u['extras'])}")
    text = "\n".join(lines) + "\n"
    with open(os.path.join(args.out, "summary.txt"), "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
