#!/usr/bin/env python3
"""Rebuild-merge member test cases into one grammar of disjoint cells.

usage: cellmerge.py SUITE OUTDIR LANGNAME member1:suffix1 member2:suffix2 ...
Cell 1 is the survivor: it keeps its letters and its XML ids, morpheme ids and rule ids, so its signatures do not change.
Later (absorbed) cells take letters no cell uses, and every XML id, morpheme id and rule id of one gets _suffix
(underscores are added when the result is already an id of an earlier cell).
Writes OUTDIR/grammar.xml, OUTDIR/words.yaml and OUTDIR/cellmap.json (the cell map used for replay checking).
"""
import sys, json, copy, re, os
from lxml import etree
import yaml

import unicodedata

import check_boundaries


def _cased(codes):
    """The letters among `codes` that are one code point, lower-case, and round-trip through upper and lower case
    (so no dotless i, long s or ligature, which fold into other letters)."""
    out = []
    for code in codes:
        c = chr(code)
        up = c.upper()
        if (c.isalpha() and c.islower() and unicodedata.normalize("NFC", c) == c and len(up) == 1
                and up.isupper() and up.lower() == c):
            out.append(c)
    return "".join(out)


# The letter pools, in the order cells take them. The pools before the ranges from Latin Extended-A on are the original
# pools, so a merge made before they grew maps its letters the same way.
# Lower case: ASCII letters no ordinary cell uses, Latin-1 (U+00E0-U+00FF), the ASCII vowels and y last, Greek
# (U+03B1-U+03C9), Cyrillic (U+0430-U+0448), then Latin Extended-A (U+0100-U+017F) and Armenian (U+0561-U+0586).
# Upper case: ASCII, then the upper-case forms of the Latin-1, Greek, Cyrillic, Latin Extended-A and Armenian ranges.
LOWER_POOL = ("bdfghjklmnopqrsvwxz" + "àáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ" + "aceituy" + "αβγδεζηθικλμνξοπρστυφχψω"
              + "абвгдежзийклмнопрстуфхцчшщ"
              + _cased(range(0x100, 0x180)) + _cased(range(0x561, 0x587)))
UPPER_POOL = ("HJKLMNPQRWXYZVUBDE" + _cased(range(0xE0, 0x100)).upper() + _cased(range(0x3B1, 0x3CA)).upper()
              + _cased(range(0x430, 0x450)).upper() + _cased(range(0x100, 0x180)).upper() + _cased(range(0x561, 0x587)).upper())
TEXT_TAGS = ("Representation", "PhoneticShape")
CONTAINERS = ("BoundaryDefinitions", "PartsOfSpeech", "PhonologicalFeatureSystem", "SegmentDefinitions", "NaturalClasses",
              "MorphologicalPhonologicalRuleFeatures", "StemNames", "PhonologicalRuleDefinitions", "MorphologicalRuleDefinitions", "AffixTemplates", "LexicalEntries",
              "MorphemeCoOccurrenceRules", "AllomorphCoOccurrenceRules")


class Ind(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def _reference_attributes():
    """{(element, attribute)} for every ID, IDREF and IDREFS attribute the DTD declares. Only these hold ids: an attribute
    such as matchType="any" or outputType="overwrite" must stay as written even when some element's id is `any`."""
    dtd = etree.DTD(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "HermitCrabInput.dtd"))
    return {(el.name, at.name) for el in dtd.iterelements() for at in el.iterattributes() if at.type in ("id", "idref", "idrefs")}


REFERENCE_ATTRIBUTES = _reference_attributes()


def load(suite, member):
    tree = etree.parse(os.path.join(suite, "edge-cases", member, "grammar.xml"))
    words = yaml.safe_load(open(os.path.join(suite, "edge-cases", member, "words.yaml"), encoding="utf-8"))
    return tree.getroot(), words


KEEP = set(os.environ.get("KEEP", ""))


