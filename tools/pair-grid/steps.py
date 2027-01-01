"""The step table. One entry per letter: how the step is put in a grammar (its variants and its XML) and how to tell
where it acted (`kind`, `gap`, `parts`). A later condition (template slot, stratum, stem name, exception feature,
truncation, co-occurrence) is a new entry here; formulas.py and run.py only read the table."""

SEGMENTS = "abcd"  # a b c appear in roots; d is only ever produced by a rule


def rewrite_env_options(x, y):
    """(left, right) environments of a rewrite step; None = nothing, '#' = word edge."""
    return [(None, None), (x, None), (None, x), (y, None), (None, y), ("#", None), (None, "#")]


STEPS = {
    # kind: rewrite | metathesis | morph.  gap: the step's place is a gap between sounds.  parts: it has two parts
    # another step can sit between.  dirs: L left to right, R right to left, M simultaneous; "-" none.
    "D": dict(name="delete", kind="rewrite", dirs="LRM", gap=True, parts=False, widths=[1],
              loader="HCLoader.LoadRewriteRule (empty StrucChange)"),
    "I": dict(name="insert", kind="rewrite", dirs="LRM", gap=True, parts=False, widths=[1],
              loader="HCLoader.LoadRewriteRule (empty StrucDesc)"),
    "J": dict(name="insert two", kind="rewrite", dirs="LRM", gap=True, parts=False, widths=[2],
              loader="HCLoader.LoadRewriteRule (empty StrucDesc, two segments in StrucChange)"),
    "C": dict(name="change", kind="rewrite", dirs="LRM", gap=False, parts=True, widths=[1, 2],
              loader="HCLoader.LoadRewriteRule"),
    "E": dict(name="expand", kind="rewrite", dirs="LRM", gap=False, parts=True, widths=[1],
              loader="HCLoader.LoadRewriteRule (1->2 StrucChange)"),
    "M": dict(name="merge", kind="rewrite", dirs="LRM", gap=False, parts=True, widths=[2],
              loader="HCLoader.LoadRewriteRule (2->1 StrucChange)"),
    "S": dict(name="swap", kind="metathesis", dirs="LR", gap=False, parts=True,
              pairs=[("a", "b"), ("b", "a"), ("b", "c"), ("a", "c")],
              loader="HCLoader.LoadMetathesisRule"),
    "A": dict(name="affix", kind="morph", dirs="-", gap=True, parts=False,
              shapes=["suf:a", "suf:b", "suf:ab", "pre:a", "pre:ba"],
              loader="HCLoader.LoadFormAffixProcessAllomorph (prefix, suffix)"),
    "X": dict(name="infix", kind="morph", dirs="-", gap=True, parts=True, shapes=["inf:a", "inf:b", "inf:ab"],
              loader="HCLoader.LoadFormAffixProcessAllomorph (infix)"),
    "R": dict(name="copy", kind="morph", dirs="-", gap=True, parts=True, shapes=["red:first", "red:full", "red:last"],
              loader="HCLoader.LoadFormAffixProcessAllomorph ([...] forms)"),
    "K": dict(name="compound", kind="morph", dirs="-", gap=True, parts=True, shapes=["cmp:head", "cmp:nonhead"],
              loader="HCLoader.LoadEndoCompoundingRule"),
    # not applied to a word: some roots get a second form under a stem name, and an affix M0 assigns its region
    "N": dict(name="stem name", kind="stem", dirs="-", gap=False, parts=False,
              loader="HCLoader.LoadRootAllomorph (StemNameRA) and the stem name loop (m_stemNames)"),
    # not applied to a word: a morpheme or allomorph co-occurrence prohibition restricts co-occurring forms
    "O": dict(name="co-occurrence", kind="cooccur", dirs="-", gap=False, parts=False,
              loader="HCLoader.LoadMorphemeCoOccurrenceRules / LoadAllomorphCoOccurrenceRules"),
}

