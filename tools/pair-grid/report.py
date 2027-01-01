"""report.py --out DIR: grid.tsv (one row per formula) and summary.txt from the unit files run.py wrote. A cell has three
results: without two-sound insertion (J is won't fix), with one-sound grammars only, and the J grammars alone."""
import argparse
import collections
import json
import os

from formulas import KINDS, configs, formulas, grammar_kind, units as planned_units
from run import unit_name


# the grammars each result counts (formulas.grammar_kind)
VIEWS = {"without_j": ("one", "c2"), "one_sound": ("one",)}


# groups assigned from the grammar's shape, with no control run for the cell
SHAPE_ONLY = ("STRATUM", "INSERT2", "META", "META-DEL", "META-CHG", "SUBRULES", "WINDOW-SIM", "WINDOW-IT")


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
                   and (units[n].get("realised", {}).get(k) or units[n]["failed"].get(k))})


def merge(u, kinds):
    """One unit file's counts over the chosen kinds of grammar, with the smallest examples of them."""
    parts = [u[k] for k in kinds]
    out = dict(unit=u["unit"], seconds=u["seconds"], has_c2=bool(u.get("c2", {}).get("configs")))
    for field, value in parts[0].items():
        values = [p[field] for p in parts]
        if isinstance(value, int):
            out[field] = sum(values)
        elif field == "errors":
            out[field] = sum(values, [])
        elif field == "extras":
            out[field] = next((v for v in values if v), {})
            if out[field] and "n" in out[field]:
                out[field] = dict(out[field], n=sum(v.get("n", 0) for v in values))
        elif field == "examples":
            cfgs = configs(tuple(u["unit"]))

            def size(i):
                cfg = cfgs[i["config"]]
                return len(cfg["phon"]) + len(cfg["morph"]), len(i["word"]) + len(i["sig"]), i["config"]
            out[field] = {k: sorted(sum((v.get(k, []) for v in values), []), key=size)[:3] for k in set().union(*values)}
        else:
            out[field] = {k: sum(v.get(k, 0) for v in values) for k in set().union(*values)}
    return out


def load(out, sub="units", kinds=KINDS):
    """The unit files of this formula list, counted over the chosen kinds of grammar; others in the folder (a later
    branch's) are left alone."""
    units = {}
    planned = {unit_name(u) + ".json" for u in planned_units()}
    for name in os.listdir(os.path.join(out, sub)) if os.path.isdir(os.path.join(out, sub)) else []:
        if name in planned:
            with open(os.path.join(out, sub, name)) as f:
                units[name[:-5]] = merge(json.load(f), kinds)
    return units


def cell(formula, units, known, everything=None):
    """units count one view's grammars, everything all of them."""
    if formula["not_writable"]:
        return dict(status="not writable", words=0, failures=0, group=formula["not_writable"])
    u = units.get(unit_name(tuple(formula["unit"])))
    if u is not None and not u.get("configs", 1):  # no grammar of this view has the step, proof or no proof
        if u.get("has_c2"):
            return dict(status="only with a two-sound change", words=0, failures=0, group="only grammars with a two-sound change have this step")
        return dict(status="won't fix", words=0, failures=0, group="only grammars with a two-sound insertion have this step")
    if formula.get("verdict"):
        status, reason = formula["verdict"]
        return dict(status=status, words=0, failures=0, group=reason)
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
    elif u["timeouts"] or u["error_configs"] or u.get("unanswered") or u.get("empty_gen") or u["done"] < u["configs"]:
        # a grammar that crashed, timed out, generated nothing, or never ran may hold the failing word, so this is never a pass
        status = "crashed or not run"
        group = (f"{u['done']}/{u['configs']} grammars ran; {u['timeouts']} timed out, {u['crashed']} killed the worker, "
                 f"{u['never_run']} never run; {u['error_configs']} with engine errors, {u.get('unanswered', 0)} with a word "
                 f"PanGloss did not finish, {u.get('empty_gen', 0)} generated no words")
    elif words:
        status, group = "passed", ""
    elif everything and everything.get(unit_name(tuple(formula["unit"])), {}).get("realised", {}).get(key):
        status, group = "only with a two-sound change", "width-2 change: on hold, not part of this result"
    else:
        status, group = "not exercised", ""
    return dict(status=status, words=words, failures=failures, group=group)


def j_result(formula, units):
    """What the two-sound insertion grammars of a cell did (won't fix)."""
    if formula["not_writable"] or "J" not in (formula["first"], formula["second"]):
        return "-"
    if formula.get("verdict"):
        return formula["verdict"][0]
    u = units.get(unit_name(tuple(formula["unit"])))
    if u is None:
        return "not run"
    c = cell(formula, units, {})
    if c["failures"]:
        return f"failed {c['failures']} of {c['words']}"
    return f"{c['status']} {c['words']}" if c["words"] else c["status"]


