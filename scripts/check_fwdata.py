#!/usr/bin/env python3
"""Check the shape of every fieldworks/ witness directory, in fixtures and stress (PROTOCOL.md section 10).

Structural only: the directory holds exactly project.fwdata, phonology-mutations.yaml and
WritingSystemStore/*.ldml; phonology-mutations.yaml is
version 1 and its base_sha256 equals the SHA-256 of the exact bytes of project.fwdata; and
project.fwdata and every .ldml are well-formed XML.

How each witness was made (issue #179): fieldworks-witness-meta.tsv holds, per witness, the PanGloss sha of the tool that
made it, the verify-parity flags (--expect, --word-timeout-seconds, --max-memory-mb) and the per-word outcomes that were
not a verified parse (skip, resource-limit, infinite-loop). Each field is validated; one that cannot be recovered says
"unrecorded" and the row's source says why. (Also not in phonology-mutations.yaml, for the same reason as the hash.)

Freshness (issue #2): fieldworks-witness-grammars.tsv records the SHA-256 of the grammar.xml each witness was
authored against (text, line endings normalised, as the manifest hashes it), and it must still match. A witness
not listed there must be listed in fieldworks-stale-witnesses.tsv; a witness in both files, or a row whose fixture
has no witness, is a stale row. (The hash is not in phonology-mutations.yaml: its key vocabulary is v1 and
sillsdev/machine's gate rejects any other key.) Each .ldml must be minimal: only the six top-level elements that define a
writing system and at most LDML_MAX_BYTES. Standard library only.

Census (issue #1): every counted test case either has a witness or has a row in fieldworks-witness-refusals.tsv (case,
projector sha, refusing step, first refusal cause). A case with neither fails; so does a row for a case that has a
witness or does not exist, or a row with a missing column.
"""
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from suite import ROOT, STRESS_GROUP, expand_words, fixture_dirs, fixture_id, load_words, sha256_text

STALE_FILE = ROOT / "fieldworks-stale-witnesses.tsv"
HASH_FILE = ROOT / "fieldworks-witness-grammars.tsv"
ENTITY_FILE = ROOT / "fieldworks-witness-entities.tsv"
META_FILE = ROOT / "fieldworks-witness-meta.tsv"
REFUSAL_FILE = ROOT / "fieldworks-witness-refusals.tsv"
REFUSAL_STEPS = {"author", "project", "verify-parity"}
META_COLUMNS = ("tool_sha", "expect", "word_timeout_seconds", "max_memory_mb", "outcomes", "source")
UNRECORDED = "unrecorded"
OUTCOMES = {"skip", "resource-limit", "infinite-loop"}
LDML_ELEMENTS = {"identity", "layout", "characters", "delimiters", "collations", "special"}
LDML_MAX_BYTES = 65536


def read_table(path):
    """Tab-separated rows (comment lines skipped) as {first column: second column}."""
    if not path.is_file():
        return {}
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            first, _, rest = line.partition("\t")
            rows[first.strip()] = rest.strip()
    return rows


def entity_minimums(path=ENTITY_FILE):
    """{fixture id: {class: minimum count}} from the entities table."""
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines() if path.is_file() else []:
        if line.strip() and not line.startswith("#"):
            fixture, *pairs = line.split("\t")
            rows[fixture.strip()] = {k.strip(): int(v) for k, _, v in (pair.partition("=") for pair in pairs if pair.strip())}
    return rows


def entity_problems(fixture, project, minimums):
    """Problems when project.fwdata holds fewer entities of a class than the case's author flags create."""
    text = Path(project).read_text(encoding="utf-8")
    problems = []
    for cls, expected in minimums.items():
        found = len(re.findall(r'<rt class="%s"' % re.escape(cls), text))
        if found < expected:
            problems.append(f"{fixture}: project.fwdata has {found} {cls}, expected at least {expected}; the witness lost "
                            "the entities its author flags create, re-author with the README flags "
                            "(--variant-of, --msa-copies, --env-copies, --enclitic-of)")
    return problems


