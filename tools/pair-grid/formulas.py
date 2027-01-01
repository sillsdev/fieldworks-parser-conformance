"""The formula list as data: step x step x meeting place x order x rule direction, why a formula cannot be, and the
small grammars (configs) that try to make the two steps meet. `python3 formulas.py` prints the counts."""
import collections
import itertools

from steps import (
    COOCCUR_ADJS,
    FEATURE_MATCH_TYPES,
    FEATURE_MORPH_GATES,
    FEATURE_PHON_GATES,
    SPELLING_MODES,
    STEPS,
    STRATUM_MODES,
    TEMPLATE_MODES,
    TRUNCATE_MODES,
)

PLACES = ["same", "inside", "beside", "overlap"]
# one rule, two subrules (LoadRewriteRule: one StrucDesc shared by every RightHandSide)
ONE_RULE = [
    ("D", "D"), ("D", "C"), ("C", "D"), ("C", "C"), ("I", "I"), ("J", "J"),
    ("E", "E"), ("E", "D"), ("D", "E"), ("E", "C"), ("C", "E"),
    ("M", "M"), ("M", "C"), ("C", "M"),
]
STEM_ROOTS, PLAIN_ROOTS = ["a", "ab"], ["b", "ba"]


def inserts(letter):
    return letter in ("I", "J")


def states():
    return [(letter, d) for letter, s in STEPS.items()
            if s["kind"] not in ("stem", "cooccur", "template", "feature", "truncate", "stratum", "spelling") for d in s["dirs"]]


def is_morph(letter):
    return STEPS[letter]["kind"] == "morph"


def why_not(a, b, group, place):
    """Why this formula cannot be, or None. a is the step applied first."""
    sa, sb = STEPS[a], STEPS[b]
    if place == "inside":
        if group == "self":
            return "impossible: one rule's matches that sit between each other's sounds share a sound (that is @overlap)"
        if not (sa["parts"] or sb["parts"]):
            return "impossible: neither step has two parts to sit between"
    if place == "same" and not (sa["gap"] and sb["gap"]):
        return "not distinct: a step that acts on a sound, not a gap, meets another in one place only as @overlap"
    if place == "beside" and is_morph(a) and is_morph(b):
        return "not distinct: neither step has an environment, so two affixes next to each other are @same"
    if place == "overlap":
        if inserts(b):
            return "impossible: insertion adds a sound and touches no existing one"
        if b in ("A", "X", "K"):
            return "impossible: this affix step adds sounds and changes none"
        if group == "self" and (inserts(a) or a == "D"):
            return "impossible: one deletion or insertion rule cannot act twice on one sound"
        if group == "one" and (a, b) in (("D", "D"), ("I", "I"), ("J", "J")):
            return "impossible: subrules are disjunctive, one applies at a position"
    return None


def verdict(a, b, db, da, group, place):
    """(status, reason) when no word can be credited with a formula that FieldWorks can write, else None. a is the step
    applied first. Its grammars still run, so report.py stops if a word realises it."""
    gone = "impossible"
    affix_only = is_morph(a) and is_morph(b)
    rules = STEPS[a]["kind"] != "morph"
    no_env = STEPS[a]["kind"] in ("metathesis", "morph") and STEPS[b]["kind"] in ("metathesis", "morph")
    if place == "beside":
        if group == "two" and no_env and not affix_only:
            return gone, "neither step has an environment: a metathesis rule and an affix read no neighbour"
        if group == "two" and rules and b in ("A", "X", "K"):
            return gone, "the affix's sounds are not there when the rule reads its environment, and an affix has none"
        if group == "two" and a == "D" and inserts(b):
            return gone, "a deleted sound is in no environment, and the inserted sound is not there when the deletion applies"
        if (group == "self" and inserts(a)) or (group == "one" and a == b and inserts(a) and da == "M"):
            return gone, ("an insertion never reads what it inserted: simultaneous reads the input, and iterative "
                          "with such an environment runs for ever")
    if place == "same" and group == "self" and inserts(a) and da != "M":
        return gone, "an iterative insertion that inserts twice in one gap runs for ever"
    if place == "inside":
        if group == "one":
            return gone, ("a rule's subrules cannot place one match between the sounds of another: a width-1 match "
                          "(such as E 1->2) has nothing between its input sounds, a simultaneous rule matches before "
                          "it deletes or inserts, and an iterative one has passed its own earlier matches")
        if group == "two" and b == "A" and a in ("C", "S", "X", "R", "K"):
            return gone, "a prefix or suffix applied later attaches at the word's edge, outside what is already there"
        if group == "two" and b == "C" and (a == "A" or inserts(a)):
            return gone, ("the change's two sounds are neighbours when it applies, and its target never spans a "
                          "morpheme boundary (SynthesisRewriteRuleSpec.CheckTarget)")
        if group == "two" and b == "S" and inserts(a):
            return gone, "the swap's two sounds are neighbours when it applies, inserted ones included"
        if group == "two" and a == "A" and b == "S" and db == "R":
            return gone, ("in Machine's SynthesisMetathesisRuleSpec.ApplyRhs, right-to-left metathesis attaches the "
                          "morpheme boundary to the later-in-shape group and MoveNodesAfter skips boundaries, moving "
                          "it outside the swapped sounds (an engine RTL asymmetry, not a definition-level impossibility)")
        if group == "two" and a in ("C", "S") and b in ("C", "D"):
            return gone, ("for equal-length rules in this grid, the first step's two sounds are neighbours and the "
                          "second adds no sound that could come between (unlike a 1->2 expansion E)")
        if group == "two" and a == "D" and b == "E":
            return gone, "neither step has two input or output parts that the other can sit between"
        if group == "two" and a == "E" and b == "D":
            return gone, "a width-1 expansion produces two adjacent sounds with nothing between them for a deletion"
        if group == "two" and a == "M" and b in ("D", "E", "I"):
            return gone, "a merge deletes both input sounds before inserting its output, so a width-1 step cannot act between them"
        if group == "two" and a == "I" and b in ("E", "M"):
            return gone, "an insertion adds one live sound, which cannot sit inside a width-1 expansion or span a merge's target"
        if group == "two" and a == "A" and b in ("E", "M"):
            return gone, "an affix attaches at the word edge with a boundary, which a width-1 expansion or merge does not span"
        if group == "two" and b == "A" and a in ("E", "M"):
            return gone, "a prefix or suffix applied later attaches at the word edge, outside the expansion or merge"
        if group == "two" and a in ("D", "E", "M") and b == "C":
            return "hidden by machine#691", ("the change pairs its output with the deleted sound and leaves its own "
                                             "second sound alone, so the meeting comes out as @overlap")
    if place == "overlap":
        if group == "two" and a == "D" and b in ("D", "S", "E", "M"):
            return gone, "a deleted sound is not matched, deleted again, expanded, merged, or moved by a swap"
        if group == "self" and a == "E":
            return gone, "a width-1 expansion rule's matches never share an input sound"
        if group == "self" and a in ("C", "S", "M") and da != "M":
            return gone, "an iterative rule never matches again a sound it has already changed, swapped, or merged"
        if group == "one" and (a, b) in (("D", "E"), ("E", "D"), ("E", "E"), ("C", "E"), ("E", "C")):
            return gone, "subrules with a shared width-1 LHS are disjunctive, so only one applies at a position"
        if group == "one" and ("C" in (a, b) or (a, b) == ("M", "M")) and da != "M":
            return gone, "an iterative rule's matches (including width-1 matches such as E) never share an input sound"
    return None


KINDS = ("one", "c2", "j")  # grammars are counted apart by the most sounds one rule changes or inserts


def grammar_kind(cfg):
    """"j": a rule inserts two or more sounds (won't fix, machine#727 comment 8035406800); "c2": a rule maps two or
    more sounds to two or more (on hold, real grammars use them); "one": neither (includes 1->2 expand and 2->1 merge)."""
    wide = {"j" if not r["lhs"] else "c2" for r in cfg["phon"] if r["kind"] == "rewrite"
            for rhs, _, _ in r["subs"] if len(rhs) >= 2 and (not r["lhs"] or len(r["lhs"]) >= 2)}
    return "j" if "j" in wide else "c2" if wide else "one"


