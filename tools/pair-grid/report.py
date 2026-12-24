"""report.py --out DIR: grid.tsv (one row per formula) and summary.txt from the unit files run.py wrote."""
import argparse
import collections
import json
import os

from formulas import configs, formulas, units as planned_units
from run import unit_name


# groups assigned from the grammar's shape, with no control run for the cell
SHAPE_ONLY = ("STRATUM", "INSERT2", "META", "META-DEL", "SUBRULES", "WINDOW-SIM", "WINDOW-IT")


def excluded_but_realised(all_formulas, units):
    """Keys some word realised although the formula is declared not writable, impossible or hidden: the claim or
    meet.py is wrong."""
    live, excluded = set(), []
    for f in all_formulas:
        if f["unit"]:
            entry = (unit_name(tuple(f["unit"])), f"{f['first']} {f['second']} {f['place']}")
            if f["not_writable"] or f.get("verdict"):
                excluded.append(entry)
            else:
                live.add(entry)
    return sorted({(n, k) for n, k in excluded if (n, k) not in live and n in units
                   and (units[n]["realised"].get(k) or units[n]["failed"].get(k))})


def load(out, sub="units"):
    """The unit files of this formula list; others in the folder (a later branch's) are left alone."""
    units = {}
    planned = {unit_name(u) + ".json" for u in planned_units()}
    for name in os.listdir(os.path.join(out, sub)) if os.path.isdir(os.path.join(out, sub)) else []:
        if name in planned:
            with open(os.path.join(out, sub, name)) as f:
                units[name[:-5]] = json.load(f)
    return units


def cell(formula, units, known):
    if formula["not_writable"]:
        return dict(status="not writable", words=0, failures=0, group=formula["not_writable"])
    if formula.get("verdict"):
        status, reason = formula["verdict"]
        return dict(status=status, words=0, failures=0, group=reason)
    u = units.get(unit_name(tuple(formula["unit"])))
    if u is None:
        return dict(status="crashed or not run", words=0, failures=0, group="not run")
    key = f"{formula['first']} {formula['second']} {formula['place']}"
    words, failures = u["realised"].get(key, 0), u["failed"].get(key, 0)
    group = known.get(formula["id"], "")
    if group == "B650":  # the engines disagree and Machine is the one that is wrong
        return dict(status="failed known", words=words, failures=failures, group=group)
    if failures and not u.get("hard", {}).get(key, 0) and not group:
        group = "K679"
    if failures:
        if not group or group.startswith("U"):
            status = "failed unexplained"
        elif group in SHAPE_ONLY:
            status = "failed like a known issue (by shape)"
        else:
            status = "failed known"
    elif u["timeouts"] or u["error_configs"] or u.get("unanswered") or u["done"] < u["configs"]:
        # a grammar that crashed, timed out or never ran may hold the failing word, so this is never a pass
        status = "crashed or not run"
        group = (f"{u['done']}/{u['configs']} grammars ran; {u['timeouts']} timed out, {u['crashed']} killed the worker, "
                 f"{u['never_run']} never run; {u['error_configs']} with engine errors, {u.get('unanswered', 0)} with a word "
                 "PanGloss did not finish")
    elif words:
        status, group = "passed", ""
    else:
        status, group = "not exercised", ""
    return dict(status=status, words=words, failures=failures, group=group)


def pangloss(formula, pg, c):
    """reads / misses N / - (nothing generated, or the cell is not writable)."""
    if formula["not_writable"] or formula.get("verdict"):
        return "-"
    u = pg.get(unit_name(tuple(formula["unit"])))
    if u is None:
        return "not run"
    n = u["failed"].get(f"{formula['first']} {formula['second']} {formula['place']}", 0)
    if n:
        return f"misses {n}"
    if u["error_configs"] or u["unfinished"] or u["done"] < u["configs"]:
        return "unfinished"
    return "reads" if c["words"] else "-"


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
    pg = load(args.out, "pg")
    wrong = sorted(set(excluded_but_realised(formulas(), units) + excluded_but_realised(formulas(), pg)))
    if wrong:
        raise SystemExit("words realise formulas declared not writable, impossible or hidden: " + "; ".join(f"{n} {k}" for n, k in wrong))
    counts = collections.Counter()
    pg_counts = collections.Counter()
    with open(os.path.join(args.out, "grid.tsv"), "w") as f:
        f.write("formula\tstatus\twords\tfailures\tissue or group\tPanGloss reads what was generated\n")
        for formula in formulas():
            c = cell(formula, units, known)
            counts[c["status"]] += 1
            reads = pangloss(formula, pg, c)
            pg_counts[f"Machine {c['status']} / PanGloss {reads.split()[0]}"] += 1
            f.write(f"{formula['id']}\t{c['status']}\t{c['words']}\t{c['failures']}\t{c['group']}\t{reads}\n")
    lines = [f"cells {sum(counts.values())}"] + [f"  {k}: {v}" for k, v in sorted(counts.items())]
    planned = sum(len(configs(u)) for u in planned_units())
    total = lambda k: sum(u[k] for u in units.values())
    tested = sum(v for k, v in counts.items() if k == "passed" or k.startswith("failed"))
    lines.insert(1, f"  writable: {sum(counts.values()) - counts['not writable']}; of them tested (passed or failed): {tested}")
    lines.append(f"units run {len(units)} of {len(planned_units())}; grammars planned {planned}: ran {total('done')}, "
                 f"timed out {total('timeouts')}, killed the worker {total('crashed')}, never run in a started unit "
                 f"(its time cap) {total('never_run')}, in units not started "
                 f"{planned - sum(u['configs'] for u in units.values())}; ran with engine errors "
                 f"{total('error_configs') - total('crashed')}")
    lines.append(f"units with failures where the steps did not meet: {sum(1 for u in units.values() if u['failed'].get('no meeting'))}")
    lines.append(f"units with extra parses: {sum(1 for u in units.values() if u['extras'])}")
    lines.append("cells by Machine status and PanGloss:")
    lines += [f"  {k}: {v}" for k, v in sorted(pg_counts.items())]
    text = "\n".join(lines) + "\n"
    with open(os.path.join(args.out, "summary.txt"), "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
