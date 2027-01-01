"""groups.py --out DIR: sorts diagnosis.json by mechanism; writes cell-groups.json (read by report.py) and groups.md."""
import argparse
import collections
import json
import os

from diagnose import describe
from formulas import configs, formulas, grammar_kind
from report import VIEWS, load
from run import unit_name

HC = "PhonologicalRules/"

# key, title, where it goes wrong, mechanism, code at f444ec0d, known issue; the first matching predicate wins
GROUPS = [
    ("B691", "a rule rewrites a deleted segment", "generating",
     "A later rule's target range includes a segment an earlier rule or subrule deleted, and synthesis changes it. "
     "HermitCrab generates the wrong word here, so PanGloss is right not to read it.",
     HC + "FeatureSynthesisRewriteSubruleSpec.cs:30-37", "machine#691"),
    ("B742", "overlapping simultaneous narrow rewrite deletes an earlier match's output", "generating",
     "In a simultaneous 2->1 merge rule, a later overlapping match deletes the output segment inserted by an earlier "
     "match because NarrowSynthesisRewriteSubruleSpec skips already-deleted nodes but not newly inserted nodes.",
     HC + "NarrowSynthesisRewriteSubruleSpec.cs:44-53", "machine#742"),
    ("STRATUM", "compounding rule in a later stratum than the roots", "parsing",
     "Analysis looks for the non-head root only among the compounding rule's own stratum's entries, while synthesis "
     "compounds roots from an earlier stratum. FieldWorks writes this with the Strata parser parameter (HCLoader.cs:453).",
     "MorphologicalRules/AnalysisCompoundingRule.cs:69, Morpher.cs:541-550", "machine#738, filed from this grid"),
    ("INSERT2", "a two-sound insertion beside a deletion rule", "parsing",
     "Undoing the deletion puts an optional segment between the two inserted sounds, and unapplying the insertion marks "
     "two consecutive nodes, so one inserted sound stays required.",
     HC + "EpenthesisAnalysisRewriteRuleSpec.cs:43-52", "machine#739"),
    ("N663", "stem name of a compound non-head", "parsing and generating",
     "A compound non-head's stem names are checked against the whole word's features; generation makes the same check, "
     "so only the other engine shows it.", "RootAllomorph.cs CheckAllomorphConstraints, Morpher.cs IsWordValid (as the "
     "issue names them)", "machine#663, ruled a defect"),
    ("META-DEL", "metathesis with a deletion", "parsing",
     "Unapplying the swap edits one window in place, and with restored optional segments it is not the window synthesis swapped.",
     HC + "AnalysisMetathesisRule.cs:35, IterativePhonologicalPatternRule.cs:20-39", "machine#649"),
    ("META-CHG", "metathesis with a change", "parsing",
     "Unapplying the change leaves sounds that could match either side of the swap, and analysis undoes the swap on "
     "the wrong window (or one synthesis never swapped).",
     HC + "AnalysisMetathesisRule.cs:35, IterativePhonologicalPatternRule.cs:20-39", "machine#740"),
    ("META", "metathesis with a swap, insertion, expansion, or merge", "parsing",
     "Unapplying a swap tries one window and keeps only that result, so when underspecified or optional segments let "
     "several windows match it can undo the wrong one (or one that synthesis never swapped).",
     HC + "AnalysisMetathesisRule.cs:35, IterativePhonologicalPatternRule.cs:20-39",
     "same code as machine#649; the trigger without a deletion is not in that issue as far as checked"),
    ("SUBRULES", "several subrules of one rule", "parsing",
     "Each subrule is unapplied once, in listed order, so an environment or target that another subrule changed is "
     "still changed when it is checked.",
     HC + "AnalysisRewriteRule.cs:146", "machine#701 (mutual deletions); changes and one-way order are wider than it"),
    ("WINDOW-SIM", "two-segment change, simultaneous", "parsing",
     "Simultaneous synthesis changes overlapping windows, but analysis of a change unapplies one window at a time and "
     "skips past it. Control: aa>dd reads dd from aa and dddd from aaaa, not ddd from aaa.", HC + "AnalysisRewriteRule.cs:47, IterativePhonologicalPatternRule.cs:29", "machine#727"),
    ("WINDOW-IT", "two-segment change, left-to-right or right-to-left", "parsing",
     "When the output offers two overlapping places where the change could have applied, analysis commits to one and "
     "never tries the other. Control: aa>bb left-to-right reads bbb from baa, not from aab; right-to-left the reverse.", HC + "AnalysisRewriteRule.cs:47, IterativePhonologicalPatternRule.cs:29",
     "same code as machine#727, which names simultaneous rules only"),
    ("UNEXPLAINED", "not explained", "parsing", "No mechanism established. Two subrules of one simultaneous rule over one "
     "sound (@overlap [one rule]) look like machine#727 or machine#691 by shape; neither is confirmed.", "-", "unknown"),
]
EXTRA = {
    "B650": ("a swap rule skips a match after moving segments across morphs", "generating",
             "HermitCrab's error, so Machine passes these cells by reading its own wrong word and PanGloss, which makes "
             "the right one, does not read it: the swap leaves overlapping morph annotations and passes over its own "
             "later match. Filed from crosscheck.py: the last rule alone on the recorded intermediate shape gives "
             "another surface.", "not read from the code here; see the issue comment",
             "machine#650, confirmed: https://github.com/sillsdev/machine/issues/650#issuecomment-8026004209"),
    "K679": ("restoring deleted segments is capped", "parsing",
             "Analysis restores deleted segments only DeletionReapplications times; every failure here parses at 4.",
             HC + "AnalysisRewriteRule.cs:172-184", "machine#679"),
    "CRASH": ("iterative epenthesis loops or throws", "generating",
              "Synthesis of an insertion rule whose environment the inserted segment satisfies never stops, or throws.",
              HC + "EpenthesisSynthesisRewriteSubruleSpec.cs:86-92", "not checked against the issue list"),
}