def formulas():
    out = []

    def add(a, da, b, db, group, unit):
        for place in PLACES:
            reason = why_not(a, b, group, place)
            out.append(dict(verdict=None if reason else verdict(a, b, db, da, group, place),
                            id=f"{a}{da} {b}{db} @{place}" + ("" if group == "two" else f" [{group} rule]"),
                            first=a, first_dir=da, second=b, second_dir=db, group=group, place=place,
                            unit=unit, not_writable=reason))

    for (a, da), (b, db) in itertools.product(states(), states()):
        if is_morph(a) and is_morph(b):
            x, y = sorted([a, b], key=list(STEPS).index)
            unit = (x, da, y, db, "two")
        else:
            unit = (a, da, b, db, "two")
        add(a, da, b, db, "two", unit)
    for a, b in ONE_RULE:
        for d in "LRM":
            add(a, d, b, d, "one", (a, d, b, d, "one"))
    for letter, d in states():
        if not is_morph(letter):
            add(letter, d, letter, d, "self", (letter, d, letter, d, "self"))
    # a stem name meets a step as the property of a root: the root's place in the word is the meeting place
    for letter, d in states():
        for place in ("head", "nonhead") if letter == "K" else ("on",):
            out.append(dict(id=f"N- {letter}{d} @{place}", first="N", first_dir="-", second=letter, second_dir=d,
                            group="stem", place=place, unit=("N", "-", letter, d, "stem"), not_writable=None, verdict=None))
    # an ad hoc co-occurrence prohibition meets each step (skip J, won't fix) by rule level and adjacency
    for letter, d in states():
        if letter == "J":
            continue
        for level in ("morpheme", "allomorph"):
            for adj in COOCCUR_ADJS:
                place = f"{level}:{adj}"
                out.append(dict(id=f"O- {letter}{d} @{place}", first="O", first_dir="-", second=letter, second_dir=d,
                                group="cooccur", place=place, unit=("O", "-", letter, d, "cooccur"),
                                not_writable=None, verdict=None))
    # an affix template slot meets each step (skip J, won't fix) by final/nonfinal and required/optional
    for letter, d in states():
        if letter == "J":
            continue
        for mode in TEMPLATE_MODES:
            out.append(dict(id=f"T- {letter}{d} @{mode}", first="T", first_dir="-", second=letter, second_dir=d,
                            group="template", place=mode, unit=("T", "-", letter, d, "template"),
                            not_writable=None, verdict=None))
    # an MPR/exception feature gate meets each step (skip J, won't fix) by matchType and FieldWorks-writable gate
    for letter, d in states():
        if letter == "J":
            continue
        gates = FEATURE_PHON_GATES if STEPS[letter]["kind"] == "rewrite" else FEATURE_MORPH_GATES
        for match_type in FEATURE_MATCH_TYPES:
            for gate in gates:
                place = f"{match_type}:{gate}"
                out.append(dict(id=f"F- {letter}{d} @{place}", first="F", first_dir="-", second=letter, second_dir=d,
                                group="feature", place=place, unit=("F", "-", letter, d, "feature"),
                                not_writable=None, verdict=None))
    # a truncation rule (M0) meets each step (skip J, won't fix) by edge deleted (first/last)
    for letter, d in states():
        if letter == "J":
            continue
        for mode in TRUNCATE_MODES:
            out.append(dict(id=f"U- {letter}{d} @{mode}", first="U", first_dir="-", second=letter, second_dir=d,
                            group="truncate", place=mode, unit=("U", "-", letter, d, "truncate"),
                            not_writable=None, verdict=None))
    # a clitic rule (M0) on the Clitics stratum meets each step (skip J, won't fix) by enclitic/proclitic
    for letter, d in states():
        if letter == "J":
            continue
        for mode in STRATUM_MODES:
            out.append(dict(id=f"L- {letter}{d} @{mode}", first="L", first_dir="-", second=letter, second_dir=d,
                            group="stratum", place=mode, unit=("L", "-", letter, d, "stratum"),
                            not_writable=None, verdict=None))
    # spelling/writing (accents, digraphs incl. au+a+ú, featureless segments) meets each step (skip J, won't fix)
    for letter, d in states():
        if letter == "J":
            continue
        for mode in SPELLING_MODES:
            out.append(dict(id=f"W- {letter}{d} @{mode}", first="W", first_dir="-", second=letter, second_dir=d,
                            group="spelling", place=mode, unit=("W", "-", letter, d, "spelling"),
                            not_writable=None, verdict=None))
    # what the grammar formats cannot say at all
    for a, b, place, reason in [
        ("S", "*", "*", "not writable: a metathesis rule has no simultaneous direction (LoadMetathesisRule maps it to left to right)"),
        ("D|I|C", "S", "*", "not writable: one rule cannot be both a rewrite and a metathesis (LoadRewriteRule, LoadMetathesisRule)"),
        ("D", "I|J", "*", "not writable: subrules of one rule share one StrucDesc, so insertion cannot join deletion or change (LoadRewriteRule)"),
    ]:
        out.append(dict(id=f"{a} {b} @{place} [excluded]", first=a, first_dir="", second=b, second_dir="", group="excluded",
                        place=place, unit=None, not_writable=reason, verdict=None))
    return out


# ---- configs -----------------------------------------------------------------------------------------------------

ROOTS = ["".join(p) for n in range(1, 5) for p in itertools.product("abc", repeat=n)]
SHORT_ROOTS = ["".join(p) for n in range(1, 3) for p in itertools.product("abc", repeat=n)]
TINY_ROOTS = ["a", "b", "ab", "ba", "aa", "c"]


def rewrite(name, d, letter, target, out, left=None, right=None, width=1):
    if inserts(letter):
        left, right = insertion_env(d, target, left, right)
    if letter == "E":
        return dict(kind="rewrite", name=name, dir=d, lhs=[target], subs=[(list(out), left, right)])
    if letter == "M":
        return dict(kind="rewrite", name=name, dir=d, lhs=list(target), subs=[([out], left, right)])
    lhs = [] if inserts(letter) else [target] * width
    rhs = ([] if letter == "D" else [out] * width if letter == "C" else
           [target] * STEPS[letter]["widths"][0] if inserts(letter) else [target])
    return dict(kind="rewrite", name=name, dir=d, lhs=lhs, subs=[(rhs, left, right)])


def insertion_env(d, inserted, left, right):
    """An iterative insertion runs for ever (InfiniteLoopException, or a crash right to left) unless its environment
    is behind the scan and is not the inserted sound, so that is the only shape used; simultaneous takes any."""
    if d == "M":
        return left, right
    env = (left or right) if d == "L" else (right or left)
    env = env or "#"
    if env == inserted:
        env = "c" if inserted == "b" else "b"
    return (env, None) if d == "L" else (None, env)


def produced(letter, target, out):
    """The sound a rewrite step leaves behind."""
    return None if letter == "D" else target if inserts(letter) else out


def swap(name, d, pair):
    return dict(kind="metathesis", name=name, dir=d, pair=pair)


def pair_specs(a, b):
    """(target, out, left, right) x 2 for two rewrite steps; a is applied first."""
    base = [
        (("a", None, None), ("b", None, None)),
        (("a", None, None), ("a", None, None)),
        (("a", None, None), ("b", "a", None)),
        (("a", None, None), ("b", None, "a")),
        (("a", "b", None), ("b", None, None)),
        (("a", None, "b"), ("b", None, None)),
        (("a", "b", "a"), ("a", "a", "c")),  # each needs the other's sound
        (("a", "b", None), ("a", None, "c")),
        (("a", "b", None), ("a", "b", None)),
        (("a", None, "#"), ("a", None, "#")),
        (("a", None, "b"), ("b", "a", None)),
    ]
    specs = []
    for (t1, l1, r1), (t2, l2, r2) in base:
        for o1 in (["d", "b"] if a == "C" else ["d"]):
            specs.append(((t1, o1, l1, r1), (t2, "d" if b != "C" or t2 != "d" else "c", l2, r2)))
    p = produced(a, "a", "d")
    if p and p != "a":
        for t2, l2, r2 in [(p, None, None), ("b", p, None), ("b", None, p)]:
            specs.append((("a", "d", None, None), (t2, "c", l2, r2)))
    return specs


def em_targets(letter):
    """(target, out) variants for E (gemination + breaking) and M (identical + distinct pair)."""
    if letter == "E":
        return [("a", "dd"), ("a", "db"), ("b", "dd")]
    return [("aa", "d"), ("ab", "d")]