def read_meta(path=META_FILE):
    """({fixture: {column: value}}, problems) from the witness-meta table; a row with the wrong column count is a problem."""
    rows, problems = {}, []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines() if path.is_file() else [], 1):
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        if len(cells) != len(META_COLUMNS) + 1:
            problems.append(f"{path.name}:{number}: expected {len(META_COLUMNS) + 1} tab-separated columns, found {len(cells)}")
            continue
        fixture = cells[0].strip()
        if fixture in rows:
            problems.append(f"{path.name}:{number}: {fixture} appears twice")
        rows[fixture] = dict(zip(META_COLUMNS, (c.strip() for c in cells[1:])))
    return rows, problems


def word_outcomes(text):
    """[(word, outcome)] from 'word=outcome;word=outcome'; a malformed item gives (item, None)."""
    items = []
    for item in text.split(";"):
        word, sep, outcome = item.strip().partition("=")
        items.append((word, outcome) if sep and word else (item.strip(), None))
    return items


def meta_problems(fixture, row, words):
    """Problems in one witness-meta row; `words` is the set of words in the fixture's words.yaml."""
    problems = []
    where = f"{META_FILE.name}: {fixture}"
    unrecorded = []
    sha = row["tool_sha"]
    if sha == UNRECORDED:
        unrecorded.append("tool_sha")
    elif not re.fullmatch(r"[0-9a-f]{7,40}", sha):
        problems.append(f"{where}: tool_sha {sha!r} is neither 7 to 40 lowercase hex digits nor '{UNRECORDED}'")
    for key in ("word_timeout_seconds", "max_memory_mb"):
        if row[key] == UNRECORDED:
            unrecorded.append("flags")
        elif not (row[key].isdigit() and int(row[key]) > 0):
            problems.append(f"{where}: {key} {row[key]!r} is neither a positive integer nor '{UNRECORDED}'")
    overrides = []
    if row["expect"] == UNRECORDED:
        unrecorded.append("flags")
    else:
        for item in row["expect"].split(";"):
            if item.strip() == "every-row":
                continue
            ((word, outcome),) = word_outcomes(item)
            if outcome not in OUTCOMES:
                problems.append(f"{where}: expect item {item!r} must be 'every-row' or word=outcome with outcome one of {sorted(OUTCOMES)}")
            else:
                overrides.append((word, outcome))
    if row["outcomes"] == UNRECORDED:
        unrecorded.append("outcomes")
        recorded = []
    elif row["outcomes"] == "-":
        recorded = []
    else:
        recorded = word_outcomes(row["outcomes"])
        for word, outcome in recorded:
            if outcome not in OUTCOMES:
                problems.append(f"{where}: outcome {word + '=' + str(outcome) if outcome else word!r} must be word=outcome with outcome one of {sorted(OUTCOMES)}")
            elif word not in words:
                problems.append(f"{where}: outcome names word {word!r} that words.yaml does not have")
    for word, outcome in overrides:
        if word not in words:
            problems.append(f"{where}: expect names word {word!r} that words.yaml does not have")
        if row["outcomes"] != UNRECORDED and (word, outcome) not in recorded:
            problems.append(f"{where}: expect has {word}={outcome} but outcomes does not record it")
    source = row["source"]
    if not source:
        problems.append(f"{where}: source is empty; say where the row comes from")
    named = re.search(r"unrecoverable:\s*([a-z_]+(?:,[a-z_]+)*)", source)
    named = set(named.group(1).split(",")) if named else set()
    missing = sorted(set(unrecorded) - named)
    if missing:
        problems.append(f"{where}: {missing} are '{UNRECORDED}' but source has no 'unrecoverable: <fields>' note naming them (fields: tool_sha, flags, outcomes)")
    return problems


