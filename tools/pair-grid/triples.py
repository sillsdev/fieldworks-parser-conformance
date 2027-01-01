"""Stage 3 (fpc#295): triples of grammar steps, starting from pairs that fail.

Reuses steps.grammar_xml without modifying formulas.py (keeping all 782 Stage 1/2 units,
3,123 formulas, and 27,127 grammars byte-identical).

Usage:
  # Built-in FAILING_SEEDS, PanGloss-only preflight:
  triples.py --pangloss BIN --out DIR --pg-only [--jobs 4] [--filter REGEX]

  # Built-in FAILING_SEEDS, both engines:
  triples.py --worker PairGrid.dll --pangloss BIN --out DIR [--jobs 4] [--filter REGEX]

  # Dynamically seed from failing pairs in a saved Stage 1/2 run directory:
  triples.py --from-run RUN_DIR --worker PairGrid.dll --pangloss BIN --out DIR [--max-seeds 20]
"""
import argparse
import collections
import concurrent.futures
import json
import os
import queue
import re
import subprocess
import tempfile
import time

from formulas import configs, rewrite, swap
from pg import pangloss_parse
from run import GRAMMAR_SECONDS, Worker, unit_name
from steps import grammar_xml

# ---------------------------------------------------------------------------
# Built-in representative failing 2-step seeds covering the 13 distinct
# mechanisms classified in groups.py.
# ---------------------------------------------------------------------------


def _subrule_rule(name, d, lhs, subs):
    return dict(kind="rewrite", name=name, dir=d, lhs=list(lhs), subs=subs)