COOCCUR_ADJS = ("adjacentToLeft", "adjacentToRight", "somewhereToLeft", "somewhereToRight", "anywhere")

DIR_XML = {"L": "leftToRightIterative", "R": "rightToLeftIterative", "M": "simultaneous"}


def _seg(c, ident=None):
    return f'<Segment{f" id=\"{ident}\"" if ident else ""} segment="c_{c}"/>'


def _env(side, value):
    tag = "LeftEnvironment" if side == "L" else "RightEnvironment"
    if value is None:
        return ""
    if value == "#":
        attr = "initialBoundaryCondition" if side == "L" else "finalBoundaryCondition"
        return f'<{tag}><PhoneticTemplate {attr}="true"><PhoneticSequence/></PhoneticTemplate></{tag}>'
    return f"<{tag}><PhoneticTemplate><PhoneticSequence>{_seg(value)}</PhoneticSequence></PhoneticTemplate></{tag}>"


def rule_xml(rule):
    """A phonological rule: rewrite {name, dir, lhs, subs:[(rhs, left, right)]} or metathesis {name, dir, pair}."""
    name, direction = rule["name"], DIR_XML[rule["dir"]]
    if rule["kind"] == "metathesis":
        x, y = rule["pair"]
        return (f'<MetathesisRule id="{name}" multipleApplicationOrder="{direction}" leftSwitch="{name}_1" rightSwitch="{name}_0">'
                f"<Name>{name}</Name><StructuralDescription><PhoneticTemplate><PhoneticSequence>"
                f'{_seg(x, name + "_0")}{_seg(y, name + "_1")}</PhoneticSequence></PhoneticTemplate></StructuralDescription></MetathesisRule>')
    lhs = "".join(_seg(c) for c in rule["lhs"])
    subs = ""
    for rhs, left, right in rule["subs"]:
        env = _env("L", left) + _env("R", right)
        subs += ("<PhonologicalSubrule><PhoneticOutput><PhoneticSequence>" + "".join(_seg(c) for c in rhs)
                 + "</PhoneticSequence></PhoneticOutput>" + (f"<Environment>{env}</Environment>" if env else "") + "</PhonologicalSubrule>")
    return (f'<PhonologicalRule id="{name}" multipleApplicationOrder="{direction}"><Name>{name}</Name>'
            f"<PhoneticInput><PhoneticSequence>{lhs}</PhoneticSequence></PhoneticInput>"
            f"<PhonologicalSubrules>{subs}</PhonologicalSubrules></PhonologicalRule>")


def _part(ident, lo, hi):
    inner = '<SimpleContext naturalClass="ncAny"/>'
    if lo == hi == 1:
        return f'<PhoneticSequence id="{ident}">{inner}</PhoneticSequence>'
    return f'<PhoneticSequence id="{ident}"><OptionalSegmentSequence min="{lo}" max="{hi}">{inner}</OptionalSegmentSequence></PhoneticSequence>'


def _copy(i):
    return f'<CopyFromInput index="{i}"/>'


def _ins(s):
    return f"<InsertSegments><PhoneticShape>{s}</PhoneticShape></InsertSegments>"