def used_chars(root):
    s = set()
    for e in root.iter(*TEXT_TAGS):
        s.update(c for c in (e.text or "") if c.isalpha() and c not in KEEP)
    return s


def composing_groups(letters):
    """{base: [precomposed letters]} for the letters whose canonical decomposition is a base letter plus combining marks,
    when the base is among `letters` too (so a word may write the pair decomposed)."""
    groups = {}
    for ch in sorted(letters):
        d = unicodedata.normalize("NFD", ch)
        if len(d) > 1 and d[0] != ch and d[0] in letters and d[0].isalpha() and not any(m.isalpha() for m in d[1:]):
            groups.setdefault(d[0], []).append(ch)
    return groups


def composing_target(pool, taken, precomposed):
    """The first letter t of `pool` such that, for every letter in `precomposed`, t plus that letter's combining marks
    composes under NFC to one code point nobody uses. Returns (t, {precomposed letter: composed}) or None."""
    for t in pool:
        got = {}
        for p in precomposed:
            marks = unicodedata.normalize("NFD", p)[1:]
            composed = unicodedata.normalize("NFC", t + marks)
            if len(composed) != 1 or composed in taken or composed in got.values() or composed == t:
                break
            got[p] = composed
        else:
            return t, got
    return None


def rename(old, suffix, taken):
    """old + _suffix, with underscores added until the result is not in taken; taken gains the result."""
    new = old + "_" + suffix
    while new in taken:
        new += "_"
    taken.add(new)
    return new


def make_cell(root, words, suffix, charmap, survivor=False, taken_ids=None, taken_mids=None, host_holds_cells=False, host_boundaries=None):
    root = copy.deepcopy(root)
    taken_ids = set() if taken_ids is None else taken_ids
    taken_mids = set() if taken_mids is None else taken_mids
    ids = {e.get("id") for e in root.iter() if e.get("id")}
    bids = {e.get("id") for e in root.iter("BoundaryDefinition")}
    mids = set()
    for e in root.iter("MorphemeId"):
        mids.add(e.text)
    if survivor:
        taken_ids |= ids
        taken_mids |= mids
        idmap = {i: i for i in sorted(ids)}
        midmap = {m: m for m in sorted(mids)}
    else:
        # A boundary keeps its id unless another element of the grammar holds it; the other ids take the cell suffix.
        idmap = {i: (i if i in bids and i not in taken_ids else rename(i, suffix, taken_ids)) for i in sorted(ids)}
        taken_ids |= {i for i in bids if idmap[i] == i}
        midmap = {m: rename(m, suffix, taken_mids) for m in sorted(mids)}
        if host_holds_cells:
            # A cell feature the member holds from an earlier merge must not take the id `cell_<suffix>` the host gives the
            # new value of its own cell feature: the feature and that symbol would share an id.
            for f in cell_features(root):
                idmap[f.get("id")] = rename("inner" + f.get("id"), suffix, taken_ids)
    for e in root.iter():
        for k, v in list(e.attrib.items()):
            if (e.tag, k) not in REFERENCE_ATTRIBUTES:
                continue
            toks = v.split()
            if toks and any(t in ids for t in toks) and not all(t in ids for t in toks):
                raise SystemExit(f"mixed id/non-id attribute {k}={v}")
            if toks and all(t in ids for t in toks):
                e.set(k, " ".join(idmap[t] for t in toks))
    for e in root.iter("MorphemeId"):
        e.text = midmap[e.text]
    if not survivor:
        for e in root.iter("MorphologicalPhonologicalRuleFeature"):
            e.text = idmap.get(e.text, e.text + "_" + suffix)
        for e in root.iter("Name"):
            if e.getparent().tag not in ("Language", "MorphologicalPhonologicalRuleFeatureGroup"):
                e.text = e.text + "_" + suffix
    for e in root.iter(*TEXT_TAGS):
        e.text = "".join(charmap.get(c, c) for c in (e.text or ""))
    if not survivor:
        fold_boundaries(root, idmap, host_boundaries or {})
    return root, idmap, midmap