def em_pair_specs(a, b):
    """Lean (target, out, left, right) x 2 specs when E or M is one of two rewrite steps; a is applied first."""
    def default_variants(letter):
        if letter == "E":
            return [("a", "dd"), ("a", "db")]
        if letter == "M":
            return [("aa", "d"), ("ab", "d")]
        if letter == "C":
            return [("a", "d"), ("b", "d")]
        return [("a", "d")] if letter != "D" else [("a", None)]

    base_envs = [
        ((None, None), (None, None)),
        ((None, None), ("a", None)),
        ((None, None), (None, "a")),
        (("b", None), (None, None)),
        ((None, "b"), (None, None)),
        ((None, "#"), (None, "#")),
    ]
    specs = []
    for (t1, o1) in default_variants(a):
        for (t2, o2) in default_variants(b):
            for (l1, r1), (l2, r2) in base_envs:
                specs.append(((t1, o1, l1, r1), (t2, o2, l2, r2)))
    # cross-step feeding & inside cases
    if a == "E":
        if b == "E":
            specs += [(("a", "dd", None, None), ("d", "bb", None, None)),
                      (("a", "db", None, None), ("d", "cc", None, None))]
        elif b == "M":
            specs += [(("a", "dd", None, None), ("dd", "c", None, None)),
                      (("a", "db", None, None), ("db", "c", None, None)),
                      (("a", "db", None, None), ("bb", "c", None, None))]
        elif b == "C":
            specs += [(("a", "dd", None, None), ("d", "c", None, None)),
                      (("a", "db", None, None), ("d", "c", None, "b"))]
        elif b == "D":
            specs += [(("a", "dd", None, None), ("d", None, None, None)),
                      (("a", "db", None, None), ("d", None, None, "b"))]
        elif inserts(b):
            specs += [(("a", "dd", None, None), ("c", None, "d", None)),
                      (("a", "dd", None, None), ("c", None, None, "d")),
                      (("a", "db", None, None), ("c", None, "d", None)),
                      (("a", "db", None, None), ("c", None, None, "b"))]
    elif a == "M":
        if b == "E":
            specs += [(("aa", "d", None, None), ("d", "bb", None, None)),
                      (("ab", "d", None, None), ("d", "bb", None, None)),
                      (("ab", "d", None, None), ("d", "bc", None, None))]
        elif b == "M":
            specs += [(("aa", "d", None, None), ("db", "c", None, None)),
                      (("ab", "d", None, None), ("da", "c", None, None))]
        elif b == "C":
            specs += [(("aa", "d", None, None), ("d", "c", None, None)),
                      (("ab", "d", None, None), ("d", "c", None, None)),
                      (("ab", "d", None, None), ("b", "c", "d", None))]
        elif b == "D":
            specs += [(("aa", "d", None, None), ("d", None, None, None)),
                      (("ab", "d", None, None), ("d", None, None, None)),
                      (("ab", "d", None, None), ("b", None, "d", None))]
        elif inserts(b):
            specs += [(("aa", "d", None, None), ("c", None, "d", None)),
                      (("ab", "d", None, None), ("c", None, None, "d"))]
    else:
        if a == "D" and b == "M":
            specs += [(("c", None, None, None), ("ab", "d", None, None)),
                      (("c", None, None, None), ("aa", "d", None, None))]
        elif a == "C" and b == "E":
            specs += [(("a", "b", None, None), ("b", "dd", None, None)),
                      (("a", "b", None, None), ("b", "dc", None, None))]
        elif a == "C" and b == "M":
            specs += [(("a", "b", None, None), ("bb", "d", None, None)),
                      (("a", "d", None, None), ("db", "c", None, None))]
        elif inserts(a) and b == "E":
            specs += [(("a", None, None, "b"), ("a", "dd", None, None)),
                      (("b", None, "a", None), ("b", "dd", None, None))]
        elif inserts(a) and b == "M":
            specs += [(("a", None, None, "b"), ("ab", "d", None, None)),
                      (("a", None, "a", None), ("aa", "d", None, None))]
    return specs


def rule_vs_morph(letter, shape_count):
    """(target, out, left, right) for the rule beside a morphological step."""
    envs = [(None, None), ("a", None), (None, "a"), ("b", None), (None, "b"), ("#", None), (None, "#")]
    if letter in ("E", "M"):
        return [(t, o, l, r) for t, o in em_targets(letter) for l, r in envs]
    return [(t, o, l, r) for t in "ab" for o in (["d"] if letter != "C" else ["d", "b" if t == "a" else "a"]) for l, r in envs]


def co_id(level, spec):
    """Map ("root", r) or ("affix", name) to the MorphemeCoOccurrenceRule or AllomorphCoOccurrenceRule XML id."""
    kind, name = spec
    if kind == "root":
        return ("e_" if level == "morpheme" else "a_") + name
    return name if level == "morpheme" else name + "s"