def refusal_problems(path, unwitnessed, witnessed):
    """Problems in the census of refusals: each case without a witness has exactly one well-formed row; no other row."""
    name = path.name
    problems, rows = [], {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines() if path.is_file() else [], 1):
        if not line.strip() or line.startswith("#"):
            continue
        cells = [c.strip() for c in line.split("\t")]
        if len(cells) != 4 or not all(cells):
            problems.append(f"{name}:{number}: expected 4 non-empty tab-separated columns (case, projector sha, step, cause)")
            continue
        case, sha, step, _cause = cells
        if case in rows:
            problems.append(f"{name}:{number}: {case} appears twice")
        rows[case] = cells
        if not re.fullmatch(r"[0-9a-f]{7,40}", sha):
            problems.append(f"{name}:{number}: projector sha {sha!r} is not 7 to 40 lowercase hex digits")
        if step not in REFUSAL_STEPS:
            problems.append(f"{name}:{number}: step {step!r} must be one of {sorted(REFUSAL_STEPS)}")
        if case in witnessed:
            problems.append(f"{name}:{number}: {case} has a witness; delete the row")
        elif case not in unwitnessed:
            problems.append(f"{name}:{number}: {case} is not a counted test case; delete the row")
    for case in sorted(unwitnessed - set(rows)):
        problems.append(f"{case}: no FieldWorks witness and no row in {name}; run `author` on it (docs/fieldworks-cannot-say.md, "
                        f"'Witness census and unmeasured assumptions.'): a witness if it succeeds, else a row in {name} with the refusal")
    return problems


def affix_process_info(project_path):
    """(has_affix_process, owner_glosses) for MoAffixProcess objects in project.fwdata.

    LoadAffixProcessAllomorph (HCLoader.cs 1384-1473) writes OutputOS verbatim without inserting '+', so rules backed by a
    MoAffixProcess are exempt from the '+' boundary check.
    """
    if not project_path:
        return False, set()
    root = ET.parse(project_path).getroot()
    by_guid = {rt.get("guid"): rt for rt in root.findall("rt") if rt.get("guid")}
    owners = {rt.get("ownerguid") for rt in root.findall("rt") if rt.get("class") == "MoAffixProcess" and rt.get("ownerguid")}
    if not owners:
        return False, set()
    labels = set()
    for owner in owners:
        entry = by_guid.get(owner)
        if entry is None:
            continue
        for sur in entry.findall("./SensesOS/objsur"):
            sense = by_guid.get(sur.get("guid"))
            if sense is not None:
                for gloss in sense.findall("./Gloss/AUni"):
                    if gloss.text and gloss.text.strip():
                        labels.add(gloss.text.strip())
    return True, labels


