"""The spelling/writing units (W). Compares Machine and PanGloss directly on the same real grammar across three modes:
- accent: precomposed diacritic segments (á, é, ú, ñ) alongside base ASCII (a, e, u, n), also probing NFD-decomposed
  input spellings for cross-engine normalization agreement;
- digraph: two-letter segments (au, ch) alongside single-letter segments (a, u, c, h, n, ú, d), including the
  au + a + ú (naú / aú) shape;
- featureless: two distinct featureless segments (q, g) with no FeatureValue elements alongside featured segments.

Unlike condition units (N/O/T/F/U/L), real and bare have different alphabets/spellings, so spelling.py parses only
real generated words (plus NFD variants in accent mode) on the real grammar with both engines: verifying generation
is non-empty, parse-back of every generated reading, and Machine vs PanGloss agreement."""
import json
import os
import tempfile
import unicodedata

from formulas import KINDS, configs, grammar_kind
from pg import pangloss_parse
from raw import Raw, engine_id
from run import GRAMMAR_SECONDS, UNIT_SECONDS, unit_name
from steps import STEPS, grammar_xml


def is_homographic_rule(cfg):
    """True when P1 can rewrite between segments that Machine's Tracer.Tokens renders identically
    (featureless segments match the first SegmentDefinition in GetMatchingStrReps)."""
    sp = cfg.get("spelling") or {}
    if sp.get("mode") != "featureless":
        return False
    segs = sp.get("segments") or ()
    if not segs:
        return False
    homographic = {rep for _, rep, fv in segs if not fv} | {segs[0][1]}
    return any(
        r["name"] == "P1" and r["kind"] == "rewrite" and r["lhs"]
        and any(len(rhs) == len(r["lhs"]) and all(a == b or {a, b} <= homographic for a, b in zip(r["lhs"], rhs))
                for rhs, _, _ in r["subs"])
        for r in cfg.get("phon", ())
    )


def rule_applied(reading, is_meta=False, allow_same=False):
    return any(s["rule"] == "P1" and (is_meta or allow_same or s["in"] != s["out"]) for s in reading["steps"])


def places(sig, cfg, unit, applied):
    """The formula place a reading realises: accent, digraph, or featureless once the second step acted
    (applied: for a rule step, its rule changed this word)."""
    second = unit[2]
    ids = sig.split("+")
    roots = [i[2:] for i in ids if i.startswith("r.")]
    if second == "K":
        if len(roots) < 2:
            return []
    elif STEPS[second]["kind"] == "morph":
        if "M1" not in ids:
            return []
    elif not applied:
        return []
    return [cfg["spelling"]["mode"]]


def nfd_variants(words):
    """Return sorted NFD-decomposed forms that differ from their NFC surface form."""
    return sorted({nfd for w in words if (nfd := unicodedata.normalize("NFD", w)) != w})


def ask_engines(worker, cfg, binary, tmp):
    """Every engine answer for one spelling grammar; None when the worker or the parse ran out of time."""
    real = os.path.join(tmp, "real.xml")
    with open(real, "w", encoding="utf-8") as f:
        f.write(grammar_xml(cfg))
    made = worker.ask(real, GRAMMAR_SECONDS, generate_only=True)
    if made is None:
        return None
    words = sorted({g["surface"] for g in made["gen"]})
    nfd_words = nfd_variants(words) if cfg["spelling"]["mode"] == "accent" else []
    all_words = sorted(set(words) | set(nfd_words))
    machine = worker.ask(f"P\t{real}\t{' '.join(all_words)}", GRAMMAR_SECONDS) if all_words else {"parse": {"1": {}}, "errors": []}
    if machine is None:
        return None
    other = pangloss_parse(binary, real, all_words, os.path.join(tmp, "pg")) if all_words else {}
    if not isinstance(other, str):
        other = {w: None if v is None else sorted(v) for w, v in other.items()}
    return dict(made=made, words=words, nfd_words=nfd_words, machine=machine, other=other)