FAILING_SEEDS = [
    dict(
        id="B691",
        mechanism="B691",
        note="P1 deletes a, P2 (bb>dd) rewrites across deleted ~a (machine#691)",
        cfg=dict(
            roots=["bab", "ab", "bb"],
            phon=[rewrite("P1", "L", "D", "a", None), rewrite("P2", "L", "C", "b", "d", width=2)],
            morph=[],
            rule_first=False,
            steps=["P1", "P2"],
        ),
        core_root="bab",
        outputs_d=True,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="rule", name="P2")],
    ),
    dict(
        id="B742",
        mechanism="B742",
        note="simultaneous overlapping narrow merge deletes earlier match's output (machine#742)",
        cfg=dict(
            roots=["aaa", "aaaa", "aa"],
            phon=[_subrule_rule("P1", "M", ["a", "a"], [(["d"], "a", None), (["c"], None, "a")])],
            morph=[],
            rule_first=False,
            steps=["P1"],
        ),
        core_root="aaa",
        outputs_d=True,
        step_checks=[dict(kind="rule", name="P1")],
    ),
    dict(
        id="STRATUM",
        mechanism="STRATUM",
        note="compounding rule in a later stratum than the roots (machine#738)",
        cfg=dict(
            roots=["a", "b", "ab"],
            phon=[rewrite("P1", "L", "C", "a", "d")],
            morph=[("M1", "cmp:head")],
            rule_first=True,
            steps=["P1", "M1"],
        ),
        core_root="ab",
        outputs_d=True,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="compound", name="M1")],
    ),
    dict(
        id="INSERT2",
        mechanism="INSERT2",
        note="two-sound insertion (J) beside a deletion rule (machine#739)",
        cfg=dict(
            roots=["b", "ab", "ba"],
            phon=[rewrite("P1", "M", "J", "a", None), rewrite("P2", "L", "D", "b", None)],
            morph=[],
            rule_first=False,
            steps=["P1", "P2"],
        ),
        core_root="ab",
        outputs_d=False,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="rule", name="P2")],
    ),
    dict(
        id="N663",
        mechanism="N663",
        note="stem name of a compound non-head (machine#663)",
        cfg=dict(
            roots=["a", "ab", "b"],
            phon=[],
            morph=[("M0", "suf:b"), ("M1", "cmp:head")],
            rule_first=False,
            steps=["M0", "M1"],
            stem=["a", "ab"],
        ),
        core_root="ab",
        outputs_d=False,
        step_checks=[dict(kind="stem_morph", name="M0", stem_roots=["a", "ab"]), dict(kind="compound", name="M1")],
    ),
    dict(
        id="META-DEL",
        mechanism="META-DEL",
        note="metathesis with a deletion (machine#649)",
        cfg=dict(
            roots=["ab", "ba", "aba"],
            phon=[swap("P1", "L", ("a", "b")), rewrite("P2", "L", "D", "b", None, None, "a")],
            morph=[],
            rule_first=False,
            steps=["P1", "P2"],
        ),
        core_root="ab",
        outputs_d=False,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="rule", name="P2")],
    ),
    dict(
        id="META-CHG",
        mechanism="META-CHG",
        note="metathesis with a sound change (machine#740)",
        cfg=dict(
            roots=["aba", "ab", "aab"],
            phon=[swap("P1", "L", ("a", "b")), rewrite("P2", "L", "C", "a", "d")],
            morph=[],
            rule_first=False,
            steps=["P1", "P2"],
        ),
        core_root="aba",
        outputs_d=True,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="rule", name="P2")],
    ),
    dict(
        id="META",
        mechanism="META",
        note="metathesis with a merge (same code as machine#649)",
        cfg=dict(
            roots=["aab", "ab", "aba"],
            phon=[swap("P1", "L", ("a", "b")), rewrite("P2", "L", "M", "ab", "d")],
            morph=[],
            rule_first=False,
            steps=["P1", "P2"],
        ),
        core_root="aab",
        outputs_d=True,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="rule", name="P2")],
    ),
    dict(
        id="SUBRULES",
        mechanism="SUBRULES",
        note="several subrules of one rewrite rule (machine#701)",
        cfg=dict(
            roots=["aa", "aaa", "ab"],
            phon=[_subrule_rule("P1", "L", ["a"], [([], None, "a"), (["b"], None, "#")])],
            morph=[],
            rule_first=False,
            steps=["P1"],
        ),
        core_root="aa",
        outputs_d=False,
        step_checks=[dict(kind="rule", name="P1")],
    ),
    dict(
        id="WINDOW-SIM",
        mechanism="WINDOW-SIM",
        note="simultaneous two-segment change on overlapping windows (machine#727)",
        cfg=dict(
            roots=["aaa", "aa", "aaaa", "aab"],
            phon=[rewrite("P1", "M", "C", "a", "d", width=2)],
            morph=[],
            rule_first=False,
            steps=["P1"],
        ),
        core_root="aaa",
        outputs_d=True,
        step_checks=[dict(kind="rule", name="P1")],
    ),
    dict(
        id="WINDOW-IT",
        mechanism="WINDOW-IT",
        note="right-to-left two-segment change with infix (same code as machine#727)",
        cfg=dict(
            roots=["cbb", "bb", "abb"],
            phon=[rewrite("P1", "R", "C", "b", "a", width=2)],
            morph=[("M1", "inf:a")],
            rule_first=False,
            steps=["M1", "P1"],
        ),
        core_root="cbb",
        outputs_d=False,
        step_checks=[dict(kind="morph", name="M1"), dict(kind="rule", name="P1")],
    ),
    dict(
        id="B650",
        mechanism="B650",
        note="swap skips a match after moving segments across morphs (machine#650)",
        cfg=dict(
            roots=["bbb", "bb", "ab"],
            phon=[rewrite("P1", "M", "I", "a", None, None, "b"), swap("P2", "L", ("a", "b"))],
            morph=[],
            rule_first=False,
            steps=["P1", "P2"],
        ),
        core_root="bbb",
        outputs_d=False,
        step_checks=[dict(kind="rule", name="P1"), dict(kind="rule", name="P2")],
    ),
    dict(
        id="K679",
        mechanism="K679",
        note="1->2 expansion with reduplication hits DeletionReapplications=4 (machine#679)",
        cfg=dict(
            roots=["aaa", "aa", "ab"],
            phon=[rewrite("P1", "L", "E", "a", "dd")],
            morph=[("M1", "red:full")],
            rule_first=False,
            steps=["M1", "P1"],
        ),
        core_root="aaa",
        outputs_d=True,
        step_checks=[dict(kind="morph", name="M1"), dict(kind="rule", name="P1")],
    ),
]


def _copy_cfg(cfg):
    return json.loads(json.dumps(cfg))


def _with_root(roots, extra):
    if extra and extra not in roots:
        return list(roots) + [extra]
    return list(roots)