def cooccur_configs(unit):
    """Build configs for one (O, -, second, dir, cooccur) unit across both levels and all five adjacencies."""
    b, db = unit[2], unit[3]
    out, seen = [], set()

    def add_all(phon, morph, roots, targets, steps=()):
        for primary, other in targets:
            for level in ("morpheme", "allomorph"):
                for adj in COOCCUR_ADJS:
                    rule = dict(level=level, primary=co_id(level, primary), others=[co_id(level, other)], adj=adj)
                    cfg = dict(roots=roots, phon=list(phon), morph=list(morph), rule_first=False,
                               steps=list(steps), cooccur=[rule])
                    key = repr(cfg)
                    if key not in seen:
                        seen.add(key)
                        out.append(cfg)

    r4 = ["a", "b", "ab", "ba"]
    if b == "D":
        # deletes entire suffix M0, deletes entire root a, deletes prefix M0, deletes intervening affix M1, boundary del
        add_all([rewrite("P1", db, "D", "a", None)], [("M0", "suf:a")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "D", "a", None)], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "D", "a", None)], [("M0", "pre:a")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "D", "a", None)], [("M0", "suf:b"), ("M1", "suf:a")], ["b", "ab"],
                [(("root", "b"), ("affix", "M0"))], ["M0", "M1", "P1"])
        add_all([rewrite("P1", db, "D", "a", None, None, "b")], [("M0", "suf:b")], r4,
                [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
    elif b == "I":
        add_all([rewrite("P1", db, "I", "c", None, "a", "b")], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "I", "c", None, "a", "b")], [("M0", "pre:a")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "I", "a", None, "b", "b")], [("M0", "suf:b")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
    elif b == "C":
        add_all([rewrite("P1", db, "C", "a", "d")], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "C", "b", "d")], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "C", "a", "b")], [("M0", "pre:a")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "C", "a", "c", None, "b")], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
    elif b == "E":
        add_all([rewrite("P1", db, "E", "a", "dd")], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "E", "b", "dd")], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "E", "a", "db")], [("M0", "pre:a")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
    elif b == "M":
        rm = ["a", "b", "aa", "ab", "ba"]
        add_all([rewrite("P1", db, "M", "aa", "d")], [("M0", "suf:b")], rm, [(("root", "aa"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "M", "ab", "d")], [("M0", "suf:b")], rm, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([rewrite("P1", db, "M", "ab", "d")], [("M0", "pre:a")], rm, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
    elif b == "S":
        add_all([swap("P1", db, ("a", "b"))], [("M0", "suf:b")], r4, [(("root", "a"), ("affix", "M0"))], ["M0", "P1"])
        add_all([swap("P1", db, ("a", "b"))], [("M0", "pre:a")], r4, [(("root", "b"), ("affix", "M0"))], ["M0", "P1"])
        add_all([swap("P1", db, ("b", "c"))], [("M0", "suf:c")], ["b", "ab", "bc"], [(("root", "ab"), ("affix", "M0"))], ["M0", "P1"])
    elif b == "A":
        ra = ["a", "b"]
        add_all([], [("M0", "suf:b"), ("M1", "suf:a")], ra,
                [(("root", "a"), ("affix", "M0")), (("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
        add_all([], [("M0", "pre:a"), ("M1", "pre:b")], ra,
                [(("root", "b"), ("affix", "M0")), (("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
        add_all([], [("M0", "suf:b"), ("M1", "pre:b")], ra, [(("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
    elif b == "X":
        rx = ["ab", "ba"]
        add_all([], [("M0", "suf:b"), ("M1", "inf:c")], rx,
                [(("affix", "M1"), ("root", "ab")), (("root", "ab"), ("affix", "M1")),
                 (("root", "ab"), ("affix", "M0")), (("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
        add_all([], [("M0", "pre:a"), ("M1", "inf:c")], rx,
                [(("root", "ab"), ("affix", "M0")), (("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
    elif b == "R":
        rr = ["a", "ab"]
        for shape in STEPS["R"]["shapes"]:
            add_all([], [("M0", "suf:b"), ("M1", shape)], rr, [(("root", "ab"), ("affix", "M1"))], ["M0", "M1"])
        add_all([], [("M0", "suf:b"), ("M1", "red:full")], rr,
                [(("root", "ab"), ("affix", "M0")), (("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
        add_all([], [("M0", "pre:a"), ("M1", "red:full")], rr, [(("root", "ab"), ("affix", "M0"))], ["M0", "M1"])
        add_all([], [("M0", "pre:a"), ("M1", "red:first")], rr, [(("affix", "M0"), ("affix", "M1"))], ["M0", "M1"])
    elif b == "K":
        rk = ["a", "b"]
        for shape in STEPS["K"]["shapes"]:
            add_all([], [("M1", shape)], rk, [(("root", "a"), ("root", "b"))], ["M1"])
            for m0 in ("suf:c", "pre:c"):
                add_all([], [("M0", m0), ("M1", shape)], rk, [(("root", "a"), ("affix", "M0"))], ["M0", "M1"])
    return out


def template_configs(unit):
    """Build configs for one (T, -, second, dir, template) unit across all four final/optional modes."""
    b, db = unit[2], unit[3]
    out, seen = [], set()

    def add_modes(phon, morph, roots, steps=(), follow=None):
        for mode in TEMPLATE_MODES:
            fin_s, opt_s = mode.split(":")
            is_final, is_opt = fin_s == "final", opt_s == "optional"
            tpl = dict(final=is_final, optional=is_opt, slot_rules=["M0"])
            cfg = dict(roots=roots, phon=list(phon), morph=list(morph), rule_first=False,
                       steps=list(steps), template=tpl)
            key = repr(cfg)
            if key not in seen:
                seen.add(key)
                out.append(cfg)
            # For non-final templates, also include a following POS-changing plain rule so feeding is tested alongside blocking
            if not is_final and follow is not None:
                tpl2 = dict(tpl, follow_pos="n")
                cfg2 = dict(roots=roots, phon=list(phon), morph=list(morph) + [follow], rule_first=False,
                            steps=list(steps) + [follow[0]], template=tpl2)
                key2 = repr(cfg2)
                if key2 not in seen:
                    seen.add(key2)
                    out.append(cfg2)

    r4 = ["a", "b", "ab", "ba"]
    if b == "D":
        add_modes([rewrite("P1", db, "D", "a", None)], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "D", "a", None, None, "b")], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "D", "a", None)], [("M0", "pre:a")], r4, ["M0", "P1"], ("M2", "suf:c"))
    elif b == "I":
        add_modes([rewrite("P1", db, "I", "c", None, "a", "b")], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "I", "c", None, "a", "b")], [("M0", "pre:a")], r4, ["M0", "P1"], ("M2", "suf:c"))
    elif b == "C":
        add_modes([rewrite("P1", db, "C", "a", "d")], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "C", "a", "c", None, "b")], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "C", "b", "d")], [("M0", "pre:a")], r4, ["M0", "P1"], ("M2", "suf:c"))
    elif b == "E":
        add_modes([rewrite("P1", db, "E", "a", "dd")], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "E", "b", "db")], [("M0", "pre:a")], r4, ["M0", "P1"], ("M2", "suf:c"))
    elif b == "M":
        rm = ["a", "b", "aa", "ab", "ba"]
        add_modes([rewrite("P1", db, "M", "aa", "d")], [("M0", "suf:b")], rm, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([rewrite("P1", db, "M", "ab", "d")], [("M0", "suf:b")], rm, ["M0", "P1"], ("M2", "suf:c"))
    elif b == "S":
        add_modes([swap("P1", db, ("a", "b"))], [("M0", "suf:b")], r4, ["M0", "P1"], ("M2", "suf:c"))
        add_modes([swap("P1", db, ("a", "b"))], [("M0", "pre:a")], r4, ["M0", "P1"], ("M2", "suf:c"))
    elif b == "A":
        ra = ["a", "b"]
        add_modes([], [("M0", "suf:b"), ("M1", "suf:a")], ra, ["M0", "M1"], ("M2", "suf:c"))
        add_modes([], [("M0", "pre:a"), ("M1", "pre:b")], ra, ["M0", "M1"], ("M2", "suf:c"))
    elif b == "X":
        rx = ["ab", "ba"]
        add_modes([], [("M0", "suf:b"), ("M1", "inf:c")], rx, ["M0", "M1"], ("M2", "suf:c"))
        add_modes([], [("M0", "pre:a"), ("M1", "inf:c")], rx, ["M0", "M1"], ("M2", "suf:c"))
    elif b == "R":
        rr = ["a", "ab"]
        for shape in STEPS["R"]["shapes"]:
            add_modes([], [("M0", "suf:b"), ("M1", shape)], rr, ["M0", "M1"], ("M2", "suf:c"))
        add_modes([], [("M0", "pre:a"), ("M1", "red:full")], rr, ["M0", "M1"], ("M2", "suf:c"))
    elif b == "K":
        rk = ["a", "b"]
        for shape in STEPS["K"]["shapes"]:
            add_modes([], [("M0", "suf:b"), ("M1", shape)], rk, ["M0", "M1"], ("M2", "suf:c"))
            add_modes([], [("M0", "pre:a"), ("M1", shape)], rk, ["M0", "M1"], ("M2", "suf:c"))
    return out


def feature_configs(unit):
    """Build FieldWorks-writable MPR/exception feature configs for one (F, -, second, dir, feature) unit."""
    b, db = unit[2], unit[3]
    out, seen = [], set()

    def add(phon, morph, roots, steps, gate, feat_cfg):
        cfg = dict(roots=roots, phon=list(phon), morph=list(morph), rule_first=False,
                   steps=list(steps), feature=feat_cfg, gate=gate)
        key = repr(cfg)
        if key not in seen:
            seen.add(key)
            out.append(cfg)

    def make_feat(match_type, features=("f1", "f2"), root_features=None, morph_out=None,
                  morph_req=None, comp_head_prod=None, comp_nonhead_prod=None):
        return dict(
            features=list(features),
            match_type=match_type,
            group_name="exceptionFeatures" if match_type == "all" else "inflClasses",
            root_features=dict(root_features or {}),
            morph_out=dict(morph_out or {}),
            morph_req=dict(morph_req or {}),
            comp_head_prod=list(comp_head_prod) if comp_head_prod else None,
            comp_nonhead_prod=list(comp_nonhead_prod) if comp_nonhead_prod else None,
        )

    def phon_rule(t, o=None, l=None, r=None, req_mpr=None, excl_mpr=None):
        pr = rewrite("P1", db, b, t, o, l, r)
        if req_mpr:
            pr["req_mpr"] = list(req_mpr)
        if excl_mpr:
            pr["excl_mpr"] = list(excl_mpr)
        return pr

    r4 = ["a", "b", "ab", "ba", "aba"]
    # For matchType="all" (exceptionFeatures), root "ab" carries both f1 and f2 so a-targeted and ab-targeted rules fire.
    # For matchType="any" (inflClasses), ADR 0004 allows at most one inflection class feature per LexicalEntry.
    rf_by_mt = {
        "all": {"a": ["f1"], "ab": ["f1", "f2"], "ba": ["f2"], "b": [], "aba": []},
        "any": {"a": ["f1"], "ab": ["f2"], "ba": [], "b": [], "aba": []},
    }
    if STEPS[b]["kind"] == "rewrite":
        specs = {
            "D": ("a", None, None, None),
            "I": ("c", None, "a", "b"),
            "C": ("a", "d", None, None),
            "E": ("a", "dd", None, None),
            "M": ("ab", "d", None, None),
        }
        t, o, l, r = specs[b]
        roots = ["a", "b", "aa", "ab", "ba", "aba"] if b == "M" else r4
        for mt in FEATURE_MATCH_TYPES:
            rf = dict(rf_by_mt[mt])
            if b == "M":
                rf["aa"] = ["f1", "f2"] if mt == "all" else ["f1"]
            # phon_req: root-borne features AND affix-borne MorphologicalOutput MPRFeatures
            add([phon_rule(t, o, l, r, req_mpr=["f1", "f2"])], [("M0", "suf:b")], roots, ["M0", "P1"],
                "phon_req", make_feat(mt, root_features=rf))
            add([phon_rule(t, o, l, r, req_mpr=["f1"])], [("M0", "suf:b")], roots, ["M0", "P1"],
                "phon_req", make_feat(mt, features=("f1",), morph_out={"M0": ["f1"]}))
            # phon_excl: root-borne features AND affix-borne MorphologicalOutput MPRFeatures
            add([phon_rule(t, o, l, r, excl_mpr=["f1", "f2"])], [("M0", "suf:b")], roots, ["M0", "P1"],
                "phon_excl", make_feat(mt, root_features=rf))
            add([phon_rule(t, o, l, r, excl_mpr=["f1"])], [("M0", "suf:b")], roots, ["M0", "P1"],
                "phon_excl", make_feat(mt, features=("f1",), morph_out={"M0": ["f1"]}))
            # morph_req: root-borne features gating M0 requiredMPRFeatures
            add([phon_rule(t, o, l, r)], [("M0", "suf:b")], roots, ["M0", "P1"],
                "morph_req", make_feat(mt, root_features=rf, morph_req={"M0": ["f1", "f2"]}))
            add([phon_rule(t, o, l, r)], [("M0", "pre:a")], roots, ["M0", "P1"],
                "morph_req", make_feat(mt, features=("f1",), root_features={"a": ["f1"], "ab": ["f1"]}, morph_req={"M0": ["f1"]}))
    elif b == "S":
        for mt in FEATURE_MATCH_TYPES:
            add([swap("P1", db, ("a", "b"))], [("M0", "suf:b")], r4, ["M0", "P1"],
                "morph_req", make_feat(mt, root_features=rf_by_mt[mt], morph_req={"M0": ["f1", "f2"]}))
            add([swap("P1", db, ("a", "b"))], [("M0", "pre:a")], r4, ["M0", "P1"],
                "morph_req", make_feat(mt, features=("f1",), root_features={"a": ["f1"], "ab": ["f1"]}, morph_req={"M0": ["f1"]}))
    elif b == "A":
        ra = ["a", "b", "c"]
        rf_a = {"all": {"a": ["f1", "f2"], "b": ["f1"], "c": ["f2"]},
                "any": {"a": ["f1"], "b": ["f2"], "c": []}}
        for mt in FEATURE_MATCH_TYPES:
            add([], [("M0", "suf:b"), ("M1", "suf:a")], ra, ["M0", "M1"],
                "morph_req", make_feat(mt, root_features=rf_a[mt], morph_req={"M1": ["f1", "f2"]}))
            add([], [("M0", "pre:a"), ("M1", "suf:b")], ra, ["M0", "M1"],
                "morph_req", make_feat(mt, root_features={"a": ["f2"], "c": []}, morph_out={"M0": ["f1"]}, morph_req={"M1": ["f1", "f2"]}))
    elif b == "X":
        rx = ["ab", "ba", "bc"]
        rf_x = {"all": {"ab": ["f1", "f2"], "ba": ["f1"], "bc": ["f2"]},
                "any": {"ab": ["f1"], "ba": ["f2"], "bc": []}}
        for mt in FEATURE_MATCH_TYPES:
            add([], [("M0", "suf:b"), ("M1", "inf:c")], rx, ["M0", "M1"],
                "morph_req", make_feat(mt, root_features=rf_x[mt], morph_req={"M1": ["f1", "f2"]}))
            add([], [("M0", "pre:a"), ("M1", "inf:c")], rx, ["M0", "M1"],
                "morph_req", make_feat(mt, root_features={"ab": ["f2"]}, morph_out={"M0": ["f1"]}, morph_req={"M1": ["f1", "f2"]}))
    elif b == "R":
        rr = ["a", "ab", "ba"]
        rf_r = {"all": {"a": ["f1"], "ab": ["f1", "f2"], "ba": ["f2"]},
                "any": {"a": ["f1"], "ab": ["f2"], "ba": []}}
        for mt in FEATURE_MATCH_TYPES:
            for shape in STEPS["R"]["shapes"]:
                add([], [("M0", "suf:b"), ("M1", shape)], rr, ["M0", "M1"],
                    "morph_req", make_feat(mt, root_features=rf_r[mt], morph_req={"M1": ["f1", "f2"]}))
            add([], [("M0", "pre:a"), ("M1", "red:full")], rr, ["M0", "M1"],
                "morph_req", make_feat(mt, root_features={"a": ["f2"]}, morph_out={"M0": ["f1"]}, morph_req={"M1": ["f1", "f2"]}))
    elif b == "K":
        rk = ["a", "b", "c"]
        rf_k = {"all": {"a": ["f1"], "b": ["f1", "f2"], "c": ["f2"]},
                "any": {"a": ["f1"], "b": ["f2"], "c": []}}
        for shape in STEPS["K"]["shapes"]:
            # FieldWorks writes headProdRestrictionsMprFeatures / nonHeadProdRestrictionsMprFeatures for production restrictions (matchType="all").
            add([], [("M1", shape)], rk, ["M1"],
                "morph_req", make_feat("all", root_features=rf_k["all"], comp_head_prod=["f1", "f2"]))
            add([], [("M1", shape)], rk, ["M1"],
                "morph_req", make_feat("all", root_features=rf_k["all"], comp_nonhead_prod=["f1", "f2"]))
            add([], [("M0", "suf:b"), ("M1", shape)], ["a", "b"], ["M0", "M1"],
                "morph_req", make_feat("all", features=("f1",), root_features={"a": []}, morph_out={"M0": ["f1"]}, comp_head_prod=["f1"]))
            # For inflClasses (matchType="any"), gate derivational M0 feeding compound M1 (at most one class per entry).
            add([], [("M0", "suf:b"), ("M1", shape)], rk, ["M0", "M1"],
                "morph_req", make_feat("any", root_features=rf_k["any"], morph_req={"M0": ["f1", "f2"]}))
            add([], [("M0", "pre:a"), ("M1", shape)], rk, ["M0", "M1"],
                "morph_req", make_feat("any", features=("f1",), root_features={"a": ["f1"], "b": []}, morph_req={"M0": ["f1"]}))
    return out


def truncate_configs(unit):
    """Build FieldWorks-writable truncation configs for one (U, -, second, dir, truncate) unit across both modes."""
    b, db = unit[2], unit[3]
    out, seen = [], set()

    def add_modes(phon, morph_rest, roots, steps_rest):
        for mode in TRUNCATE_MODES:
            cfg = dict(roots=roots, phon=list(phon), morph=[("M0", mode)] + list(morph_rest), rule_first=False,
                       steps=["M0"] + list(steps_rest), truncate=dict(mode=mode))
            key = repr(cfg)
            if key not in seen:
                seen.add(key)
                out.append(cfg)

    r_base = ["ab", "ba", "aba", "aab", "abb"]
    if b == "D":
        add_modes([rewrite("P1", db, "D", "a", None)], [], r_base, ["P1"])
        add_modes([rewrite("P1", db, "D", "a", None, None, "b")], [], r_base, ["P1"])
        add_modes([rewrite("P1", db, "D", "a", None, "#", None)], [], ["ab", "ba", "aab", "aba"], ["P1"])
        add_modes([rewrite("P1", db, "D", "a", None, None, "#")], [], ["ab", "ba", "abb", "aba"], ["P1"])
    elif b == "I":
        add_modes([rewrite("P1", db, "I", "c", None, "a", "b")], [], r_base, ["P1"])
        add_modes([rewrite("P1", db, "I", "c", None, "b", "a")], [], ["ab", "ba", "aba", "bab"], ["P1"])
    elif b == "C":
        add_modes([rewrite("P1", db, "C", "a", "d")], [], r_base, ["P1"])
        add_modes([rewrite("P1", db, "C", "a", "c", None, "b")], [], r_base, ["P1"])
        add_modes([rewrite("P1", db, "C", "a", "c", "#", None)], [], ["ab", "ba", "aab", "aba"], ["P1"])
        add_modes([rewrite("P1", db, "C", "b", "d", None, "#")], [], ["ab", "ba", "bab", "aba"], ["P1"])
    elif b == "E":
        add_modes([rewrite("P1", db, "E", "a", "dd")], [], r_base, ["P1"])
        add_modes([rewrite("P1", db, "E", "b", "db")], [], r_base, ["P1"])
    elif b == "M":
        rm = ["ab", "ba", "aa", "aab", "aba", "abb", "aaa"]
        add_modes([rewrite("P1", db, "M", "aa", "d")], [], rm, ["P1"])
        add_modes([rewrite("P1", db, "M", "ab", "d")], [], rm, ["P1"])
    elif b == "S":
        add_modes([swap("P1", db, ("a", "b"))], [], ["ab", "ba", "aba", "aab", "abb"], ["P1"])
        add_modes([swap("P1", db, ("b", "c"))], [], ["bc", "abc", "bca", "bbc"], ["P1"])
    elif b == "A":
        for m1 in ("suf:b", "pre:a", "suf:ab", "pre:ba"):
            add_modes([], [("M1", m1)], ["ab", "ba", "aba"], ["M1"])
    elif b == "X":
        for m1 in ("inf:c", "inf:ab"):
            add_modes([], [("M1", m1)], ["ab", "ba", "aba", "abc"], ["M1"])
    elif b == "R":
        for m1 in STEPS["R"]["shapes"]:
            add_modes([], [("M1", m1)], ["ab", "ba", "abc"], ["M1"])
    elif b == "K":
        for m1 in STEPS["K"]["shapes"]:
            add_modes([], [("M1", m1)], ["ab", "ba"], ["M1"])
    return out


def stratum_configs(unit):
    """Build FieldWorks-writable Morphology/Clitics/Surface configs for one (L, -, second, dir, stratum) unit."""
    b, db = unit[2], unit[3]
    out, seen = [], set()

    def add_modes(phon, morph_rest, roots, steps_rest):
        for mode in STRATUM_MODES:
            m0_shape = "suf:b" if mode == "clitic:enclitic" else "pre:a"
            cfg = dict(roots=roots, phon=list(phon), morph=[("M0", m0_shape)] + list(morph_rest), rule_first=False,
                       steps=["M0"] + list(steps_rest), stratum=dict(mode=mode, clitic_rule="M0"))
            key = repr(cfg)
            if key not in seen:
                seen.add(key)
                out.append(cfg)

    r4 = ["a", "b", "ab", "ba", "aba"]
    if b == "D":
        # rule fires on root AND would interact with clitic segment if clitic were on Morphology
        add_modes([rewrite("P1", db, "D", "a", None)], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "D", "b", None)], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "D", "a", None, None, "b")], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "D", "b", None, "a", None)], [], r4, ["P1"])
    elif b == "I":
        add_modes([rewrite("P1", db, "I", "c", None, "a", "b")], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "I", "c", None, "b", "a")], [], ["ab", "ba", "aba", "bab"], ["P1"])
    elif b == "C":
        add_modes([rewrite("P1", db, "C", "a", "d")], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "C", "b", "d")], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "C", "a", "c", None, "b")], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "C", "b", "c", "a", None)], [], r4, ["P1"])
    elif b == "E":
        add_modes([rewrite("P1", db, "E", "a", "dd")], [], r4, ["P1"])
        add_modes([rewrite("P1", db, "E", "b", "dd")], [], r4, ["P1"])
    elif b == "M":
        rm = ["a", "b", "aa", "ab", "ba", "aba"]
        add_modes([rewrite("P1", db, "M", "aa", "d")], [], rm, ["P1"])
        add_modes([rewrite("P1", db, "M", "ab", "d")], [], rm, ["P1"])
    elif b == "S":
        add_modes([swap("P1", db, ("a", "b"))], [], r4, ["P1"])
        add_modes([swap("P1", db, ("b", "c"))], [], ["b", "bc", "abc", "ab"], ["P1"])
    elif b == "A":
        for m1 in ("suf:a", "pre:b", "suf:ab", "pre:ba"):
            add_modes([], [("M1", m1)], ["a", "b", "ab"], ["M1"])
    elif b == "X":
        for m1 in ("inf:c", "inf:ab"):
            add_modes([], [("M1", m1)], ["ab", "ba", "abc"], ["M1"])
    elif b == "R":
        for m1 in STEPS["R"]["shapes"]:
            add_modes([], [("M1", m1)], ["a", "ab"], ["M1"])
    elif b == "K":
        for m1 in STEPS["K"]["shapes"]:
            add_modes([], [("M1", m1)], ["a", "b"], ["M1"])
    return out


SPELLING_DEFS = {
    "accent": dict(
        mode="accent",
        segments=[
            ("c_a", "a", "PPPP"),
            ("c_e", "e", "PPPM"),
            ("c_u", "u", "PPMP"),
            ("c_n", "n", "PPMM"),
            ("c_aa", "á", "PMPP"),
            ("c_ee", "é", "PMPM"),
            ("c_uu", "ú", "PMMP"),
            ("c_nn", "ñ", "PMMM"),
            ("c_b", "b", "MPPP"),
            ("c_c", "c", "MPPM"),
            ("c_d", "d", "MPMP"),
        ],
        bare_segments=[
            ("c_a", "a", "PPPP"),
            ("c_e", "e", "PPPM"),
            ("c_u", "u", "PPMP"),
            ("c_n", "n", "PPMM"),
            ("c_aa", "p", "PMPP"),
            ("c_ee", "t", "PMPM"),
            ("c_uu", "k", "PMMP"),
            ("c_nn", "m", "PMMM"),
            ("c_b", "b", "MPPP"),
            ("c_c", "c", "MPPM"),
            ("c_d", "d", "MPMP"),
        ],
        bare_map={"á": "p", "é": "t", "ú": "k", "ñ": "m"},
    ),
    "digraph": dict(
        mode="digraph",
        segments=[
            ("c_au", "au", "PPPP"),
            ("c_ch", "ch", "PPPM"),
            ("c_a", "a", "PPMP"),
            ("c_u", "u", "PPMM"),
            ("c_c", "c", "PMPP"),
            ("c_h", "h", "PMPM"),
            ("c_n", "n", "PMMP"),
            ("c_uu", "ú", "PMMM"),
            ("c_d", "d", "MPPP"),
        ],
        bare_segments=[
            ("c_au", "p", "PPPP"),
            ("c_ch", "t", "PPPM"),
            ("c_a", "a", "PPMP"),
            ("c_u", "u", "PPMM"),
            ("c_c", "c", "PMPP"),
            ("c_h", "h", "PMPM"),
            ("c_n", "n", "PMMP"),
            ("c_uu", "k", "PMMM"),
            ("c_d", "d", "MPPP"),
        ],
        bare_map={"au": "p", "ch": "t", "ú": "k"},
    ),
    "featureless": dict(
        mode="featureless",
        segments=[
            ("c_a", "a", "PP"),
            ("c_b", "b", "PM"),
            ("c_c", "c", "MP"),
            ("c_d", "d", "MM"),
            ("c_q", "q", None),
            ("c_g", "g", None),
        ],
        bare_segments=[
            ("c_a", "a", "PPP"),
            ("c_b", "b", "PPM"),
            ("c_c", "c", "PMP"),
            ("c_d", "d", "PMM"),
            ("c_q", "q", "MPP"),
            ("c_g", "g", "MPM"),
        ],
        bare_map={},
    ),
}


def sp_rewrite(name, d, lhs, rhs, left=None, right=None):
    """Rewrite rule dict taking explicit lists of segment reps (safe for digraphs like 'au')."""
    return dict(kind="rewrite", name=name, dir=d, lhs=list(lhs), subs=[(list(rhs), left, right)])


def spelling_configs(unit):
    """Build FieldWorks-writable spelling configs (accent, digraph, featureless) for one (W, -, second, dir, spelling) unit."""
    b, db = unit[2], unit[3]
    out, seen = [], set()

    def add(mode, phon, morph, roots, steps):
        cfg = dict(roots=list(roots), phon=list(phon), morph=list(morph), rule_first=False,
                   steps=list(steps), spelling=SPELLING_DEFS[mode])
        key = repr(cfg)
        if key not in seen:
            seen.add(key)
            out.append(cfg)

    def ins_env(d, inserted, env):
        return insertion_env(d, inserted, env, None if d == "M" else env)

    # ---- accent (precomposed á, é, ú, ñ alongside base ASCII a, e, u, n) ----
    if b == "D":
        add("accent", [sp_rewrite("P1", db, ["á"], [])], [], ["ná", "áñ", "ané", "úá", "na"], ["P1"])
        add("accent", [sp_rewrite("P1", db, ["a"], [], right="é")], [], ["aé", "naé", "náé", "bae"], ["P1"])
        add("accent", [sp_rewrite("P1", db, ["ñ"], [], right="a")], [], ["ña", "aña", "ñá", "ana"], ["P1"])
    elif b == "I":
        l, r = ins_env(db, "é", "ñ")
        add("accent", [sp_rewrite("P1", db, [], ["é"], l, r)], [], ["ñá", "áñ", "nañ", "aña"], ["P1"])
        l2, r2 = ins_env(db, "a", "ú")
        add("accent", [sp_rewrite("P1", db, [], ["a"], l2, r2)], [], ["éú", "úé", "néú", "aé"], ["P1"])
    elif b == "C":
        add("accent", [sp_rewrite("P1", db, ["á"], ["a"])], [], ["ná", "áñ", "aná", "na"], ["P1"])
        add("accent", [sp_rewrite("P1", db, ["a"], ["á"])], [], ["na", "an", "ñan", "ná"], ["P1"])
        add("accent", [sp_rewrite("P1", db, ["ñ"], ["n"], left="é")], [], ["éñ", "néñ", "aéñ", "añ"], ["P1"])
    elif b == "E":
        add("accent", [sp_rewrite("P1", db, ["á"], ["é", "á"])], [], ["ná", "áñ", "na"], ["P1"])
        add("accent", [sp_rewrite("P1", db, ["ñ"], ["n", "n"])], [], ["ñá", "añ", "an"], ["P1"])
    elif b == "M":
        add("accent", [sp_rewrite("P1", db, ["a", "é"], ["ú"])], [], ["aé", "naé", "áé", "ae"], ["P1"])
        add("accent", [sp_rewrite("P1", db, ["á", "ñ"], ["ñ"])], [], ["áñ", "náñ", "añ"], ["P1"])
    elif b == "S":
        add("accent", [swap("P1", db, ("á", "n"))], [], ["án", "ná", "bán", "an"], ["P1"])
        add("accent", [swap("P1", db, ("ñ", "é"))], [], ["ñé", "éñ", "añé", "ne"], ["P1"])
    elif b == "A":
        add("accent", [], [("M1", "suf:á")], ["na", "añ", "eñ", "ú"], ["M1"])
        add("accent", [], [("M1", "pre:ñ")], ["á", "é", "a", "an"], ["M1"])
        add("accent", [], [("M1", "suf:éñ")], ["ná", "a", "un"], ["M1"])
    elif b == "X":
        add("accent", [], [("M1", "inf:á")], ["nñ", "ae", "ún", "na"], ["M1"])
        add("accent", [], [("M1", "inf:ñ")], ["áé", "an", "un"], ["M1"])
    elif b == "R":
        for shape in STEPS["R"]["shapes"]:
            add("accent", [], [("M1", shape)], ["ná", "ñé", "úñ", "añ"], ["M1"])
    elif b == "K":
        for shape in STEPS["K"]["shapes"]:
            add("accent", [], [("M1", shape)], ["ná", "ñé", "ú"], ["M1"])

    # ---- digraph (au, ch alongside a, u, c, h, n, ú, d — includes au + a + ú 'naú'/'aú' for machine#731,
    # plus a plain-digraph config without naú/aú so Machine also exercises digraphs directly) ----
    if b == "D":
        add("digraph", [sp_rewrite("P1", db, ["au"], [])], [], ["nau", "au", "naú", "aú", "chu"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["au"], [])], [], ["nau", "au", "chu", "ch"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["n"], [], right="a")], [], ["nau", "naú", "na", "ach"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["ch"], [])], [], ["ch", "ach", "cha", "naú", "nau"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["h"], [], left="c")], [], ["cah", "ch", "achu"], ["P1"])
    elif b == "I":
        l, r = ins_env(db, "au", "n")
        add("digraph", [sp_rewrite("P1", db, [], ["au"], l, r)], [], ["nú", "ún", "naú", "nau"], ["P1"])
        l2, r2 = ins_env(db, "u", "a")
        add("digraph", [sp_rewrite("P1", db, [], ["u"], l2, r2)], [], ["na", "naú", "aú", "ca"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, [], ["u"], l2, r2)], [], ["na", "ca", "ach", "nau"], ["P1"])
        l3, r3 = ins_env(db, "h", "c")
        add("digraph", [sp_rewrite("P1", db, [], ["h"], l3, r3)], [], ["ca", "ac", "ach", "naú"], ["P1"])
    elif b == "C":
        add("digraph", [sp_rewrite("P1", db, ["au"], ["ch"])], [], ["nau", "au", "naú", "aú", "ach"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["au"], ["ch"])], [], ["nau", "au", "ach", "cha"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["ch"], ["d"])], [], ["ach", "cha", "naú", "nau"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["ú"], ["u"], left="a")], [], ["naú", "aú", "nau", "ach"], ["P1"])
    elif b == "E":
        add("digraph", [sp_rewrite("P1", db, ["au"], ["a", "ú"])], [], ["nau", "au", "naú", "ach"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["ch"], ["c", "d"])], [], ["ach", "cha", "naú"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["ch"], ["c", "d"])], [], ["ach", "cha", "nau"], ["P1"])
    elif b == "M":
        add("digraph", [sp_rewrite("P1", db, ["a", "ú"], ["au"])], [], ["naú", "aú", "nau", "ach"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["c", "a"], ["ch"])], [], ["ca", "ach", "naú", "aú"], ["P1"])
        add("digraph", [sp_rewrite("P1", db, ["c", "a"], ["ch"])], [], ["ca", "ach", "nau", "au"], ["P1"])
    elif b == "S":
        add("digraph", [swap("P1", db, ("n", "au"))], [], ["nau", "naú", "aú", "aun"], ["P1"])
        add("digraph", [swap("P1", db, ("n", "au"))], [], ["nau", "aun", "ach", "cha"], ["P1"])
        add("digraph", [swap("P1", db, ("ch", "a"))], [], ["cha", "ach", "naú", "nau"], ["P1"])
        add("digraph", [swap("P1", db, ("a", "ú"))], [], ["aú", "naú", "nau", "úa"], ["P1"])
    elif b == "A":
        add("digraph", [], [("M1", "suf:u")], ["na", "a", "naú", "aú", "nau"], ["M1"])
        add("digraph", [], [("M1", "suf:u")], ["na", "a", "nau", "ch"], ["M1"])
        add("digraph", [], [("M1", "suf:ú")], ["na", "a", "nau", "ach"], ["M1"])
        add("digraph", [], [("M1", "pre:c")], ["ha", "au", "naú", "aú"], ["M1"])
        add("digraph", [], [("M1", "suf:au")], ["n", "a", "naú", "aú"], ["M1"])
        add("digraph", [], [("M1", "suf:ch")], ["na", "a", "naú", "aú"], ["M1"])
    elif b == "X":
        add("digraph", [], [("M1", "inf:au")], ["na", "ch", "naú", "aú"], ["M1"])
        add("digraph", [], [("M1", "inf:au")], ["na", "ch", "au", "ca"], ["M1"])
        add("digraph", [], [("M1", "inf:u")], ["na", "naú", "aú", "ch"], ["M1"])
        add("digraph", [], [("M1", "inf:ch")], ["na", "au", "naú", "aú"], ["M1"])
        add("digraph", [], [("M1", "inf:ú")], ["na", "an", "au", "aú"], ["M1"])
    elif b == "R":
        for shape in STEPS["R"]["shapes"]:
            add("digraph", [], [("M1", shape)], ["au", "aú", "naú", "cha"], ["M1"])
            add("digraph", [], [("M1", shape)], ["au", "nau", "cha", "ach"], ["M1"])
    elif b == "K":
        for shape in STEPS["K"]["shapes"]:
            add("digraph", [], [("M1", shape)], ["naú", "au", "ch"], ["M1"])
            add("digraph", [], [("M1", shape)], ["a", "u", "ú"], ["M1"])

    # ---- featureless (two distinct featureless segments q, g with NO FeatureValue alongside featured a, b, c, d) ----
    if b == "D":
        add("featureless", [sp_rewrite("P1", db, ["q"], [])], [], ["qa", "ga", "aq", "ag", "qg"], ["P1"])
        add("featureless", [sp_rewrite("P1", db, ["a"], [], left="q")], [], ["qa", "ga", "qab", "gab"], ["P1"])
    elif b == "I":
        l, r = ins_env(db, "q", "g")
        add("featureless", [sp_rewrite("P1", db, [], ["q"], l, r)], [], ["ga", "ag", "ab", "ba"], ["P1"])
        l2, r2 = ins_env(db, "d", "q")
        add("featureless", [sp_rewrite("P1", db, [], ["d"], l2, r2)], [], ["qa", "ga", "aq", "ag"], ["P1"])
    elif b == "C":
        add("featureless", [sp_rewrite("P1", db, ["q"], ["d"])], [], ["qa", "ga", "aq", "ag", "qg"], ["P1"])
        add("featureless", [sp_rewrite("P1", db, ["a"], ["q"])], [], ["ab", "ba", "ga", "qa"], ["P1"])
        add("featureless", [sp_rewrite("P1", db, ["a"], ["d"], left="q")], [], ["qa", "ga", "qab", "gab"], ["P1"])
    elif b == "E":
        add("featureless", [sp_rewrite("P1", db, ["q"], ["g", "d"])], [], ["qa", "ga", "aq", "ag"], ["P1"])
        add("featureless", [sp_rewrite("P1", db, ["a"], ["q", "g"])], [], ["ab", "ba", "qa", "ga"], ["P1"])
    elif b == "M":
        add("featureless", [sp_rewrite("P1", db, ["q", "a"], ["d"])], [], ["qa", "ga", "aq", "ag", "qg"], ["P1"])
        add("featureless", [sp_rewrite("P1", db, ["q", "g"], ["d"])], [], ["qg", "gq", "qq", "gg"], ["P1"])
    elif b == "S":
        add("featureless", [swap("P1", db, ("q", "a"))], [], ["qa", "ga", "aq", "ag"], ["P1"])
        add("featureless", [swap("P1", db, ("q", "g"))], [], ["qg", "gq", "qq", "gg"], ["P1"])
    elif b == "A":
        add("featureless", [], [("M1", "suf:q")], ["a", "b", "g", "q"], ["M1"])
        add("featureless", [], [("M1", "pre:g")], ["a", "b", "q", "g"], ["M1"])
    elif b == "X":
        add("featureless", [], [("M1", "inf:q")], ["ab", "ag", "ga", "qg"], ["M1"])
        add("featureless", [], [("M1", "inf:g")], ["ab", "aq", "qa", "qg"], ["M1"])
    elif b == "R":
        for shape in STEPS["R"]["shapes"]:
            add("featureless", [], [("M1", shape)], ["qa", "ga", "qg"], ["M1"])
    elif b == "K":
        for shape in STEPS["K"]["shapes"]:
            add("featureless", [], [("M1", shape)], ["qa", "ga", "qg"], ["M1"])
    return out