def pangloss(formula, pg, c):
    """reads / misses N / - (nothing generated, or the cell is not writable)."""
    if formula["not_writable"] or formula.get("verdict") or c["status"] == "won't fix":
        return "-"
    u = pg.get(unit_name(tuple(formula["unit"])))
    if u is None:
        return "not run"
    n = u["failed"].get(f"{formula['first']} {formula['second']} {formula['place']}", 0)
    if n:
        return f"misses {n}"
    if u["error_configs"] or u["unfinished"] or u.get("empty_gen") or u["done"] < u["configs"]:
        return "unfinished"
    return "reads" if c["words"] else "-"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    args = p.parse_args()
    units, pg = load(args.out), load(args.out, "pg")
    known = {}
    path = os.path.join(args.out, "cell-groups.json")
    if os.path.exists(path):
        with open(path) as f:
            known = json.load(f)
    wrong = sorted(set(excluded_but_realised(formulas(), units) + excluded_but_realised(formulas(), pg)))
    if wrong:
        raise SystemExit("words realise formulas declared not writable, impossible or hidden: " + "; ".join(f"{n} {k}" for n, k in wrong))
    views = {name: (load(args.out, kinds=kinds), load(args.out, "pg", kinds)) for name, kinds in VIEWS.items()}
    j_units = load(args.out, kinds=("j",))
    counts = {name: collections.Counter() for name in VIEWS}
    pg_counts = {name: collections.Counter() for name in VIEWS}
    j_counts = collections.Counter()
    head = ["formula", "status (without J)", "words (without J)", "failures (without J)", "issue or group (without J)",
            "PanGloss reads what was generated", "status (one-sound only)", "words (one-sound only)",
            "failures (one-sound only)", "issue or group (one-sound only)", "PanGloss", "two-sound insertion (won't fix)"]
    with open(os.path.join(args.out, "grid.tsv"), "w") as f:
        f.write("\t".join(head) + "\n")
        for formula in formulas():
            row = [formula["id"]]
            for name, (view, view_pg) in views.items():
                c = cell(formula, view, known.get(name, {}), units)
                counts[name][c["status"]] += 1
                reads = pangloss(formula, view_pg, c)
                pg_counts[name][f"Machine {c['status']} / PanGloss {reads.split()[0]}"] += 1
                row += [c["status"], c["words"], c["failures"], c["group"], reads]
            row.append(j_result(formula, j_units))
            j_counts[row[-1].split()[0]] += 1
            f.write("\t".join(map(str, row)) + "\n")
    lines = []
    for name, title in (("without_j", "WITHOUT two-sound insertion"), ("one_sound", "ONE-SOUND grammars only (no J, no width-2 change)")):
        c = counts[name]
        writable = sum(c.values()) - c["not writable"]
        tested = sum(v for k, v in c.items() if k == "passed" or k.startswith("failed"))
        lines += [title, f"cells {sum(c.values())}", f"  writable: {writable}; of them tested (passed or failed): {tested}"]
        lines += [f"  {k}: {v}" for k, v in sorted(c.items())]
        lines.append("  cells by Machine status and PanGloss:")
        lines += [f"    {k}: {v}" for k, v in sorted(pg_counts[name].items())]
    lines.append("two-sound insertion cells (won't fix), first word of the result: "
                 + ", ".join(f"{k} {v}" for k, v in sorted(j_counts.items()) if k != "-"))
    planned = [grammar_kind(cfg) for u in planned_units() for cfg in configs(u)]
    total = lambda k: sum(u[k] for u in units.values())
    lines.append(f"units run {len(units)} of {len(planned_units())}; grammars planned {len(planned)} ("
                 + ", ".join(f"{k} {planned.count(k)}" for k in KINDS) + f"): ran {total('done')}, "
                 f"timed out {total('timeouts')}, killed the worker {total('crashed')}, never run in a started unit "
                 f"(its time cap) {total('never_run')}, in units not started {len(planned) - total('configs')}; "
                 f"ran with engine errors {total('error_configs') - total('crashed')}")
    lines.append(f"units with failures where the steps did not meet: {sum(1 for u in units.values() if u['failed'].get('no meeting'))}")
    lines.append(f"units with extra parses: {sum(1 for u in units.values() if u['extras'])}")
    text = "\n".join(lines) + "\n"
    with open(os.path.join(args.out, "summary.txt"), "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