def morph_xml(name, shape):
    """The XML of a morphological step, in the output order HCLoader writes."""
    what, arg = shape.split(":")
    if what == "cmp":
        order = [_copy(name + "n"), _ins("+"), _copy(name + "h")]
        if arg == "head":
            order.reverse()
        return (f'<CompoundingRule id="{name}" headPartsOfSpeech="v" nonHeadPartsOfSpeech="v" outputPartOfSpeech="v"><Name>{name}</Name>'
                f"<CompoundingSubrules><CompoundingSubrule><HeadMorphologicalInput>{_part(name + 'h', 1, -1)}</HeadMorphologicalInput>"
                f"<NonHeadMorphologicalInput>{_part(name + 'n', 1, -1)}</NonHeadMorphologicalInput>"
                f"<MorphologicalOutput>{''.join(order)}</MorphologicalOutput></CompoundingSubrule></CompoundingSubrules></CompoundingRule>")
    hint = ""
    p, q = name + "p", name + "q"
    if what == "suf":
        parts, out = _part(p, 1, -1), _copy(p) + _ins("+" + arg)
    elif what == "pre":
        parts, out = _part(p, 1, -1), _ins(arg + "+") + _copy(p)
    elif what == "inf":
        parts, out = _part(p, 1, 1) + _part(q, 1, -1), _copy(p) + _ins("+" + arg + "+") + _copy(q)
    elif arg == "full":
        parts, out, hint = _part(p, 1, -1), _copy(p) + _ins("+") + _copy(p), "suffix"
    elif arg == "first":
        parts, out, hint = _part(p, 1, 1) + _part(q, 0, -1), _copy(p) + _ins("+") + _copy(p) + _copy(q), "prefix"
    else:
        parts, out, hint = _part(q, 0, -1) + _part(p, 1, 1), _copy(q) + _copy(p) + _ins("+") + _copy(p), "suffix"
    attr = f' redupMorphType="{hint}"' if hint else ""
    return (f'<MorphologicalRule id="{name}" requiredPartsOfSpeech="v" outputPartOfSpeech="v"><Name>{name}</Name>'
            f'<MorphologicalSubrules><MorphologicalSubrule id="{name}s"><MorphologicalInput>{parts}</MorphologicalInput>'
            f"<MorphologicalOutput{attr}>{out}</MorphologicalOutput></MorphologicalSubrule></MorphologicalSubrules>"
            f"<MorphemeId>{name}</MorphemeId></MorphologicalRule>")