def _trace_tokens(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "~" and i + 1 < len(s):
            out.append(s[i:i + 2])
            i += 2
        else:
            out.append(s[i])
            i += 1
    return out


def _subrule_writes_deleted(phon, steps):
    """True when a simultaneous width-2 multi-subrule rule's 2->2 subrule overwrites a node deleted by another subrule
    (e.g. CM_MM_one aaa -> ~a~bba, CM_DM_one aaa -> ~a~dd; machine#691)."""
    by_name = {p["name"]: p for p in phon if p["kind"] != "metathesis"}
    for name, tin, out in steps or ():
        p = by_name.get(name)
        if not p or p["dir"] != "M" or len(p["lhs"]) != 2 or len(p["subs"]) < 2:
            continue
        lhs = set(p["lhs"])
        chg_rhs = {c for rhs, _, _ in p["subs"] if len(rhs) == 2 for c in rhs if c not in lhs}
        has_short = any(len(rhs) < 2 for rhs, _, _ in p["subs"])
        if not (chg_rhs and has_short):
            continue
        in_del = collections.Counter(t for t in _trace_tokens(tin) if t.startswith("~"))
        toks = _trace_tokens(out)
        out_del = collections.Counter(t for t in toks if t.startswith("~"))
        if any(toks[i].startswith("~") and toks[i][1:] in chg_rhs and i + 1 < len(toks) and toks[i + 1] in chg_rhs
               and out_del[toks[i]] > in_del[toks[i]]
               for i in range(len(toks))):
            return True
    return False


def _narrow_deletes_inserted(phon, steps):
    """True when a simultaneous width-2 narrow/merge rule deletes an earlier match's newly inserted output segment
    (e.g. MM_MM_one aaa -> ~a~a~c~ad, MM_CM_one aaaa -> b~b~a~d~ad; machine#742)."""
    by_name = {p["name"]: p for p in phon if p["kind"] != "metathesis"}
    for name, tin, out in steps or ():
        p = by_name.get(name)
        if not p or p["dir"] != "M" or len(p["lhs"]) != 2:
            continue
        lhs = set(p["lhs"])
        narrow_rhs = {c for rhs, _, _ in p["subs"] if 0 < len(rhs) < len(p["lhs"]) for c in rhs if c not in lhs}
        if not narrow_rhs:
            continue
        in_del = collections.Counter(t for t in _trace_tokens(tin) if t.startswith("~"))
        out_del = collections.Counter(t for t in _trace_tokens(out) if t.startswith("~"))
        if any(out_del["~" + c] > in_del["~" + c] for c in narrow_rhs):
            return True
    return False


def _expand_hits_del_cap(phon, steps):
    """True when a 1->2 expansion rule applied more than 4 times (exceeding DeletionReapplications=4; machine#679)."""
    by_name = {p["name"]: p for p in phon if p["kind"] != "metathesis"}
    for name, tin, tout in steps or ():
        p = by_name.get(name)
        if not p or len(p["lhs"]) != 1 or not any(len(rhs) == 2 for rhs, _, _ in p["subs"]):
            continue
        if tout.count("~") - tin.count("~") > 4:
            return True
    return False


def classify(r):
    phon = r["config"]["phon"]
    steps = r.get("steps", ())
    meta = any(p["kind"] == "metathesis" for p in phon)
    subs = [s for p in phon for s in [p] if len(p.get("subs", ())) > 1]
    wide = [p for p in phon if p["kind"] != "metathesis" and len(p["lhs"]) == 2 and len(p["subs"][0][0]) == 2]
    if r.get("writes_deleted") or _subrule_writes_deleted(phon, steps):
        return "B691"
    if r["config"]["rule_first"] and any(s.startswith("cmp") for _, s in r["config"]["morph"]):
        return "STRATUM"
    two = any(p["kind"] != "metathesis" and not p["lhs"] and len(p["subs"][0][0]) == 2 for p in phon)
    if two and any(p["kind"] != "metathesis" and any(not x[0] for x in p["subs"]) for p in phon):
        return "INSERT2"
    if meta:
        deletes = any(not x[0] for p in phon if p["kind"] != "metathesis" for x in p["subs"])
        if deletes:
            return "META-DEL"
        changes = any(p["kind"] != "metathesis" and p["lhs"] and any(len(x[0]) == len(p["lhs"]) for x in p["subs"])
                      for p in phon)
        return "META-CHG" if changes else "META"
    if _narrow_deletes_inserted(phon, steps):
        return "B742"
    if subs:
        swapped = [v for label, v in r.get("changes", []) if "other order" in label]
        both_wide = all(len(p["lhs"]) == 2 and p["dir"] == "M" for p in subs)
        if both_wide and swapped != ["parses"]:
            if all(len(rhs) == len(p["lhs"]) for p in subs for rhs, _, _ in p["subs"]):
                return "WINDOW-SIM"
            if any(len(rhs) == len(p["lhs"]) for p in subs for rhs, _, _ in p["subs"]):
                return "SUBRULES"
            return "UNEXPLAINED"
        return "SUBRULES"
    if wide:
        return "WINDOW-SIM" if any(p["dir"] == "M" for p in wide) else "WINDOW-IT"
    if _expand_hits_del_cap(phon, steps):
        return "K679"
    return "UNEXPLAINED"


def cell_key(f):
    return unit_name(tuple(f["unit"])), f"{f['first']} {f['second']} {f['place']}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    args = p.parse_args()
    with open(os.path.join(args.out, "diagnosis.json")) as f:
        diagnosed = json.load(f)
    cells = {name: view_groups(args.out, name, kinds, diagnosed) for name, kinds in VIEWS.items()}
    with open(os.path.join(args.out, "cell-groups.json"), "w") as f:
        json.dump(cells, f)


def view_groups(out, name, kinds, diagnosed):
    """Files one view's failing cells and writes its groups file."""
    records = [r for r in diagnosed if grammar_kind(r["config"]) in kinds]
    units, pg = load(out, kinds=kinds), load(out, "pg", kinds)
    by_cell = {(r["unit"], r["key"]): r for r in records}
    unshrunk = 0
    cells, members, assigned = {}, collections.defaultdict(list), {}
    for f in formulas():
        if f["not_writable"]:
            continue
        unit, key = cell_key(f)
        u = units.get(unit)
        if not u or not u["failed"].get(key):
            continue
        if f["group"] == "stem":
            # only a compound puts a stem-named root beside another root; anything else is not explained
            group, record = ("N663" if f["second"] == "K" else "UNEXPLAINED"), None
        elif f["group"] in ("cooccur", "template", "feature", "truncate", "stratum", "spelling"):
            group, record = "UNEXPLAINED", None
        elif not u["hard"].get(key):
            group, record = "K679", None
        else:
            item, record = u["examples"][key + " !"][0], by_cell.get((unit, key))
            if not record or (record["word"], record["sig"]) != (item["word"], item["sig"]):
                # diagnose.py shrank another kind of grammar's word for this cell, so this one is filed as it stands
                cfg = configs(tuple(f["unit"]))[item["config"]]
                record = dict(item, config=cfg, grammar=describe(cfg), changes=[], pangloss="not asked for this word",
                              unit=unit, key=key)
                unshrunk += 1
            group = classify(record)
        cells[f["id"]] = "U unexplained" if group == "UNEXPLAINED" else group
        members[group].append((f["id"], record, pg.get(unit, {}).get("failed", {}).get(key, 0)))
        assigned[(unit, key)] = group
    with open(os.path.join(out, "crosscheck.json")) as f:
        wrong = {(r["unit"], r["key"]): r for r in json.load(f) if r["wrong_generation"]
                 and any(i["word"] == r["word"] for i in pg.get(r["unit"], {}).get("examples", {}).get(r["key"], []))}
    for f in formulas():
        if f["not_writable"] or cell_key(f) not in wrong:
            continue
        r, (unit, key) = wrong[cell_key(f)], cell_key(f)
        cells[f["id"]] = "B650"
        members["B650"].append((f["id"], None, pg[unit]["failed"][key]))
    lines = ["# Failure groups", "",
             "Machine f444ec0d. A cell is one formula; it is filed under the mechanism of its smallest failing word, so a "
             "cell can hide a second mechanism (machine#628, the expansion aa -> ddd, is inside the C C cells of the "
             "window groups). machine#650 is found only where the two engines disagree (B650). Not found by this grid: "
             "machine#630, where synthesis and analysis make the same mistake. Mechanisms come from reading the named code plus the changes listed with "
             "each smallest case; none was confirmed by patching Machine. PanGloss columns: the same words on the same "
             "grammars.", "",
             f"Counted here: {'every grammar without a two-sound insertion' if 'c2' in kinds else 'one-sound grammars only'}.", "",
             "| group | where | cells | PanGloss reads all | PanGloss misses some | known issue |", "|---|---|---|---|---|---|"]
    table = [(g[0], g[1], g[2], g[3], g[4], g[5]) for g in GROUPS] + [(k, *v) for k, v in EXTRA.items()]
    for key, title, where, _, _, issue in table:
        m = members.get(key, [])
        if key == "CRASH":
            continue
        reads = sum(not n for _, _, n in m)
        lines.append(f"| {key}: {title} | {where} | {len(m)} | {reads} | {len(m) - reads} | {issue} |")
    lines += ["", "In B691, B650, and B742 HermitCrab generates the wrong word, so a PanGloss miss there is the right answer."]
    for key, title, where, mechanism, code, issue in table:
        lines += ["", f"## {key}: {title}", "", f"- Goes wrong: {where}.", f"- Mechanism: {mechanism}",
                  f"- Code: {code}", f"- Issue: {issue}"]
        if key == "CRASH":
            bad = {n: u for n, u in units.items() if u["error_configs"]}
            lines.append("- Units with errors: " + "; ".join(
                f"{n} ({u['error_configs']} grammars, e.g. {u['errors'][0][1][0]})" for n, u in sorted(bad.items())))
            lines.append("- Probe (roots ab, ba, b; rule 0 -> a), outside the grid: left-to-right loops with no "
                         "environment, _#, _b, a_, _a; right-to-left loops with #_, a_, _a and throws ArgumentException "
                         "with none, NullReferenceException with b_. Simultaneous always works. The grid uses only "
                         "environments that work, so these are not cells. The exceptions are the engine's, not this tool's: "
                         "Morpher.ParseWord throws them too. Smallest, right to left, 0 -> a: no environment on root b "
                         "gives InfiniteLoopException, b_ on root bb gives NullReferenceException; with no environment on "
                         "roots ab, ba, aa one grammar can throw InfiniteLoopException, ArgumentException (start offset "
                         "greater than end offset) or NullReferenceException from run to run.")
            continue
        m = members.get(key, [])
        if key == "UNEXPLAINED":
            loose = {r["grammar"] + " | " + r["word"]: r for r in records if r["key"] == "no meeting" and classify(r) == key}
            lines += [f"- Not in a cell: `{r['grammar']}`, word `{r['word']}`, sig `{r['sig']}`, PanGloss {r['pangloss']}."
                      for r in loose.values()]
        if not m:
            lines.append("- No cells.")
            continue
        if key == "N663":
            item = min((i for u in units.values() if u["unit"][4] == "stem" for k, v in u["examples"].items() for i in v),
                       key=lambda i: (len(i["word"]), i["word"], i["sig"]))
            lines.append(f"- Smallest case: word `{item['word']}` read as `{item['sig']}` (a stem-named root's second form is "
                         f"the root + c; M0 assigns the region): PanGloss reads it, Machine does not.")
        if key == "B650":
            r = min(wrong.values(), key=lambda r: (len(r["shape"]), r["unit"]))
            lines.append(f"- Smallest case: unit {r['unit']}: the last rule gets `{r['shape']}` and records "
                         f"`{r['recorded']}`; alone on the root `{r['shape']}` it gives `{', '.join(r['alone'])}`.")
        records_here = [r for _, r, _ in m if r]
        if records_here:
            r = min(records_here, key=lambda r: (len(r["config"]["phon"]) + len(r["config"]["morph"]), len(r["grammar"]), len(r["word"])))
            lines.append(f"- Smallest case: `{r['grammar']}`, root(s) from `{r['sig']}`, word `{r['word']}`; rule trace "
                         + ", ".join(f"{n}: {a}>{b}" for n, a, b in r["steps"]) + " (~ marks a deleted segment).")
            if r["changes"]:
                lines.append("- With one thing changed: " + "; ".join(f"{a}: {b}" for a, b in r["changes"]) + ".")
            lines.append(f"- PanGloss on this case: {r['pangloss']}.")
        lines.append("- Cells (PanGloss misses in brackets): "
                     + ", ".join(i + (f" [{n}]" if n else "") for i, _, n in m))
    nomeet = collections.Counter(classify(r) for r in records if r["key"] == "no meeting")
    lines += ["", "## Failures outside any cell", "",
              "Words that failed although the unit's two steps did not meet in them (`no meeting`) are in no cell. "
              "Their smallest cases, one per unit, by the same rules: "
              + ", ".join(f"{k} {v}" for k, v in nomeet.most_common()) + "."]
    pg_only = []
    for f in formulas():
        if f["not_writable"]:
            continue
        unit, key = cell_key(f)
        n = pg.get(unit, {}).get("failed", {}).get(key, 0)
        if n and not units.get(unit, {}).get("failed", {}).get(key) and (unit, key) not in wrong:
            pg_only.append(f"{f['id']} [{n}]")
    lines += ["", "## Cells Machine passes and PanGloss misses", "", ", ".join(pg_only) or "None.", "",
              "Read by hand from one case each: K- K- is this harness: it allows Machine three stems, and `pangloss batch` has no such "
              "option. A- SR is an order difference: PanGloss reads root b then M1, Machine M1 then root b, after the swap "
              "moved the prefix. ML R- @overlap and MR R- @overlap are two PanGloss-only misses not yet diagnosed by hand."]
    with open(os.path.join(out, "groups.md" if name == "without_j" else "groups-one-sound.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(name, {k: len(v) for k, v in members.items()}, "pg-only", len(pg_only), "no-meeting", dict(nomeet),
          "unshrunk", unshrunk)
    return cells


if __name__ == "__main__":
    main()