def run_unit(unit, worker, out, binary, replay=False):
    path = os.path.join(out, "units", unit_name(unit) + ".json")
    if os.path.exists(path):
        return
    cfgs = configs(unit)
    raw = Raw(os.path.join(out, "raw", "spelling"), unit_name(unit),
              engine_id(getattr(worker, "dll", None), binary), replay)
    spent = 0.0
    kinds = {k: dict(
        totals=dict(realised={}, failed={}, examples={}, pg_failed={}, pg_examples={}),
        errors=[], pg_errors=[], configs=0, done=0, timeouts=0, crashed=0,
        unfinished=0, unanswered=0, empty_gen=0,
        nfd=dict(both_read=0, both_reject=0, machine_only=0, pangloss_only=0, unfinished=0),
    ) for k in KINDS}
    for cfg in cfgs:
        kinds[grammar_kind(cfg)]["configs"] += 1

    def count(table, sig, cfg, applied, item=None):
        totals = kinds[grammar_kind(cfg)]["totals"]
        for place in places(sig, cfg, unit, applied):
            key = f"W {unit[2]} {place}"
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
            failures = made["errors"] + machine["errors"]
            if failures:
                b["errors"].append([index, failures[:3]])
            if "worker died" in failures:
                b["crashed"] += 1
                continue
            b["done"] += 1
            if not made["gen"]:
                b["empty_gen"] += 1
            if isinstance(other, str):
                b["pg_errors"].append([index, [other]])
                continue
            own = {(g["surface"], g["sig"]) for g in made["gen"]}
            is_meta = STEPS[unit[2]]["kind"] == "metathesis"
            allow_same = is_homographic_rule(cfg)
            ruled = {(g["surface"], g["sig"]) for g in made["gen"]
                     if rule_applied(g, is_meta=is_meta, allow_same=allow_same)}
            parsed, open_words = machine["parse"].get("1", {}), 0
            for word in value["words"]:
                if word not in parsed:  # the parse threw or the grammar did not load: an error above, not a miss
                    continue
                mine, theirs = set(parsed[word]), other.get(word)
                open_words += theirs is None
                theirs_set = set(theirs or ())
                for sig in mine | theirs_set | {s for w, s in own if w == word}:
                    applied = (word, sig) in ruled
                    count("realised", sig, cfg, applied)
                    item = dict(config=index, word=word, sig=sig, generated=(word, sig) in own,
                                machine=sig in mine, pangloss=sig in theirs_set)
                    if sig not in mine:
                        count("failed", sig, cfg, applied, item)
                    if theirs is not None and sig not in theirs_set:
                        count("pg_failed", sig, cfg, applied, item)
            for nfd_word in value.get("nfd_words", ()):
                if nfd_word not in parsed:
                    continue
                nfc_word = unicodedata.normalize("NFC", nfd_word)
                mine, theirs = set(parsed[nfd_word]), other.get(nfd_word)
                if theirs is None:
                    b["nfd"]["unfinished"] += 1
                    open_words += 1
                    continue
                theirs_set = set(theirs)
                if not mine and not theirs_set:
                    b["nfd"]["both_reject"] += 1
                elif mine and mine == theirs_set:
                    b["nfd"]["both_read"] += 1
                else:
                    if mine - theirs_set:
                        b["nfd"]["machine_only"] += 1
                    if theirs_set - mine:
                        b["nfd"]["pangloss_only"] += 1
                    for sig in mine ^ theirs_set:
                        applied = (nfc_word, sig) in ruled
                        item = dict(config=index, word=nfd_word, nfc=nfc_word, sig=sig, nfd=True,
                                    generated=(nfc_word, sig) in own, machine=sig in mine, pangloss=sig in theirs_set)
                        if sig not in mine:
                            count("failed", sig, cfg, applied, item)
                        if sig not in theirs_set:
                            count("pg_failed", sig, cfg, applied, item)
            b["unfinished"] += open_words
            b["unanswered"] += bool(open_words)
    machine_side, pg_side = {}, {}
    for name, b in kinds.items():
        totals = b["totals"]
        err_indices = {e[0] for e in b["errors"]} | {e[0] for e in b["pg_errors"]}
        common = dict(configs=b["configs"], done=b["done"], error_configs=len(err_indices),
                      empty_gen=b["empty_gen"], nfd=b["nfd"])
        pg_side[name] = dict(common, errors=b["pg_errors"][:5] + b["errors"][:5],
                             unfinished=b["unfinished"], failed=totals["pg_failed"], examples=totals["pg_examples"])
        machine_side[name] = dict(common, errors=b["errors"][:5] + b["pg_errors"][:5],
                                  timeouts=b["timeouts"], crashed=b["crashed"], unanswered=b["unanswered"],
                                  never_run=b["configs"] - b["done"] - b["timeouts"] - b["crashed"],
                                  realised=totals["realised"], failed=totals["failed"], hard=totals["failed"], extras={},
                                  examples=totals["examples"])
    for file, side in ((os.path.join(out, "pg", unit_name(unit) + ".json"), pg_side), (path, machine_side)):
        tmp = file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dict(side, unit=unit, seconds=round(spent, 1)), f)
        os.replace(tmp, file)
