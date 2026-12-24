"""Shrinks the smallest failing word of every failing (unit, place) to the steps it needs, and asks what changes it.
usage: diagnose.py --out DIR --worker PairGrid.dll --pangloss BIN [--jobs 4] -> DIR/diagnosis.json"""
import argparse
import concurrent.futures
import copy
import json
import os
import queue
import re
import tempfile

from formulas import configs
from pg import pangloss_parse
from report import load
from run import Worker, run_config


def describe(cfg):
    out = []
    for r in cfg["phon"]:
        if r["kind"] == "metathesis":
            out.append(f"{r['name']}:{r['dir']} swap {''.join(r['pair'])}")
        else:
            out.append(f"{r['name']}:{r['dir']} " + " | ".join(
                f"{''.join(r['lhs']) or '0'}>{''.join(x) or '0'}/{l or ''}_{rt or ''}" for x, l, rt in r["subs"]))
    out += [f"{n} {s}" for n, s in cfg["morph"]]
    return "; ".join(out) + (" (rule first: affix in a later stratum)" if cfg["rule_first"] else "")


def roots_of(sig):
    return [p[2:] for p in sig.split("+") if p.startswith("r.")]


class Probe:
    def __init__(self, worker, tmp):
        self.worker, self.tmp = worker, tmp

    def missed(self, cfg, word, sig):
        """True: generated and not parsed at DelReapps 1 and 4; False: parsed or not generated."""
        r = run_config(self.worker, cfg, self.tmp, 60)
        if r is None or not any(g["surface"] == word and g["sig"] == sig for g in r["gen"]):
            return False, r
        got = r["parse"]["4"].get(word, r["parse"]["1"].get(word, []))
        return sig not in got, r


def shrink(probe, cfg, word, sig):
    small = dict(cfg, roots=sorted(set(roots_of(sig))) or cfg["roots"])
    if not probe.missed(small, word, sig)[0]:
        small = cfg
    changed = True
    while changed:
        changed = False
        for field in ("phon", "morph"):
            for i in range(len(small[field])):
                trial = dict(small, **{field: small[field][:i] + small[field][i + 1:]})
                if len(trial["phon"]) + len(trial["morph"]) and probe.missed(trial, word, sig)[0]:
                    small, changed = trial, True
                    break
            if changed:
                break
    return small


def variations(cfg):
    """(label, config) with one thing changed, to see whether the failure depends on it."""
    for i, r in enumerate(cfg["phon"]):
        if r["dir"] == "M":
            for d in "LR":
                t = copy.deepcopy(cfg)
                t["phon"][i]["dir"] = d
                yield f"{r['name']} {d} instead of simultaneous", t
    for i, r in enumerate(cfg["phon"]):
        if len(r.get("subs", ())) > 1:
            t = copy.deepcopy(cfg)
            t["phon"][i]["subs"].reverse()
            yield f"{r['name']} subrules in the other order", t
    if cfg["rule_first"]:
        yield "same stratum", dict(cfg, rule_first=False)


def diagnose(probe, cfg, word, sig, pangloss):
    """The smallest grammar of one failing word, what its trace shows, and what changes it."""
    small = shrink(probe, cfg, word, sig)
    missed, r = probe.missed(small, word, sig)
    rec = dict(word=word, sig=sig, grammar=describe(small), config=small, confirmed=missed)
    if not missed:
        return rec
    reading = next(g for g in r["gen"] if g["surface"] == word and g["sig"] == sig)
    rec["steps"] = [[s["rule"], "".join(s["in"]), "".join(s["out"])] for s in reading["steps"]]
    rec["parsed"] = r["parse"]["1"].get(word, [])
    # a rule that rewrites a deleted node is wrong in synthesis (machine#691)
    rec["writes_deleted"] = any(len(s["in"]) == len(s["out"]) and any(
        a.startswith("~") and a != b for a, b in zip(s["in"], s["out"])) for s in reading["steps"])
    rec["changes"] = []
    for label, t in variations(small):
        rr = run_config(probe.worker, t, probe.tmp, 60)
        if rr is None:
            continue
        same_word = any(g["surface"] == word and g["sig"] == sig for g in rr["gen"])
        still = same_word and sig not in rr["parse"]["4"].get(word, rr["parse"]["1"].get(word, []))
        rec["changes"].append([label, "still fails" if still else "parses" if same_word else "not generated"])
    run_config(probe.worker, small, probe.tmp, 60)  # leaves small's XML in probe.tmp
    got = pangloss_parse(pangloss, probe.tmp, [word], probe.tmp)
    rec["pangloss"] = got if isinstance(got, str) else "reads" if sig in (got.get(word) or ()) else "misses"
    return rec


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--worker", required=True)
    p.add_argument("--pangloss", required=True)
    p.add_argument("--unit", default="", help="redo only these units; the other records of diagnosis.json are kept")
    p.add_argument("--jobs", type=int, default=4)
    args = p.parse_args()
    out = []
    if args.unit:
        with open(os.path.join(args.out, "diagnosis.json")) as f:
            out = [r for r in json.load(f) if not re.search(args.unit, r["unit"])]
    cases, todo = [], {}
    for name, u in sorted(load(args.out).items()):
        if args.unit and not re.search(args.unit, name) or name.endswith("_stem"):  # stem units: groups.py
            continue
        for key, items in u["examples"].items():
            if not key.endswith(" !"):
                continue
            item = items[0]
            memo = (name, item["config"], item["word"], item["sig"])
            cases.append((name, key[:-2], memo))
            todo[memo] = tuple(u["unit"])
    tmpdir = tempfile.mkdtemp()
    probes = queue.Queue()
    for n in range(args.jobs):
        probes.put(Probe(Worker(args.worker), os.path.join(tmpdir, f"d{n}.xml")))

    def one(memo):
        probe = probes.get()
        try:
            return diagnose(probe, configs(todo[memo])[memo[1]], memo[2], memo[3], args.pangloss)
        finally:
            probes.put(probe)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        seen = dict(zip(todo, pool.map(one, todo)))
    while not probes.empty():
        probes.get().worker.close()
    out += [dict(seen[memo], unit=name, key=key) for name, key, memo in cases]
    with open(os.path.join(args.out, "diagnosis.json"), "w") as f:
        json.dump(out, f)
    print(len(out), "diagnosed;", sum(not r["confirmed"] for r in out), "not confirmed")


if __name__ == "__main__":
    main()
