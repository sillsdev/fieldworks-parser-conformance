"""The ad hoc co-occurrence units. Generation and parsing share HermitCrab's co-occurrence check, so parsing back
cannot see it wrong. Here the words to try are also every word the same forms make with the co-occurrence rules
removed, and both engines parse each on the real grammar: a reading one gives and the other does not is a failure of
the one without it."""
import json
import os
import tempfile

from formulas import KINDS, configs, grammar_kind
from pg import pangloss_parse
from raw import Raw, engine_id
from run import GRAMMAR_SECONDS, UNIT_SECONDS, unit_name
from steps import STEPS, grammar_xml


def rule_applied(reading):
    return any(s["rule"] == "P1" and s["in"] != s["out"] for s in reading["steps"])


def id_to_morph(cfg):
    """Map XML entry/allomorph/rule/subrule IDs to the MorphemeIds written in a reading signature."""
    mapping = {}
    for r in cfg["roots"]:
        mapping[f"e_{r}"] = f"r.{r}"
        mapping[f"a_{r}"] = f"r.{r}"
    for name, _ in cfg["morph"]:
        mapping[name] = name
        mapping[f"{name}s"] = name
    return mapping


def places(sig, cfg, unit, applied):
    """The formula places a reading realises: each rule's level:adjacency once both co-occurring morphemes and the
    second step are in the word (applied: for a rule step, its rule changed this word)."""
    second = unit[2]
    ids = sig.split("+")
    id_set = set(ids)
    roots = [i[2:] for i in ids if i.startswith("r.")]
    if second == "K":
        if len(roots) < 2:
            return []
    elif STEPS[second]["kind"] == "morph":
        if "M1" not in id_set:
            return []
    elif not applied:
        return []
    mapping = id_to_morph(cfg)
    found = set()
    for rule in cfg.get("cooccur", ()):
        primary = mapping.get(rule["primary"])
        others = {mapping.get(o) for o in rule["others"]}
        if primary in id_set and (others & id_set):
            found.add(f"{rule['level']}:{rule['adj']}")
    return sorted(found)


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
    raw = Raw(os.path.join(out, "raw", "cooccur"), unit_name(unit),
              engine_id(getattr(worker, "dll", None), binary), replay)
    spent = 0.0
    kinds = {k: dict(totals=dict(realised={}, failed={}, examples={}, pg_failed={}, pg_examples={}), errors=[],
                     pg_errors=[], configs=0, done=0, timeouts=0, crashed=0, unfinished=0, unanswered=0) for k in KINDS}
    for cfg in cfgs:
        kinds[grammar_kind(cfg)]["configs"] += 1

    def count(table, sig, cfg, applied, item=None):
        totals = kinds[grammar_kind(cfg)]["totals"]
        for place in places(sig, cfg, unit, applied):
            key = f"O {unit[2]} {place}"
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
            b = kinds[grammar_kind(cfg)]
            if value is None:
                b["timeouts"] += 1
                continue
            made, machine, other = value["made"], value["machine"], value["other"]
            failures = made["errors"] + value["spelled"]["errors"] + machine["errors"]
            if failures:
                b["errors"].append([index, failures[:3]])
            if "worker died" in failures:
                b["crashed"] += 1
                continue
            b["done"] += 1
            if isinstance(other, str):
                b["pg_errors"].append([index, [other]])
                continue
            own = {(g["surface"], g["sig"]) for g in made["gen"]}
            bare_own = {(g["surface"], g["sig"]) for g in value["spelled"]["gen"]}
            ruled = {(g["surface"], g["sig"]) for g in made["gen"] + value["spelled"]["gen"] if rule_applied(g)}
            parsed, open_words = machine["parse"].get("1", {}), 0
            for word in value["words"]:
                if word not in parsed:  # the parse threw or the grammar did not load: an error above, not a miss
                    continue
                mine, theirs = set(parsed[word]), other.get(word)
                open_words += theirs is None
                theirs_set = set(theirs or ())
                for sig in mine | theirs_set | {s for w, s in own | bare_own if w == word}:
                    applied = (word, sig) in ruled
                    count("realised", sig, cfg, applied)
                    if sig not in mine and sig not in theirs_set and (word, sig) not in own:
                        continue  # both engines agreed to block a bare-only reading
                    item = dict(config=index, word=word, sig=sig, generated=(word, sig) in own,
                                bare=(word, sig) in bare_own, machine=sig in mine, pangloss=sig in theirs_set)
                    if sig not in mine:
                        count("failed", sig, cfg, applied, item)
                    if theirs is not None and sig not in theirs_set:
                        count("pg_failed", sig, cfg, applied, item)
            b["unfinished"] += open_words
            b["unanswered"] += bool(open_words)
    machine_side, pg_side = {}, {}
    for name, b in kinds.items():
        totals, found = b["totals"], b["errors"] + b["pg_errors"]
        common = dict(configs=b["configs"], done=b["done"], error_configs=len(found), errors=found[:5])
        pg_side[name] = dict(common, unfinished=b["unfinished"], failed=totals["pg_failed"], examples=totals["pg_examples"])
        machine_side[name] = dict(common, timeouts=b["timeouts"], crashed=b["crashed"], unanswered=b["unanswered"],
                                  never_run=b["configs"] - b["done"] - b["timeouts"] - b["crashed"],
                                  realised=totals["realised"], failed=totals["failed"], hard=totals["failed"], extras={},
                                  examples=totals["examples"])
    for file, side in ((os.path.join(out, "pg", unit_name(unit) + ".json"), pg_side), (path, machine_side)):
        with open(file, "w") as f:
            json.dump(dict(side, unit=unit, seconds=round(spent, 1)), f)