def boundary_representations(boundary):
    """The NFD-normalised representations of one BoundaryDefinition, as the loader compares them."""
    return frozenset(unicodedata.normalize("NFD", r.text or "") for r in boundary.iter("Representation"))


def fold_boundaries(root, idmap, host_boundaries):
    """Map each boundary of an absorbed cell to the host boundary that spells the same representations, and drop its
    definition: a character table keeps one definition per representation (the loader skips a repeat and drops every rule
    node that names it). `host_boundaries` is {boundary id: its representations} of the grammar the cell joins. A boundary
    with a representation the host lacks stays, under its own id (renamed with the cell suffix when another element holds that id). A
    boundary that shares only some of its representations with one host boundary cannot be mapped soundly and is refused.
    The caller has already renamed the ids and references of the cell, so this maps those renamed ids on to the host's."""
    by_rep = {}
    for hid, reps in host_boundaries.items():
        for rep in reps:
            by_rep.setdefault(rep, hid)
    folded = {}
    for boundary in list(root.iter("BoundaryDefinition")):
        reps = boundary_representations(boundary)
        hosts = {by_rep[r] for r in reps if r in by_rep}
        if not hosts:
            continue
        if len(hosts) > 1 or reps != host_boundaries[next(iter(hosts))]:
            raise SystemExit(
                f"cellmerge: boundary {boundary.get('id')} spells {sorted(reps)} and the host boundary "
                f"{', '.join(sorted(hosts))} spells {sorted(set().union(*(host_boundaries[h] for h in hosts)))}: they share "
                f"{sorted(r for r in reps if r in by_rep)} only partly, and a table keeps one definition per representation, so the "
                f"boundary cannot be mapped to the host's; give the members the same boundary spellings, or merge them separately")
        folded[boundary.get("id")] = next(iter(hosts))
        parent = boundary.getparent()
        parent.remove(boundary)
        if not len(parent):
            parent.getparent().remove(parent)
    for key, target in idmap.items():
        if target in folded:
            idmap[key] = folded[target]
    for e in root.iter():
        for k, v in list(e.attrib.items()):
            if (e.tag, k) in REFERENCE_ATTRIBUTES and any(t in folded for t in v.split()):
                e.set(k, " ".join(folded.get(t, t) for t in v.split()))


def cell_features(root):
    """The cell features a grammar already holds from earlier merges: symbolic features `cell`, `outercell`, ... whose
    symbols are all `<id>_<name>`."""
    found = []
    for f in root.iter("SymbolicFeature"):
        fid = f.get("id") or ""
        if re.fullmatch(r"(outer)*cell", fid):
            symbols = [x.get("id") or "" for x in f.iterfind("Symbols/Symbol")]
            if symbols and all(x.startswith(fid + "_") for x in symbols):
                found.append(f)
    return found


def cell_feature(root):
    """The one cell feature a grammar holds (None when it holds none). Several are refused: a new cell would get only one
    of them, so it could not be told apart from the survivor's cells by the others."""
    found = cell_features(root)
    if len(found) > 1:
        raise SystemExit(
            f"cellmerge: the survivor holds {len(found)} cell features ({', '.join(f.get('id') for f in found)}); a merge adds "
            f"one value to a single cell feature and cannot extend several, so merge into a host that holds one level of cells")
    return found[0] if found else None


def check_marks(member, words, letters):
    """Refuse a word that writes a base letter with a combining mark whose precomposed letter is not among the cell's
    letters: the mapped base plus mark could then compose to a letter another cell uses."""
    for w in words:
        word = w["word"]
        for k in range(1, len(word)):
            if unicodedata.combining(word[k]) and word[k - 1].isalpha():
                composed = unicodedata.normalize("NFC", word[k - 1] + word[k])
                if len(composed) == 1 and composed not in letters:
                    raise SystemExit(
                        f"cellmerge: the word {word!r} of {member} writes {word[k - 1]!r} with a combining mark whose precomposed "
                        f"letter {composed!r} is not a letter of the cell; the mapped letter plus the mark could compose to "
                        f"a letter of another cell, so add the precomposed letter to the cell's grammar or drop the word")