def _third_steps(seed):
    """Curated 3rd steps covering D, I, C, S, A, K, X, R (phono before/after + morph)."""
    cfg = seed["cfg"]
    has_compound = any(s.startswith("cmp:") for _, s in cfg["morph"])
    has_redup = any(s.startswith("red:") for _, s in cfg["morph"])
    has_infix = any(s.startswith("inf:") for _, s in cfg["morph"])
    core = seed.get("core_root", cfg["roots"][0])
    outputs_d = seed.get("outputs_d", False)
    morph_names = {n for n, _ in cfg["morph"]}
    next_morph = "M2"
    while next_morph in morph_names:
        next_morph = "M" + str(int(next_morph[1:]) + 1)

    c_root = core + "c" if not core.endswith("c") else "c" + core
    if seed["id"] == "WINDOW-IT":
        c_root = "cbb"  # already starts with c
    # For before-steps deleting/changing/swapping c, ensure a root has c at an edge so the seed's core stays intact
    if seed["id"] in ("B691", "B742", "STRATUM", "INSERT2", "N663", "META-DEL", "META-CHG", "META",
                      "SUBRULES", "WINDOW-SIM", "B650", "K679"):
        c_root = "c" + core

    # For after-steps, target 'd' when the seed produces 'd', else 'c' (added via root)
    after_target = "d" if outputs_d else "c"
    after_env = "b" if seed["id"] == "SUBRULES" else ("d" if outputs_d else "a")

    # For S_after, match the order of sounds actually present after the seed fires
    if seed["id"] == "STRATUM":
        s_after_pair = ("d", "b")
    elif seed["id"] == "META-CHG":
        s_after_pair = ("b", "d")
    elif seed["id"] == "META-DEL":
        s_after_pair = ("c", "a")
    elif seed["id"] in ("B691", "B742", "WINDOW-SIM", "K679", "META"):
        s_after_pair = ("c", "d")
    else:
        s_after_pair = ("c", "d") if outputs_d else ("c", "b")

    # For X_inf (infix after first segment), append a root prefixed so the seed's core pattern stays intact
    x_root = None
    if seed["id"] in ("B691", "META"):
        x_root = "a" + core
    elif seed["id"] == "META-DEL":
        x_root = "b" + core

    # For S_before (swap ca), append "ca" after the core when the seed pattern starts with a/b
    s_before_root = c_root if "ca" in c_root else (core + "ca" if len(core) <= 3 else "ca" + core[:2])
    if seed["id"] in ("B691", "META-DEL", "META-CHG", "META"):
        s_before_root = core + "ca"

    items = [
        dict(name="D_before", letter="D", pos="before", rule=rewrite("P0", "L", "D", "c", None), extra_root=c_root),
        dict(name="D_after", letter="D", pos="after", rule=rewrite("P3", "L", "D", after_target, None),
             extra_root=None if outputs_d else c_root),
        dict(name="I_before", letter="I", pos="before", rule=rewrite("P0", "M", "I", "c", None, "#", None),
             extra_root=None),
        dict(name="I_after", letter="I", pos="after", rule=rewrite("P3", "L", "I", "c", None, after_env, None),
             extra_root=None),
        dict(name="C_before", letter="C", pos="before", rule=rewrite("P0", "L", "C", "c", "a"),
             extra_root=c_root),
        dict(name="C_after", letter="C", pos="after",
             rule=rewrite("P3", "L", "C", after_target, "c" if outputs_d else "d"),
             extra_root=None if outputs_d else c_root),
        dict(name="S_before", letter="S", pos="before", rule=swap("P0", "L", ("c", "a")),
             extra_root=s_before_root),
        dict(name="S_after", letter="S", pos="after", rule=swap("P3", "L", s_after_pair),
             extra_root=None if (outputs_d and "c" not in s_after_pair) else c_root),
        dict(name="A_suf", letter="A", pos="morph", morph=(next_morph, "suf:c"), extra_root=None),
        dict(name="A_pre", letter="A", pos="morph", morph=(next_morph, "pre:c"), extra_root=None),
    ]
    if not has_compound:
        items.append(dict(name="K_head", letter="K", pos="morph", morph=(next_morph, "cmp:head"), extra_root=None))
    if not has_infix:
        items.append(dict(name="X_inf", letter="X", pos="morph", morph=(next_morph, "inf:c"), extra_root=x_root))
    if not has_redup:
        items.append(dict(name="R_first", letter="R", pos="morph", morph=(next_morph, "red:first"), extra_root=None))
    return items