def grammar_xml(config):
    """config: {roots:[str], phon:[rule], morph:[(name, shape)], rule_first: bool, stem?: [roots with a stem-named form,
    the root + c], cooccur?: [{level, primary, others, adj}], bare?: remove the stem names or co-occurrence rules, to
    spell every word the forms could make}"""
    feats = {"a": ("P", "P"), "b": ("P", "M"), "c": ("M", "P"), "d": ("M", "M")}
    segs = "".join(
        f'<SegmentDefinition id="c_{c}"><Representations><Representation>{c}</Representation></Representations>'
        f'<FeatureValue feature="f" symbolValues="f{v[0]}"/><FeatureValue feature="g" symbolValues="g{v[1]}"/></SegmentDefinition>'
        for c, v in feats.items())
    morph = [morph_xml(n, s) for n, s in config["morph"]]
    mrules = " ".join(n for n, _ in config["morph"])
    phon = config["phon"]
    prules = " ".join(r["name"] for r in phon)
    stem = config.get("stem", [])
    name = "" if config.get("bare") else ' stemName="sn"'

    def forms(r):
        extra = f'<Allomorph id="s_{r}"{name}><PhoneticShape>{r}c</PhoneticShape></Allomorph>' if r in stem else ""
        return f'<Allomorph id="a_{r}"><PhoneticShape>{r}</PhoneticShape></Allomorph>{extra}'

    entries = "".join(
        f'<LexicalEntry id="e_{r}" partOfSpeech="v"><Allomorphs>{forms(r)}</Allomorphs>'
        f"<MorphemeId>r.{r}</MorphemeId></LexicalEntry>" for r in config["roots"])
    head_features = stem_names = ""
    if stem:
        head_features = ('<HeadFeatures><SymbolicFeature id="case"><Name>case</Name><Symbols><Symbol id="ill">ill</Symbol>'
                         "</Symbols></SymbolicFeature></HeadFeatures>")
        stem_names = ('<StemNames><StemName id="sn" partsOfSpeech="v"><Name>sn</Name><Regions><Region><AssignedHeadFeatures>'
                      '<FeatureValue feature="case" symbolValues="ill"/></AssignedHeadFeatures></Region></Regions></StemName></StemNames>')
        morph = [m.replace("<MorphemeId>M0</MorphemeId>", '<OutputHeadFeatures><FeatureValue feature="case" symbolValues="ill"/>'
                           "</OutputHeadFeatures><MorphemeId>M0</MorphemeId>") for m in morph]

    def stratum(name, mr, pr, ent, body):
        attrs = 'characterDefinitionTable="t" morphologicalRuleOrder="unordered" phonologicalRuleOrder="linear"'
        if mr:
            attrs += f' morphologicalRules="{mr}"'
        if pr:
            attrs += f' phonologicalRules="{pr}"'
        defs = f"<MorphologicalRuleDefinitions>{body}</MorphologicalRuleDefinitions>" if body else ""
        lex = f"<LexicalEntries>{ent}</LexicalEntries>" if ent else ""
        return f"<Stratum {attrs}><Name>{name}</Name>{defs}{lex}</Stratum>"

    if config.get("rule_first"):
        strata = stratum("S1", "", prules, entries, "") + stratum("S2", mrules, "", "", "".join(morph))
    else:
        strata = stratum("S1", mrules, prules, entries, "".join(morph))
    pdefs = "".join(rule_xml(r) for r in phon)
    pdefs = f"<PhonologicalRuleDefinitions>{pdefs}</PhonologicalRuleDefinitions>" if pdefs else ""
    cooccur = [] if config.get("bare") else config.get("cooccur", [])
    m_co, a_co = [], []
    for rule in cooccur:
        others = " ".join(rule["others"])
        if rule["level"] == "morpheme":
            m_co.append(f'<MorphemeCoOccurrenceRule isActive="yes" type="exclude" primaryMorpheme="{rule["primary"]}" '
                        f'otherMorphemes="{others}" adjacency="{rule["adj"]}"/>')
        else:
            a_co.append(f'<AllomorphCoOccurrenceRule isActive="yes" type="exclude" primaryAllomorph="{rule["primary"]}" '
                        f'otherAllomorphs="{others}" adjacency="{rule["adj"]}"/>')
    co_xml = ((f"<MorphemeCoOccurrenceRules>{''.join(m_co)}</MorphemeCoOccurrenceRules>" if m_co else "")
              + (f"<AllomorphCoOccurrenceRules>{''.join(a_co)}</AllomorphCoOccurrenceRules>" if a_co else ""))
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE HermitCrabInput SYSTEM "HermitCrabInput.dtd">\n'
        "<HermitCrabInput><Language><Name>Pair</Name>"
        '<PartsOfSpeech><PartOfSpeech id="v"><Name>v</Name></PartOfSpeech></PartsOfSpeech>'
        '<PhonologicalFeatureSystem><SymbolicFeature id="f"><Name>f</Name><Symbols><Symbol id="fP">+</Symbol><Symbol id="fM">-</Symbol></Symbols></SymbolicFeature>'
        '<SymbolicFeature id="g"><Name>g</Name><Symbols><Symbol id="gP">+</Symbol><Symbol id="gM">-</Symbol></Symbols></SymbolicFeature></PhonologicalFeatureSystem>'
        f"{head_features}{stem_names}"
        f'<CharacterDefinitionTable id="t"><Name>t</Name><SegmentDefinitions>{segs}</SegmentDefinitions>'
        '<BoundaryDefinitions><BoundaryDefinition id="bdry"><Representations><Representation>+</Representation></Representations></BoundaryDefinition></BoundaryDefinitions></CharacterDefinitionTable>'
        '<NaturalClasses><FeatureNaturalClass id="ncAny"><Name>Any</Name></FeatureNaturalClass></NaturalClasses>'
        f"{pdefs}<Strata>{strata}</Strata>{co_xml}</Language></HermitCrabInput>\n")