def map_word(w, idmap, midmap, suffix, charmap, survivor=False, holds_cells=False):
    w = copy.deepcopy(w)

    def nid(x):
        return idmap.get(x, x if survivor else x + "_" + suffix)

    w["word"] = "".join(charmap.get(c, c) for c in w["word"])
    for p in w.get("parses", []) or []:
        sig = p["signature"]
        pre, _, post = sig.partition("|")
        toks = pre.split("+")
        new = []
        for t in toks:
            if t == "":
                new.append(t)
            elif t in midmap:
                new.append(midmap[t])
            else:
                raise SystemExit(f"unknown morph id {t!r} in {sig}")
        post = "".join(charmap.get(c, c) for c in post)
        p["signature"] = "+".join(new) + "|" + post
        if "rules" in p:
            p["rules"] = [nid(r) for r in p["rules"]]
    for k in ("blocked_by", "neutralizes"):
        if k in w:
            w[k] = [nid(x) for x in w[k]]
    for k in w:
        if k not in ("word", "note", "parses", "exercises", "expect_fail", "provenance", "blocked_by", "neutralizes", "expect_skip"):
            raise SystemExit(f"unhandled word key {k}")
    if not (survivor and holds_cells):  # a survivor that holds cells already names each word's cell
        w["note"] = f"[cell {suffix}] " + str(w.get("note", ""))
    return w


def merge_stratum(tgt, ch):
    for k in ("phonologicalRules", "morphologicalRules"):
        if ch.get(k):
            tgt.set(k, (tgt.get(k, "") + " " + ch.get(k)).strip())
    merge(tgt, ch)


LANGUAGE_ORDER = ("Name", "PartsOfSpeech", "PhonologicalFeatureSystem", "HeadFeatures", "FootFeatures",
                  "MorphologicalPhonologicalRuleFeatures", "StemNames", "CharacterDefinitionTable", "NaturalClasses",
                  "Families", "PhonologicalRuleDefinitions", "Strata", "MorphemeCoOccurrenceRules",
                  "AllomorphCoOccurrenceRules", "SyntacticRules")


def language_position(language, tag):
    """The index at which a new `tag` child goes among a Language's children (HermitCrabInput.dtd order)."""
    rank = LANGUAGE_ORDER.index(tag)
    later = [i for i, x in enumerate(language) if isinstance(x.tag, str) and x.tag in LANGUAGE_ORDER
             and LANGUAGE_ORDER.index(x.tag) <= rank]
    return max(later) + 1 if later else 0