def build_triples(seeds=None):
    """Expand seed 2-step configs into bounded FieldWorks-writable 3-step triple specs."""
    seeds = FAILING_SEEDS if seeds is None else seeds
    triples = []
    for seed in seeds:
        for third in _third_steps(seed):
            cfg = _copy_cfg(seed["cfg"])
            if third["extra_root"]:
                cfg["roots"] = _with_root(cfg["roots"], third["extra_root"])
            # Keep compound grammars compact so Machine/PanGloss finish quickly
            if third["letter"] == "K" and len(cfg["roots"]) > 3:
                cfg["roots"] = cfg["roots"][:3]
            checks = list(seed["step_checks"])
            if third["pos"] == "before":
                cfg["phon"] = [third["rule"]] + cfg["phon"]
                cfg["steps"] = [third["rule"]["name"]] + list(cfg.get("steps", ()))
                checks.append(dict(kind="rule", name=third["rule"]["name"]))
            elif third["pos"] == "after":
                cfg["phon"] = cfg["phon"] + [third["rule"]]
                cfg["steps"] = list(cfg.get("steps", ())) + [third["rule"]["name"]]
                checks.append(dict(kind="rule", name=third["rule"]["name"]))
            else:
                mname, mshape = third["morph"]
                cfg["morph"] = cfg["morph"] + [(mname, mshape)]
                cfg["steps"] = list(cfg.get("steps", ())) + [mname]
                if mshape.startswith("cmp:"):
                    checks.append(dict(kind="compound", name=mname))
                else:
                    checks.append(dict(kind="morph", name=mname))
            # Avoid duplicate rule IDs when dynamic seeds already used P0 or P3
            used_p = set()
            for r in cfg["phon"]:
                if r["name"] in used_p:
                    idx = 4
                    while f"P{idx}" in used_p:
                        idx += 1
                    old_name = r["name"]
                    r["name"] = f"P{idx}"
                    for ch in checks:
                        if ch["kind"] == "rule" and ch["name"] == old_name:
                            ch["name"] = r["name"]
                used_p.add(r["name"])
            triples.append(dict(
                id=f"{seed['id']}+{third['name']}",
                mechanism=seed["mechanism"],
                seed_id=seed["id"],
                third=third["name"],
                third_letter=third["letter"],
                cfg=cfg,
                step_checks=checks,
            ))
    return triples


def seeds_from_run(run_dir, max_seeds=20):
    """Load failing pair configs from a saved Stage 1/2 run directory (units/*.json)."""
    units_dir = os.path.join(run_dir, "units")
    if not os.path.isdir(units_dir):
        raise SystemExit(f"no units/ directory under {run_dir}")
    seeds = []
    seen_units = set()
    for fname in sorted(os.listdir(units_dir)):
        if not fname.endswith(".json"):
            continue
        with open(os.path.join(units_dir, fname), encoding="utf-8") as f:
            u = json.load(f)
        unit = tuple(u["unit"])
        if unit in seen_units or unit[4] in ("cooccur", "template", "feature", "truncate", "stratum", "spelling"):
            continue
        cfgs = None
        for kind in ("one", "c2", "j"):
            bucket = u.get(kind) or {}
            failed = bucket.get("failed") or {}
            examples = bucket.get("examples") or {}
            if not failed or not examples:
                continue
            # Pick the smallest/first non-empty failing key
            ex_list = None
            chosen_key = None
            for k in sorted(failed):
                if k == "no meeting":
                    continue
                if examples.get(k + " !"):
                    chosen_key, ex_list = k, examples[k + " !"]
                    break
                if examples.get(k):
                    chosen_key, ex_list = k, examples[k]
                    break
            if not ex_list:
                continue
            if cfgs is None:
                cfgs = configs(unit)
            ex = ex_list[0]
            cfg = _copy_cfg(cfgs[ex["config"]])
            # Keep roots bounded when expanding into triples
            core = None
            for part in ex.get("sig", "").split("+"):
                if part.startswith("r."):
                    core = part[2:]
                    break
            roots = [core] if core else []
            for r in cfg["roots"]:
                if r not in roots and len(roots) < 4:
                    roots.append(r)
            cfg["roots"] = roots or cfg["roots"][:4]
            checks = []
            for r in cfg["phon"]:
                checks.append(dict(kind="rule", name=r["name"]))
            for mname, mshape in cfg["morph"]:
                if mshape.startswith("cmp:"):
                    checks.append(dict(kind="compound", name=mname))
                elif cfg.get("stem") and mname == "M0":
                    checks.append(dict(kind="stem_morph", name=mname, stem_roots=list(cfg["stem"])))
                else:
                    checks.append(dict(kind="morph", name=mname))
            outputs_d = any(
                "d" in rhs
                for r in cfg["phon"] if r["kind"] == "rewrite"
                for rhs, _, _ in r["subs"]
            )
            seeds.append(dict(
                id=f"{unit_name(unit)}_{kind}",
                mechanism=unit_name(unit),
                note=f"from {run_dir}: {chosen_key}",
                cfg=cfg,
                core_root=core or cfg["roots"][0],
                outputs_d=outputs_d,
                step_checks=checks,
            ))
            seen_units.add(unit)
            break
        if len(seeds) >= max_seeds:
            break
    return seeds