def affix_boundary_problems(fixture, grammar_path, project_path=None):
    """Problems when an active morphological subrule of a witnessed grammar lacks FieldWorks' '+' boundary (fpc#284, fpc#289).

    For MoAffixAllomorph entries, HCLoader.cs always writes '+' on the stem side of every affix it loads: trailing '+' on
    prefixes/proclitics (line 1650), leading '+' on suffixes/enclitics (line 1624), both sides on infixes (line 1598), and
    both halves on circumfixes (lines 1359-1361). Zero affixes keep '+' beside their null symbol ('^0+' or '+^0').
    MoAffixProcess entries go through LoadAffixProcessAllomorph (lines 1384-1473), which writes OutputOS verbatim without
    auto-adding '+', and are exempted when project_path is supplied. The table owning the stratum must declare '+' as a
    BoundaryDefinition, never as a SegmentDefinition.
    """
    has_affix_process, exempt_labels = affix_process_info(project_path)
    root = ET.parse(grammar_path).getroot()
    tables = {}
    for table in root.iter("CharacterDefinitionTable"):
        tid = table.get("id")
        bd_plus = any((r.text or "") == "+" for b in table.iter("BoundaryDefinition") for r in b.iter("Representation"))
        seg_plus = any((r.text or "") == "+" for s in table.iter("SegmentDefinition") for r in s.iter("Representation"))
        tables[tid] = (bd_plus, seg_plus)

    problems = []
    for stratum in root.iter("Stratum"):
        tid = stratum.get("characterDefinitionTable")
        has_bd_plus, has_seg_plus = tables.get(tid, (False, False))
        table_flagged_bd = False
        table_flagged_seg = False
        for mr in stratum.findall("./MorphologicalRuleDefinitions/MorphologicalRule"):
            if mr.get("isActive") == "no":
                continue
            rule_labels = {
                (v or "").strip()
                for v in (mr.findtext("Gloss"), mr.findtext("MorphemeId"), mr.findtext("Name"))
                if v and v.strip()
            }
            if rule_labels & exempt_labels:
                continue
            mid = mr.get("id") or mr.findtext("Name") or "?"
            for sr in mr.findall("./MorphologicalSubrules/MorphologicalSubrule"):
                sid = sr.get("id") or "?"
                out = sr.find("MorphologicalOutput")
                if out is None:
                    continue
                children = list(out)
                tags = [c.tag for c in children]
                if has_affix_process and any(t in {"ModifyFromInput", "InsertSimpleContext"} for t in tags):
                    continue
                inserts = [(c.findtext("PhoneticShape") or "") for c in children if c.tag == "InsertSegments"]
                issue = None
                if tags == ["InsertSegments", "CopyFromInput"]:
                    if not inserts[0].endswith("+"):
                        issue = f"prefix inserts {inserts[0]!r} without trailing '+'"
                elif tags == ["CopyFromInput", "InsertSegments"]:
                    if not inserts[0].startswith("+"):
                        issue = f"suffix inserts {inserts[0]!r} without leading '+'"
                elif tags == ["CopyFromInput", "InsertSegments", "CopyFromInput"]:
                    copies = [c.get("index") for c in children if c.tag == "CopyFromInput"]
                    if copies[0] == copies[1]:
                        # [...]-style reduplication: stem + before + stem (HCLoader.cs 1504, 1507-1508).
                        if not inserts[0].startswith("+"):
                            issue = f"reduplication inserts {inserts[0]!r} without leading '+'"
                    else:
                        # Infix: left + form + right (HCLoader.cs 1597-1599).
                        if not (inserts[0].startswith("+") and inserts[0].endswith("+")):
                            issue = f"infix inserts {inserts[0]!r} without '+' on both sides"
                elif tags == ["InsertSegments", "CopyFromInput", "InsertSegments"]:
                    if not (inserts[0].endswith("+") and inserts[1].startswith("+")):
                        issue = f"circumfix inserts {inserts!r} without '+' on both sides of the stem"
                elif tags == ["CopyFromInput", "InsertSegments", "CopyFromInput", "InsertSegments"]:
                    copies = [c.get("index") for c in children if c.tag == "CopyFromInput"]
                    if copies[0] == copies[1]:
                        # [...]-style reduplication with trailing text (HCLoader.cs 1504, 1507-1512).
                        if not inserts[0].startswith("+"):
                            issue = f"reduplication inserts {inserts!r} without leading '+' after first stem copy"
                    elif not (inserts[0].startswith("+") and inserts[0].endswith("+") and inserts[1].startswith("+")):
                        issue = f"output {tags} inserts {inserts!r} without '+' on stem boundaries"
                elif tags == ["CopyFromInput"]:
                    issue = "copy-only output has no '+' boundary"
                elif "InsertSegments" in tags and not any("+" in s for s in inserts):
                    issue = f"output {tags} inserts {inserts!r} without '+' boundary"
                if issue:
                    problems.append(f"{fixture}: {mid}/{sid}: {issue} (FieldWorks writes '+' beside every affix; HCLoader.cs, fpc#289)")
                elif any("+" in s for s in inserts):
                    if has_seg_plus and not table_flagged_seg:
                        problems.append(f"{fixture}: table {tid!r} spells '+' as a SegmentDefinition instead of a BoundaryDefinition")
                        table_flagged_seg = True
                    elif not has_bd_plus and not table_flagged_bd:
                        problems.append(f"{fixture}: table {tid!r} uses '+' in morphological rules but lacks a BoundaryDefinition for '+'")
                        table_flagged_bd = True
    return problems