def merge(a, b):
    for ch in list(b):
        if not isinstance(ch.tag, str):
            continue
        if ch.tag in ("HeadFeatures", "FootFeatures"):
            # Each cell keeps its own features: ids and names are suffixed per cell, so the survivor's list gains the
            # absorbed cell's features and every rule, entry and class still names its own cell's feature.
            if not len(ch):
                continue
            tgt = a.find(ch.tag)
            if tgt is None:
                tgt = etree.Element(ch.tag)
                a.insert(language_position(a, ch.tag), tgt)
            for x in list(ch):
                tgt.append(x)
            continue
        if ch.tag in CONTAINERS:
            tgt = a.find(ch.tag)
            if tgt is None and ch.tag == "MorphologicalPhonologicalRuleFeatures":
                before = ("Name", "PartsOfSpeech", "PhonologicalFeatureSystem", "HeadFeatures", "FootFeatures")
                idx = max(i for i, x in enumerate(a) if x.tag in before) + 1
                tgt = etree.Element(ch.tag)
                a.insert(idx, tgt)
            if tgt is None and ch.tag in ("MorphemeCoOccurrenceRules", "AllomorphCoOccurrenceRules"):
                tgt = etree.Element(ch.tag)
                if ch.tag == "MorphemeCoOccurrenceRules" and a.find("AllomorphCoOccurrenceRules") is not None:
                    a.insert(list(a).index(a.find("AllomorphCoOccurrenceRules")), tgt)
                else:
                    pos = a.find("MorphemeCoOccurrenceRules")
                    if pos is None:
                        pos = a.find("Strata")
                    a.insert(list(a).index(pos) + 1, tgt)
            if tgt is None and a.tag == "Language" and ch.tag in ("PhonologicalFeatureSystem", "NaturalClasses", "StemNames", "PhonologicalRuleDefinitions"):
                # The survivor has none of this container, a member does: the container is created in schema order.
                tgt = etree.Element(ch.tag)
                a.insert(language_position(a, ch.tag), tgt)
            if tgt is None and a.tag == "CharacterDefinitionTable" and ch.tag == "BoundaryDefinitions":
                # DTD: CharacterDefinitionTable (Name, SegmentDefinitions, BoundaryDefinitions?)
                tgt = etree.Element(ch.tag)
                a.append(tgt)
            if tgt is None and a.tag == "Stratum" and ch.tag in ("MorphologicalRuleDefinitions", "AffixTemplates", "LexicalEntries"):
                order = ["Name", "MorphologicalRuleDefinitions", "AffixTemplates", "LexicalEntries"]
                idx = max([i for i, x in enumerate(a) if order.index(x.tag) < order.index(ch.tag)] + [-1]) + 1
                tgt = etree.Element(ch.tag)
                a.insert(idx, tgt)
            if tgt is None:
                raise SystemExit(f"structure differs at {ch.tag}")
            for x in list(ch):
                tgt.append(x)
        elif ch.tag == "Strata":
            tgt = a.find("Strata")
            tl = list(tgt.findall("Stratum"))
            bsl = list(ch.findall("Stratum"))
            n_extra = max(len(bsl) - len(tl), 0)
            ctab = tl[0].get("characterDefinitionTable")
            for k, st in enumerate(bsl[:n_extra]):
                st.set("characterDefinitionTable", ctab)
                tgt.insert(k, st)
            rest = bsl[n_extra:]
            off = len(tl) - len(rest)
            for k, st in enumerate(rest):
                merge_stratum(tl[off + k], st)
        elif ch.tag in ("Language", "Strata", "Stratum"):
            tgt = a.find(ch.tag)
            if ch.tag == "Stratum":
                for k in ("phonologicalRules", "morphologicalRules"):
                    if ch.get(k):
                        tgt.set(k, (tgt.get(k, "") + " " + ch.get(k)).strip())
            merge(tgt, ch)
        elif ch.tag in ("Name",):
            pass
        elif ch.tag == "XXXX":
            pass
        elif ch.tag == "CharacterDefinitionTable":
            tgt = a.find(ch.tag)
            merge(tgt, ch)
        else:
            raise SystemExit(f"unmerged tag {ch.tag}")


def merge_variants(specs, cell_variants):
    """The merged `variants:` list. A variant repeats the default list, so every cell must carry the same variants (same
    names in the same order, same settings) and each merged variant holds every cell's mapped variant words, cell by cell."""
    shapes = [[(v["name"], v["morpher"]) for v, _ in cv] for cv in cell_variants]
    for (member, _), shape in zip(specs, shapes):
        if shape != shapes[0]:
            raise SystemExit(f"cellmerge: {member} has different variants than {specs[0][0]}; "
                             f"every cell must carry the same variants (names, order and settings)")
    merged = []
    for j, (variant, _) in enumerate(cell_variants[0]):
        entry = {k: v for k, v in variant.items() if k != "words"}
        entry["words"] = [x for cv in cell_variants for x in cv[j][1]]
        merged.append(entry)
    return merged