# ---------------------------------------------------------------------------
# Checking whether all 3 steps applied in a generated reading / trace.
# ---------------------------------------------------------------------------


def _check_one(check, applied_rules, sig_parts):
    kind = check["kind"]
    if kind == "rule":
        return check["name"] in applied_rules
    if kind == "morph":
        return check["name"] in sig_parts
    if kind == "compound":
        return sum(1 for p in sig_parts if p.startswith("r.")) >= 2
    if kind == "stem_morph":
        stem_roots = set(check.get("stem_roots", ()))
        return check["name"] in sig_parts and any(
            p.startswith("r.") and p[2:] in stem_roots for p in sig_parts
        )
    return False


def reading_exercised(reading, step_checks):
    """True when every step in step_checks applied in this Machine reading."""
    applied_rules = {s["rule"] for s in reading.get("steps", ())}
    sig_parts = reading.get("sig", "").split("+")
    return all(_check_one(ch, applied_rules, sig_parts) for ch in step_checks)


def _pg_trace_successful_rules(node):
    """Yield sets of rule names synthesized along each Successful branch of a pangloss.trace JSON tree.

    In pangloss.trace v1, StratumSynthesisInput, PhonologicalRuleSynthesis, StratumSynthesisOutput,
    and Successful appear as siblings inside a parent's `children` list (and morphological rule
    syntheses may wrap downstream phonological rule syntheses inside their own `children`)."""
    SYNTH = ("PhonologicalRuleSynthesis", "MorphologicalRuleSynthesis", "CompoundingRuleSynthesis")

    def walk(cur, rules, seen_strata):
        cur_rules = set(rules)
        cur_strata = set(seen_strata)
        for ch in cur.get("children", ()):
            t = ch.get("type")
            if t == "StratumSynthesisInput":
                s = ch.get("source")
                if s in cur_strata:
                    cur_rules = set()
                    cur_strata = set()
                if s:
                    cur_strata.add(s)
            elif t == "Failed":
                cur_rules = set()
                cur_strata = set()
            elif t in SYNTH:
                if ch.get("failureReason"):
                    continue
                src = ch.get("source")
                branch = cur_rules | ({src} if src else set())
                if ch.get("children"):
                    yield from walk(ch, branch, cur_strata)
                else:
                    cur_rules = branch
            elif t == "Successful":
                yield frozenset(cur_rules)
            else:
                yield from walk(ch, cur_rules, cur_strata)

    yield from walk(node, frozenset(), frozenset())