def configs(unit):
    a, da, b, db, group = unit
    if group == "cooccur":
        return cooccur_configs(unit)
    if group == "template":
        return template_configs(unit)
    if group == "feature":
        return feature_configs(unit)
    if group == "truncate":
        return truncate_configs(unit)
    if group == "stratum":
        return stratum_configs(unit)
    if group == "spelling":
        return spelling_configs(unit)
    sa, sb = STEPS[a], STEPS[b]
    out, seen = [], set()

    def add(phon=(), morph=(), roots=ROOTS, rule_first=False, steps=()):
        cfg = dict(roots=roots, phon=list(phon), morph=list(morph), rule_first=rule_first, steps=list(steps))
        key = repr(cfg)
        if key not in seen:
            seen.add(key)
            out.append(cfg)

    if group == "stem":
        def stem(phon=(), morph=()):
            add(phon, [("M0", "suf:b"), *morph], STEM_ROOTS + PLAIN_ROOTS, steps=["M0"])
            out[-1]["stem"] = STEM_ROOTS

        if sb["kind"] == "morph":
            for shape in sb["shapes"]:
                stem(morph=[("M1", shape)])
        elif b == "S":
            for pair in sb["pairs"]:
                stem([swap("P1", db, pair)])
        else:
            for t, o, l, r in rule_vs_morph(b, 0):
                for w in sb["widths"]:
                    stem([rewrite("P1", db, b, t, o, l, r, w)])
    elif group == "self":
        if sa["kind"] == "metathesis":
            for pair in sa["pairs"]:
                add([swap("P1", da, pair)], steps=["P1"])
        else:
            envs = [(None, None), ("b", None), (None, "b"), ("a", None), (None, "a"), ("#", None), (None, "#")]
            for l, r in envs:
                if a in ("E", "M"):
                    for t, o in em_targets(a):
                        add([rewrite("P1", da, a, t, o, l, r)], steps=["P1"])
                    continue
                if a != "C":
                    add([rewrite("P1", da, a, "a", None, l, r)], steps=["P1"])
                    continue
                for o in "db":
                    for w in (1, 2):
                        add([rewrite("P1", da, a, "a", o, l, r, w)], steps=["P1"])
                for lhs, rhs in [("aa", "ddd"), ("ab", "dd"), ("aa", "db")]:
                    add([dict(kind="rewrite", name="P1", dir=da, lhs=list(lhs), subs=[(list(rhs), l, r)])], steps=["P1"])
    elif group == "one":
        envs = [("b", None), (None, "b"), ("a", None), (None, "a"), (None, "#"), ("#", None), ("b", "a"), ("a", "c"), (None, None)]
        if "E" in (a, b) or "M" in (a, b):
            envs = [("b", None), (None, "b"), ("a", None), (None, "a"), (None, "#"), ("#", None), (None, None)]
        widths = [2] if "M" in (a, b) else [1] if "E" in (a, b) else ([1, 2] if "C" in (a, b) else [1])
        for (l1, r1), (l2, r2) in itertools.permutations(envs, 2):
            if (l1, r1) == (None, None):  # an unconditioned first subrule leaves the second nothing
                continue
            for w in widths:
                if inserts(a):
                    n = sa["widths"][0]
                    subs = [(["a"] * n, *insertion_env(da, "a", l1, r1)), (["b"] * n, *insertion_env(da, "b", l2, r2))]
                    lhs = []
                elif "M" in (a, b):
                    lhs = ["a", "a"]
                    sub_rhs = lambda x, second: ["d"] if (x == "M" and not second) else ["c"] if x == "M" else ["b", "b"]
                    subs = [(sub_rhs(a, False), l1, r1), (sub_rhs(b, True), l2, r2)]
                elif "E" in (a, b):
                    lhs = ["a"]
                    sub_rhs = lambda x, second: ([] if x == "D" else (["d", "b"] if second else ["d", "d"]) if x == "E"
                                                 else ["b"] if second else ["d"])
                    subs = [(sub_rhs(a, False), l1, r1), (sub_rhs(b, True), l2, r2)]
                else:
                    lhs = ["a"] * w
                    subs = [([] if x == "D" else [o] * w, l, r) for x, o, l, r in [(a, "d", l1, r1), (b, "b" if b == "C" else "d", l2, r2)]]
                add([dict(kind="rewrite", name="P1", dir=da, lhs=lhs, subs=subs)], steps=["P1", "P1"])
    elif sa["kind"] == "morph" and sb["kind"] == "morph":
        for x in sa["shapes"]:
            for y in sb["shapes"]:
                compounds = (x.startswith("cmp")) + (y.startswith("cmp"))
                roots = TINY_ROOTS if compounds == 2 else SHORT_ROOTS if compounds else ROOTS
                add(morph=[("M1", x), ("M2", y)], roots=roots, steps=["M1", "M2"])
    elif sa["kind"] == "morph" or sb["kind"] == "morph":
        rule_first = sb["kind"] == "morph"
        morph_letter, rule_letter, d = (b, a, da) if rule_first else (a, b, db)
        for shape in STEPS[morph_letter]["shapes"]:
            roots = SHORT_ROOTS if shape.startswith("cmp") else ROOTS
            if rule_letter == "S":
                rules = [swap("P1", d, p) for p in STEPS["S"]["pairs"]]
            else:
                rules = [rewrite("P1", d, rule_letter, t, o, l, r, w)
                         for t, o, l, r in rule_vs_morph(rule_letter, 0) for w in STEPS[rule_letter]["widths"]]
            for rule in rules:
                add([rule], [("M1", shape)], roots, rule_first, ["P1", "M1"] if rule_first else ["M1", "P1"])
    elif a == "S" and b == "S":
        for p1, p2 in itertools.product(sa["pairs"], sb["pairs"]):
            add([swap("P1", da, p1), swap("P2", db, p2)], steps=["P1", "P2"])
    elif a == "S" or b == "S":
        other, od = (b, db) if a == "S" else (a, da)
        if other in ("E", "M"):
            specs = [(t, o, l, r) for t, o in em_targets(other) for l, r in
                     [(None, None), ("a", None), (None, "a"), ("b", None), (None, "b"), ("#", None), (None, "#")]]
            for pair in STEPS["S"]["pairs"][:3]:
                for t, o, l, r in specs:
                    rules = [swap("P1", da, pair), rewrite("P2", od, other, t, o, l, r)] if a == "S" else \
                            [rewrite("P1", od, other, t, o, l, r), swap("P2", db, pair)]
                    add(rules, steps=["P1", "P2"])
        else:
            specs = [(t, o, l, r) for t in "abc" for o in ["d"] for l, r in
                     [(None, None), ("a", None), (None, "a"), ("b", None), (None, "b"), ("#", None), (None, "#")] if not (o == t)]
            if other == "C":
                specs += [("a", "b", None, None), ("b", "a", None, None), ("c", "a", None, None)]
            for pair in STEPS["S"]["pairs"][:3]:
                for t, o, l, r in specs:
                    for w in STEPS[other]["widths"]:
                        rules = [swap("P1", da, pair), rewrite("P2", od, other, t, o, l, r, w)] if a == "S" else \
                                [rewrite("P1", od, other, t, o, l, r, w), swap("P2", db, pair)]
                        add(rules, steps=["P1", "P2"])
    elif "E" in (a, b) or "M" in (a, b):
        for (t1, o1, l1, r1), (t2, o2, l2, r2) in em_pair_specs(a, b):
            for w1 in sa["widths"]:
                for w2 in sb["widths"]:
                    add([rewrite("P1", da, a, t1, o1, l1, r1, w1), rewrite("P2", db, b, t2, o2, l2, r2, w2)], steps=["P1", "P2"])
    else:
        for (t1, o1, l1, r1), (t2, o2, l2, r2) in pair_specs(a, b):
            for w1 in sa["widths"]:
                for w2 in sb["widths"]:
                    add([rewrite("P1", da, a, t1, o1, l1, r1, w1), rewrite("P2", db, b, t2, o2, l2, r2, w2)], steps=["P1", "P2"])
    # Stage 5 probe-gap configs (appended so existing config XMLs keep 100% raw cache hits)
    if group == "self" and a == "M" and da in ("L", "R"):
        add([rewrite("P1", da, "M", "aa", "d", None if da == "L" else "a", "a" if da == "L" else None)],
            roots=["aaaaa"], steps=["P1"])
    elif group == "two":
        if (a, b) == ("D", "E"):
            add([rewrite("P1", da, "D", "a", None, None, "b"), rewrite("P2", db, "E", "b", "dd")], steps=["P1", "P2"])
        elif (a, b) == ("C", "E"):
            add([rewrite("P1", da, "C", "a", "d"), rewrite("P2", db, "E", "b", "cc", "d")], steps=["P1", "P2"])
        elif (a, b) == ("E", "E"):
            add([rewrite("P1", da, "E", "a", "dd"), rewrite("P2", db, "E", "b", "cc", "d")], steps=["P1", "P2"])
        elif (a, b) == ("M", "E"):
            add([rewrite("P1", da, "M", "aa", "d"), rewrite("P2", db, "E", "b", "cc", "d")], steps=["P1", "P2"])
        elif (a, b) == ("M", "S"):
            add([rewrite("P1", da, "M", "aa", "d"), swap("P2", db, ("d", "b"))], steps=["P1", "P2"])
            add([rewrite("P1", da, "M", "aa", "d"), swap("P2", db, ("c", "d"))], steps=["P1", "P2"])
        elif (a, b) == ("E", "M"):
            add([rewrite("P1", da, "E", "a", "dd"), rewrite("P2", db, "M", "cd", "b")], steps=["P1", "P2"])
        elif (a, b) == ("M", "M"):
            add([rewrite("P1", da, "M", "aa", "d"), rewrite("P2", db, "M", "cd", "b")], steps=["P1", "P2"])
        elif (a, b) == ("M", "C"):
            add([rewrite("P1", da, "M", "aa", "d"),
                 dict(kind="rewrite", name="P2", dir=db, lhs=["c", "d"], subs=[(["b", "b"], None, None)])],
                steps=["P1", "P2"])
        elif (a, b) == ("E", "C"):
            add([rewrite("P1", da, "E", "a", "dd"),
                 dict(kind="rewrite", name="P2", dir=db, lhs=["c", "d"], subs=[(["b", "b"], None, None)])],
                steps=["P1", "P2"])
    return out


def units():
    seen = {}
    for f in formulas():
        if f["unit"] and not f["not_writable"]:
            seen.setdefault(f["unit"], []).append(f)
    return seen


if __name__ == "__main__":
    fs = formulas()
    live = [f for f in fs if not f["not_writable"]]
    us = units()
    print(f"formulas {len(fs)}: to run {len(live)}, not writable / impossible / not distinct {len(fs) - len(live)}")
    for status, n in sorted(collections.Counter(f["verdict"][0] for f in live if f["verdict"]).items()):
        print(f"  of those run, {status}: {n}")
    print(f"units (sets of grammars) {len(us)}: grammars {sum(len(configs(u)) for u in us)}")