def main() -> int:
    problems, checked = [], 0
    minimums = entity_minimums()
    entity_seen = set()
    stale = set(read_table(STALE_FILE))
    hashes = read_table(HASH_FILE)
    meta, meta_read = read_meta()
    problems.extend(meta_read)
    seen = set()
    unwitnessed = set()
    for directory in fixture_dirs() + fixture_dirs(groups=(STRESS_GROUP,)):
        witness = directory / "fieldworks"
        if not witness.is_dir():
            unwitnessed.add(fixture_id(directory))
            continue
        checked += 1
        name = witness.relative_to(ROOT).as_posix()
        entries = sorted(p.name for p in witness.iterdir())
        if entries != ["WritingSystemStore", "phonology-mutations.yaml", "project.fwdata"]:
            problems.append(f"{name}: unexpected contents {entries}")
            continue
        store = witness / "WritingSystemStore"
        for item in sorted(store.iterdir()):
            if item.suffix != ".ldml":
                problems.append(f"{name}/WritingSystemStore: only .ldml files are allowed, found {item.name}")
                continue
            try:
                tree = ET.parse(item)
            except ET.ParseError as error:
                problems.append(f"{item.relative_to(ROOT).as_posix()}: not well-formed XML: {error}")
                continue
            ldml = item.relative_to(ROOT).as_posix()
            extra = sorted({child.tag for child in tree.getroot()} - LDML_ELEMENTS)
            if extra:
                problems.append(f"{ldml}: not minimal, unexpected top-level elements {extra}")
            if item.stat().st_size > LDML_MAX_BYTES:
                problems.append(f"{ldml}: {item.stat().st_size} bytes exceeds the {LDML_MAX_BYTES} byte minimal-LDML limit")
        project = witness / "project.fwdata"
        try:
            ET.parse(project)
        except ET.ParseError as error:
            problems.append(f"{name}/project.fwdata: not well-formed XML: {error}")
        manifest = (witness / "phonology-mutations.yaml").read_text(encoding="utf-8-sig")
        if not re.search(r"^version:\s*1\s*$", manifest, re.M):
            problems.append(f"{name}/phonology-mutations.yaml: version must be 1")
        declared = re.search(r"^base_sha256:\s*([0-9a-f]{64})\s*$", manifest, re.M)
        actual = hashlib.sha256(project.read_bytes()).hexdigest()
        if not declared:
            problems.append(f"{name}/phonology-mutations.yaml: base_sha256 missing")
        elif declared.group(1) != actual:
            problems.append(f"{name}: base_sha256 {declared.group(1)[:12]}... != project.fwdata {actual[:12]}...")
        fixture = fixture_id(directory)
        seen.add(fixture)
        if fixture not in meta:
            problems.append(f"{fixture}: no row in {META_FILE.name} (tool sha, verify-parity flags, per-word outcomes)")
        else:
            words = {w["word"] for w in expand_words(load_words(directory / "words.yaml"))}
            problems.extend(meta_problems(fixture, meta[fixture], words))
        if fixture in minimums:
            entity_seen.add(fixture)
            problems.extend(entity_problems(fixture, project, minimums[fixture]))
        problems.extend(affix_boundary_problems(fixture, directory / "grammar.xml", project))
        recorded = hashes.get(fixture)
        if recorded:
            current = sha256_text(directory / "grammar.xml")
            if recorded != current:
                problems.append(f"{name}: {HASH_FILE.name} has {recorded[:12]}... but grammar.xml is {current[:12]}...; "
                                "the witness is stale, regenerate it (do not just update the hash)")
            if fixture in stale:
                problems.append(f"{fixture}: listed in both {STALE_FILE.name} and {HASH_FILE.name}; keep one row")
        elif fixture not in stale:
            problems.append(f"{fixture}: no row in {HASH_FILE.name} or {STALE_FILE.name}")
    problems.extend(refusal_problems(REFUSAL_FILE, unwitnessed, seen))
    for table, rows in ((STALE_FILE, stale), (HASH_FILE, set(hashes)), (META_FILE, set(meta))):
        for fixture in sorted(rows - seen):
            problems.append(f"{table.name}: {fixture} has no witness; delete the row")
    for fixture in sorted(set(minimums) - entity_seen):
        problems.append(f"{ENTITY_FILE.name}: {fixture} has no witness; delete the row")
    for problem in problems:
        print(problem)
    print(f"fwdata: {checked} witness directories, {len(unwitnessed)} refusals listed, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