def _pg_parse_with_traces(binary, grammar_path, words, timeout=GRAMMAR_SECONDS):
    """Parse words using `pangloss serve --guess=false` with ruleTrace=true.
    Returns (parsed_dict, traces_dict, error_str_or_None)."""
    if not words:
        return {}, {}, None
    reqs = [dict(id=str(i), op="parse", word=w, ruleTrace=True) for i, w in enumerate(words)]
    reqs.append(dict(id="bye", op="shutdown"))
    payload = "\n".join(json.dumps(r) for r in reqs) + "\n"
    try:
        proc = subprocess.run(
            [binary, "serve", "--project", grammar_path, "--guess=false", "--word-timeout-ms", "5000"],
            input=payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {}, {}, "timeout"
    if proc.returncode:
        msg = (proc.stderr.strip().splitlines() or [f"exit {proc.returncode}"])[-1][:200]
        return {}, {}, msg
    parsed, traces = {}, {}
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            return {}, {}, f"bad json from serve: {line[:120]}"
        if obj.get("type") == "error":
            return {}, {}, obj.get("message", "serve error")[:200]
        if obj.get("type") != "result":
            continue
        idx = int(obj["id"])
        word = words[idx]
        if obj.get("status") != "ok":
            parsed[word] = None
            traces[word] = []
            continue
        res = obj.get("result", "")
        lines = res.split("\n", 1)
        row = lines[0].split("\t")
        if len(row) >= 2 and row[1]:
            parsed[word] = {x.split("|")[0] for x in row[1].split(";") if "|" in x}
        else:
            parsed[word] = set()
        if len(lines) > 1 and lines[1].strip():
            try:
                tree = json.loads(lines[1])
                traces[word] = list(_pg_trace_successful_rules(tree))
            except json.JSONDecodeError:
                traces[word] = []
        else:
            traces[word] = []
    return parsed, traces, None


def _pg_morph_chains(cfg):
    """Enumerate valid (root, extra_morph_ids) selector lists for `pangloss generate`."""
    roots = cfg["roots"]
    affixes = [(n, s) for n, s in cfg["morph"] if not s.startswith("cmp:")]
    has_compound = any(s.startswith("cmp:") for _, s in cfg["morph"])
    chains = []
    if has_compound:
        # Pass (head, nonhead, *affixes) — PanGloss generates compounds when given 2 roots
        for r1 in roots:
            for r2 in roots:
                chains.append([f"r.{r1}", f"r.{r2}"] + [n for n, _ in affixes])
    else:
        for r in roots:
            chains.append([f"r.{r}"] + [n for n, _ in affixes])
    return chains


def run_triple_pg_only(triple, binary, tmpdir):
    """Generate and parse-back one triple using PanGloss alone (no Machine worker)."""
    t0 = time.time()
    xml_path = os.path.join(tmpdir, f"{triple['id']}.xml")
    with open(xml_path, "w", encoding="utf-8") as f:
        f.write(grammar_xml(triple["cfg"]))
    errors, pg_errors = [], []
    generated = {}  # surface -> list of selector chains
    chains = _pg_morph_chains(triple["cfg"])
    timeout = False
    for chain in chains:
        try:
            r = subprocess.run(
                [binary, "generate", xml_path] + chain,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=GRAMMAR_SECONDS,
            )
        except subprocess.TimeoutExpired:
            pg_errors.append(f"generate timeout: {' '.join(chain)}")
            timeout = True
            break
        if r.returncode:
            msg = (r.stderr.strip().splitlines() or [f"exit {r.returncode}"])[-1][:200]
            pg_errors.append(f"generate {' '.join(chain)}: {msg}")
            continue
        for surf in r.stdout.splitlines():
            surf = surf.strip()
            if surf:
                generated.setdefault(surf, []).append(chain)
    words = sorted(generated)
    empty_gen = not words
    unfinished = 0
    exercised_words = 0
    exercised_readings = 0
    pg_failed = 0
    pg_examples = []
    if words and not timeout:
        parsed, traces, err = _pg_parse_with_traces(binary, xml_path, words, timeout=GRAMMAR_SECONDS)
        if err:
            pg_errors.append(err)
            if err == "timeout":
                timeout = True
        else:
            for word in words:
                got = parsed.get(word)
                if got is None:
                    unfinished += 1
                    continue
                word_exercised = False
                for chain in generated[word]:
                    expected_parts = set(chain)
                    # Check if any Successful parse trace contains all required rules/morphemes
                    sig_matched = any(expected_parts.issubset(set(s.split("+"))) for s in got)
                    if not sig_matched:
                        # Count whether the expected sig even existed in PanGloss's parse output
                        pg_failed += 1
                        if len(pg_examples) < 3:
                            pg_examples.append(dict(word=word, chain=chain, parsed=sorted(got)))
                    else:
                        tr_sets = traces.get(word, ())
                        if any(all(_check_one(ch, tr, chain) for ch in triple["step_checks"]) for tr in tr_sets):
                            word_exercised = True
                            exercised_readings += 1
                if word_exercised:
                    exercised_words += 1
    if errors or pg_errors or timeout or empty_gen or unfinished:
        status = "error"
    elif pg_failed:
        status = "pg_fail"
    elif exercised_readings == 0:
        status = "not_exercised"
    else:
        status = "pg_pass"
    return dict(
        id=triple["id"],
        mechanism=triple["mechanism"],
        seed_id=triple["seed_id"],
        third=triple["third"],
        third_letter=triple["third_letter"],
        status=status,
        gen_readings=sum(len(v) for v in generated.values()),
        exercised_readings=exercised_readings,
        exercised_words=exercised_words,
        hc_failed=0,
        pg_failed=pg_failed,
        empty_gen=empty_gen,
        crashed=False,
        timeout=timeout,
        unfinished=unfinished,
        errors=errors,
        pg_errors=pg_errors,
        examples=dict(hc=[], pg=pg_examples),
        seconds=round(time.time() - t0, 3),
    )


def score_triple(triple, made, other):
    """Fail-closed accounting for one triple from Machine answer `made` and PanGloss answer `other`.

    `made` is None on timeout, else dict(gen, parse, errors).
    `other` is None when PanGloss was not run, str on error, else dict(surface -> set|None).
    """
    errors, pg_errors = [], []
    timeout = made is None
    crashed = False
    empty_gen = False
    unfinished = 0
    gen_readings = 0
    exercised_readings = 0
    exercised_words = set()
    hc_failed = 0
    pg_failed = 0
    hc_examples, pg_examples = [], []

    if made is not None:
        m_errs = list(made.get("errors") or ())
        if m_errs:
            errors.extend(m_errs[:5])
        if "worker died" in m_errs:
            crashed = True
        else:
            gen = made.get("gen") or []
            gen_readings = len(gen)
            empty_gen = gen_readings == 0
            parsed_hc = (made.get("parse") or {}).get("1", {})
            if isinstance(other, str):
                pg_errors.append(other)
                if other == "timeout":
                    timeout = True
            seen_unfinished = set()
            seen_hc_miss = set()
            seen_pg_miss = set()
            for reading in gen:
                if not reading_exercised(reading, triple["step_checks"]):
                    continue
                word, sig = reading["surface"], reading["sig"]
                exercised_readings += 1
                exercised_words.add(word)
                if word in parsed_hc and sig not in parsed_hc[word]:
                    key = (word, sig)
                    if key not in seen_hc_miss:
                        seen_hc_miss.add(key)
                        hc_failed += 1
                        if len(hc_examples) < 3:
                            hc_examples.append(dict(
                                word=word, sig=sig,
                                parsed=parsed_hc[word],
                                rules=[s["rule"] for s in reading.get("steps", ())],
                            ))
                if isinstance(other, dict):
                    got_pg = other.get(word)
                    if got_pg is None:
                        if word not in seen_unfinished:
                            seen_unfinished.add(word)
                            unfinished += 1
                    elif sig not in got_pg:
                        key = (word, sig)
                        if key not in seen_pg_miss:
                            seen_pg_miss.add(key)
                            pg_failed += 1
                            if len(pg_examples) < 3:
                                pg_examples.append(dict(
                                    word=word, sig=sig,
                                    parsed=sorted(got_pg),
                                    rules=[s["rule"] for s in reading.get("steps", ())],
                                ))

    has_fault = bool(errors or pg_errors or crashed or timeout or empty_gen or unfinished)
    if has_fault:
        status = "error"
    elif exercised_readings == 0:
        status = "not_exercised"
    elif hc_failed and pg_failed:
        status = "both_fail"
    elif hc_failed:
        status = "hc_only_fail"
    elif pg_failed:
        status = "pg_only_fail"
    else:
        status = "both_pass"

    return dict(
        id=triple["id"],
        mechanism=triple["mechanism"],
        seed_id=triple["seed_id"],
        third=triple["third"],
        third_letter=triple["third_letter"],
        status=status,
        gen_readings=gen_readings,
        exercised_readings=exercised_readings,
        exercised_words=len(exercised_words),
        hc_failed=hc_failed,
        pg_failed=pg_failed,
        empty_gen=empty_gen,
        crashed=crashed,
        timeout=timeout,
        unfinished=unfinished,
        errors=errors,
        pg_errors=pg_errors,
        examples=dict(hc=hc_examples, pg=pg_examples),
    )


def run_triple_both(triple, worker, binary, tmpdir):
    t0 = time.time()
    xml_path = os.path.join(tmpdir, f"{triple['id']}.xml")
    with open(xml_path, "w", encoding="utf-8") as f:
        f.write(grammar_xml(triple["cfg"]))
    made = worker.ask(xml_path, GRAMMAR_SECONDS)
    other = None
    if made is not None and "worker died" not in (made.get("errors") or ()):
        words = sorted({g["surface"] for g in (made.get("gen") or ())})
        other = pangloss_parse(binary, xml_path, words, os.path.join(tmpdir, f"{triple['id']}.pg")) if words else {}
    rec = score_triple(triple, made, other)
    rec["seconds"] = round(time.time() - t0, 3)
    return rec


def write_results(out_dir, mode, seed_count, results):
    os.makedirs(out_dir, exist_ok=True)
    counts = collections.Counter(r["status"] for r in results)
    total = len(results)
    exercised = sum(1 for r in results if r["exercised_readings"] > 0)
    rate = round(exercised / total, 4) if total else 0.0
    doc = dict(
        mode=mode,
        seeds=seed_count,
        total=total,
        exercised=exercised,
        exercised_rate=rate,
        counts=dict(sorted(counts.items())),
        triples=results,
    )
    json_path = os.path.join(out_dir, "triples.json")
    with open(json_path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
    os.replace(json_path + ".tmp", json_path)

    lines = [
        f"Stage 3 triples ({mode})",
        f"seeds: {seed_count}, triples: {total}, exercised (all 3 steps): {exercised}/{total} ({rate * 100:.1f}%)",
    ]
    for k, v in sorted(counts.items()):
        lines.append(f"  {k}: {v}")
    # Group breakdown for failures and errors
    for status in ("pg_only_fail", "both_fail", "hc_only_fail", "error", "pg_fail", "not_exercised"):
        items = [r for r in results if r["status"] == status]
        if not items:
            continue
        lines.append(f"\n{status} ({len(items)}):")
        for r in items:
            extra = []
            if r["hc_failed"]:
                extra.append(f"hc_failed={r['hc_failed']}")
            if r["pg_failed"]:
                extra.append(f"pg_failed={r['pg_failed']}")
            if r["empty_gen"]:
                extra.append("empty_gen")
            if r["crashed"]:
                extra.append("crashed")
            if r["timeout"]:
                extra.append("timeout")
            if r["unfinished"]:
                extra.append(f"unfinished={r['unfinished']}")
            if r["errors"]:
                extra.append(f"errors={r['errors'][:2]}")
            if r["pg_errors"]:
                extra.append(f"pg_errors={r['pg_errors'][:2]}")
            lines.append(f"  {r['id']} ({r['mechanism']}): {' '.join(extra) or '0 exercised readings'}")
    summary = "\n".join(lines) + "\n"
    sum_path = os.path.join(out_dir, "triples-summary.txt")
    with open(sum_path + ".tmp", "w", encoding="utf-8") as f:
        f.write(summary)
    os.replace(sum_path + ".tmp", sum_path)
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--pangloss", required=True)
    p.add_argument("--worker", help="PairGrid.dll (omit with --pg-only)")
    p.add_argument("--pg-only", action="store_true")
    p.add_argument("--from-run", help="dynamically seed from failing pairs in DIR/units/*.json")
    p.add_argument("--max-seeds", type=int, default=20)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--filter", default="")
    args = p.parse_args()
    if not args.pg_only and not args.worker:
        raise SystemExit("--worker is required unless --pg-only is set")
    seeds = seeds_from_run(args.from_run, args.max_seeds) if args.from_run else FAILING_SEEDS
    triples = [t for t in build_triples(seeds) if re.search(args.filter, t["id"])]
    with tempfile.TemporaryDirectory() as tmpdir:
        if args.pg_only:
            with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
                results = list(pool.map(lambda t: run_triple_pg_only(t, args.pangloss, tmpdir), triples))
            mode = "pg_only"
        else:
            workers = queue.Queue()
            for _ in range(args.jobs):
                workers.put(Worker(args.worker))

            def one(t):
                w = workers.get()
                try:
                    return run_triple_both(t, w, args.pangloss, tmpdir)
                finally:
                    workers.put(w)

            with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
                results = list(pool.map(one, triples))
            while not workers.empty():
                workers.get().close()
            mode = "both"
    summary = write_results(args.out, mode, len(seeds), results)
    print(summary, end="")


if __name__ == "__main__":
    main()