def main(argv=None):
    suite, out, lang, *members = sys.argv[1:] if argv is None else argv
    specs = [s.split(":") for s in members]
    roots = []
    all_used = set()
    for m, _ in specs:
        r, w = load(suite, m)
        roots.append((r, w))
        all_used |= used_chars(r)
    word_only = []
    for r, w in roots:
        g = used_chars(r)
        wo = {c for x in w["words"] for c in x["word"] if c.isalpha() and c not in g and c not in KEEP}
        word_only.append(sorted(wo))
        all_used |= wo
    pool_l = [c for c in LOWER_POOL if c not in all_used]
    pool_u = [c for c in UPPER_POOL if c not in all_used]
    MAPP = set(os.environ.get("MAPPUNCT", ""))
    punct_used = set()
    for r, w in roots:
        for e in r.iter(*TEXT_TAGS):
            punct_used.update(c for c in (e.text or "") if not c.isalpha())
        for x in w["words"]:
            punct_used.update(c for c in x["word"] if not c.isalpha())
    pool_p = [c for c in "~#%&*/;!<>@$|" if c not in punct_used]
    merged = None
    words_out = []
    cellmap = []
    front = None
    seg_cell = {}
    taken_ids, taken_mids = set(), set()
    cell_variants = []
    featureless = []  # cells with 2 or more segments and no feature system of their own
    for (m, suffix), (r, _) in zip(specs, roots):
        if r.find("Language/PhonologicalFeatureSystem") is None and len(list(r.iter("SegmentDefinition"))) > 1:
            featureless.append(f"{m} (cell {suffix})")
    held = cell_feature(roots[0][0])  # the survivor's cell feature, when it is already a container
    for i, ((m, suffix), (r, w)) in enumerate(zip(specs, roots)):
        chars = sorted(used_chars(r))
        if i == 0:
            cm = {}
        else:
            cm = {}

            def take(pool, kind):
                if not pool:
                    raise SystemExit(
                        f"cellmerge: out of {kind} letters at cell {i + 1} of {len(specs)} ({m}): "
                        f"the pool holds {len(LOWER_POOL)} lower-case and {len(UPPER_POOL)} upper-case letters "
                        f"(ASCII, Latin-1, Greek, Cyrillic, Latin Extended-A and Armenian letters) "
                        f"and the members already use {len(all_used)}; merge fewer cells into one grammar"
                    )
                return pool.pop(0)

            check_marks(m, list(w["words"]) + [x for v in w.get("variants") or [] for x in v["words"]],
                        set(chars) | set(word_only[i]))
            # A base letter written with combining marks (a + U+0301) must map to a letter that composes with the same marks
            # to the mapped precomposed letter (the cell's mapped alias), or the mapped word no longer matches it.
            for base, composed in composing_groups(set(chars) | set(word_only[i])).items():
                pool = pool_u if base.isupper() else pool_l
                found = composing_target(pool, all_used | set(cm.values()), composed)
                if found is None:
                    raise SystemExit(f"cellmerge: no letter composes with the marks of {' '.join(composed)} like {base} does in cell "
                                     f"{i + 1} of {len(specs)} ({m}); merge fewer cells into one grammar")
                t, got = found
                pool.remove(t)
                cm[base] = t
                for p, ch in got.items():
                    cm[p] = ch
                    for pl in (pool_l, pool_u):
                        if ch in pl:
                            pl.remove(ch)
                    all_used.add(ch)
            for c in chars:
                if c in cm:
                    continue
                cm[c] = take(pool_u, "upper-case") if c.isupper() else take(pool_l, "lower-case")
            for c in word_only[i]:
                if c in cm:
                    continue
                cm[c] = take(pool_u, "upper-case") if c.isupper() else take(pool_l, "lower-case")
            for e in r.iter(*TEXT_TAGS):
                for c in (e.text or ""):
                    if c in MAPP and c not in cm:
                        cm[c] = take(pool_p, "punctuation")
        host_boundaries = {} if merged is None else {b.get("id"): boundary_representations(b) for b in merged.iter("BoundaryDefinition")}
        cell, idmap, midmap = make_cell(r, w, suffix, cm, i == 0, taken_ids, taken_mids, held is not None, host_boundaries)
        if i > 0 or held is None:
            for el in cell.iter("SegmentDefinition", "FeatureNaturalClass"):
                seg_cell[el.get("id")] = suffix
        # Fixed point: pool letters used by earlier cells are now consumed (pool_l pops) but the same
        # letter must not be reused by a later cell: pop already removes it.
        mapped = [map_word(x, idmap, midmap, suffix, cm, i == 0, held is not None) for x in w["words"]]
        words_out += mapped
        cell_variants.append([(v, [map_word(x, idmap, midmap, suffix, cm, i == 0, held is not None) for x in v["words"]])
                              for v in w.get("variants") or []])
        cellmap.append({"member": m, "suffix": suffix, "chars": cm, "ids": sorted(idmap), "morphemeIds": sorted(midmap), "idMap": idmap, "morphemeIdMap": midmap})
        if merged is None:
            merged = cell
            front = {k: v for k, v in w.items() if k != "words"}
        else:
            for k, v in w.items():
                if k == "words" or k == "language":
                    continue
                if k == "variants":
                    continue  # merged after the loop, by name, with every cell's words mapped
                if k == "generated_no_parse":
                    for rule in v:
                        rule = copy.deepcopy(rule)
                        rule["alphabet"] = [cm.get(c, c) for c in rule["alphabet"]]
                        rule["note"] = f"[cell {suffix}] " + str(rule.get("note", ""))
                        front.setdefault("generated_no_parse", []).append(rule)
                    continue
                if k not in front:
                    front[k] = v
                elif k == "morpher":
                    if front[k] != v:
                        raise SystemExit(
                            f"cellmerge: cell {suffix} ({m}) has morpher settings {v} and the survivor has {front[k]}; a grammar "
                            f"runs with one set of morpher settings, so the cells cannot be merged (a different setting is a "
                            f"`variants:` run of one test case)")
                elif isinstance(v, list) and isinstance(front[k], list):
                    for x in v:
                        if x not in front[k]:
                            front[k].append(x)
                elif front[k] != v:
                    front[k] = str(front[k]) + " | " + str(v) if isinstance(v, str) else front[k]
            if "morpher" in front and "morpher" not in w and front["morpher"] != {"MaxRoots": 2}:
                raise SystemExit(
                    f"cellmerge: cell {suffix} ({m}) has no morpher settings but earlier cells have {front['morpher']}; "
                    f"a grammar runs with one set of morpher settings, so the cells cannot be merged")
            if "morpher" in w and "morpher" not in front:
                if w["morpher"] != {"MaxRoots": 2}:
                    raise SystemExit(
                        f"cellmerge: cell {suffix} ({m}) has morpher settings {w['morpher']} and the survivor has none; "
                        f"a grammar runs with one set of morpher settings, so the cells cannot be merged")
                front["morpher"] = w["morpher"]
            merge(merged, cell)
    variants = merge_variants(specs, cell_variants)
    if variants:
        front["variants"] = variants
    fs = merged.find("Language/PhonologicalFeatureSystem")
    if fs is not None and not os.environ.get("NOCELL"):
        if featureless:
            raise SystemExit(
                f"cellmerge: {', '.join(featureless)} has no PhonologicalFeatureSystem and more than one segment, while the merged "
                f"grammar has one; the shared cell feature would give all its segments the same feature bundle, so its letters "
                f"could not be told apart and roots would leak across cells. Merge feature-less cells only with each other")
        # Unspecified features match anything, so a class of one cell would accept another cell's segments.
        # One shared feature gives every segment its cell's own value, and no class or segment crosses cells.
        # A survivor that already holds a cell feature (an earlier merge) keeps it, with its segments, classes and notes;
        # each absorbed cell becomes one more value of that feature.
        if held is not None:
            fid = held.get("id")
            symbols = cell_feature(merged).find("Symbols")
            have = {x.get("id") for x in symbols}
            for _, suffix in specs[1:]:
                if fid + "_" + suffix not in have:
                    etree.SubElement(symbols, "Symbol", id=fid + "_" + suffix).text = fid + " " + suffix
        else:
            fid = "cell"
            allids = {x.get("id") for x in merged.iter() if x.get("id")}
            while any(i == fid or i.startswith(fid + "_") for i in allids):
                fid = "outer" + fid
            f = etree.SubElement(fs, "SymbolicFeature", id=fid)
            etree.SubElement(f, "Name").text = fid
            syms = etree.SubElement(f, "Symbols")
            for _, suffix in specs:
                etree.SubElement(syms, "Symbol", id=fid + "_" + suffix).text = fid + " " + suffix
        for nc in merged.iter("FeatureNaturalClass"):
            if nc.get("id") in seg_cell:
                etree.SubElement(nc, "FeatureValue", feature=fid, symbolValues=fid + "_" + seg_cell[nc.get("id")])
        for sd in merged.iter("SegmentDefinition"):
            if sd.get("id") in seg_cell:
                etree.SubElement(sd, "FeatureValue", feature=fid, symbolValues=fid + "_" + seg_cell[sd.get("id")])
    seen, dup = set(), []
    for x in merged.iter():
        i = x.get("id")
        if i and i in seen and i not in dup:
            dup.append(i)
        seen.add(i)
    if dup:
        raise SystemExit(
            f"cellmerge: the merged grammar holds the id(s) {', '.join(dup)} more than once; a cell suffix can make a renamed id equal the id of a cell symbol added to the shared cell feature (use another suffix)")
    repeats = check_boundaries.duplicates(merged)
    if repeats:
        raise SystemExit("cellmerge: the merged grammar spells one boundary representation twice (" + "; ".join(
            f"{text!r} by {', '.join(ids)}" for _, text, ids in repeats) + "); a table keeps one definition per representation, "
            "so a member that already holds the repeat cannot be merged until it is deduplicated")
    mpr = merged.find("Language/MorphologicalPhonologicalRuleFeatures")
    if mpr is not None:
        kids = list(mpr)
        groups = {}
        for k in list(kids):
            if k.tag == "MorphologicalPhonologicalRuleFeatureGroup":
                nm = k.find("Name").text
                if nm in groups:
                    for att, default in (("matchType", "any"), ("outputType", "overwrite"), ("isActive", "yes")):
                        if groups[nm].get(att, default) != k.get(att, default):
                            raise SystemExit(
                                f"cellmerge: MPR feature group {nm} has {att}={groups[nm].get(att, default)} in one cell and "
                                f"{k.get(att, default)} in another; the loader builds one group of that name, so the cells "
                                f"cannot be merged")
                    groups[nm].set("features", groups[nm].get("features") + " " + k.get("features"))
                    kids.remove(k)
                else:
                    groups[nm] = k
        for k in list(mpr):
            mpr.remove(k)
        for k in [k for k in kids if k.tag == "MorphologicalPhonologicalRuleFeature"] + [k for k in kids if k.tag != "MorphologicalPhonologicalRuleFeature"]:
            mpr.append(k)
    lang_el = merged.find("Language/Name")
    if lang != "-":
        lang_el.text = lang
        front["language"] = lang
    else:
        front["language"] = lang_el.text
    etree.indent(merged, space="  ")
    os.makedirs(out, exist_ok=True)
    xml = etree.tostring(merged, encoding="unicode")
    open(os.path.join(out, "grammar.xml"), "w", encoding="utf-8", newline="\n").write(
        '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE HermitCrabInput SYSTEM "HermitCrabInput.dtd">\n' + xml + "\n")
    doc = dict(front)
    doc["words"] = words_out
    open(os.path.join(out, "words.yaml"), "w", encoding="utf-8", newline="\n").write(
        yaml.dump(doc, Dumper=Ind, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=False))
    json.dump(cellmap, open(os.path.join(out, "cellmap.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
