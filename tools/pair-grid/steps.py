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
    # not applied to a word: an affix template slot constrains whether M0 is required/optional in a final/non-final template
    "T": dict(name="template", kind="template", dirs="-", gap=False, parts=False,
              loader="HCLoader.LoadAffixTemplate"),
    # not applied to a word: an MPR/exception feature gates a phonological or morphological rule
    "F": dict(name="exception feature", kind="feature", dirs="-", gap=False, parts=False,
              loader="HCLoader.LoadMprFeature (requiredMPRFeatures / excludedMPRFeatures)"),
    # truncation affix process rule (M0) dropping the first or last stem segment
    "U": dict(name="truncate", kind="truncate", dirs="-", gap=False, parts=False,
              loader="HCLoader.LoadAffixProcessAllomorph (truncation: CopyFromInput dropping edge segment)"),
    # clitic rule (M0) placed on the Clitics stratum before an empty Surface stratum
    "L": dict(name="stratum", kind="stratum", dirs="-", gap=False, parts=False,
              loader="HCLoader.LoadLanguage (Morphology, Clitics, Surface strata)"),
}

COOCCUR_ADJS = ("adjacentToLeft", "adjacentToRight", "somewhereToLeft", "somewhereToRight", "anywhere")
TEMPLATE_MODES = ("final:required", "final:optional", "nonfinal:required", "nonfinal:optional")
FEATURE_MATCH_TYPES = ("all", "any")
FEATURE_PHON_GATES = ("phon_req", "phon_excl", "morph_req")
FEATURE_MORPH_GATES = ("morph_req",)
TRUNCATE_MODES = ("trunc:first", "trunc:last")
STRATUM_MODES = ("clitic:enclitic", "clitic:proclitic")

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


def rule_xml(rule, bare=False):
    """A phonological rule: rewrite {name, dir, lhs, subs:[(rhs, left, right)], req_mpr?, excl_mpr?} or metathesis {name, dir, pair}."""
    name, direction = rule["name"], DIR_XML[rule["dir"]]
    if rule["kind"] == "metathesis":
        x, y = rule["pair"]
        return (f'<MetathesisRule id="{name}" multipleApplicationOrder="{direction}" leftSwitch="{name}_1" rightSwitch="{name}_0">'
                f"<Name>{name}</Name><StructuralDescription><PhoneticTemplate><PhoneticSequence>"
                f'{_seg(x, name + "_0")}{_seg(y, name + "_1")}</PhoneticSequence></PhoneticTemplate></StructuralDescription></MetathesisRule>')
    lhs = "".join(_seg(c) for c in rule["lhs"])
    mpr_attr = ""
    if not bare:
        if rule.get("req_mpr"):
            mpr_attr += f' requiredMPRFeatures="{" ".join(rule["req_mpr"])}"'
        if rule.get("excl_mpr"):
            mpr_attr += f' excludedMPRFeatures="{" ".join(rule["excl_mpr"])}"'
    subs = ""
    for rhs, left, right in rule["subs"]:
        env = _env("L", left) + _env("R", right)
        subs += (f"<PhonologicalSubrule{mpr_attr}><PhoneticOutput><PhoneticSequence>" + "".join(_seg(c) for c in rhs)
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


def morph_xml(name, shape, mpr=None, bare=False, slot_rule=False, clitic=False):
    """The XML of a morphological step, in the output order HCLoader writes."""
    what, arg = shape.split(":")
    mpr = mpr or {}
    out_mpr = f' MPRFeatures="{" ".join(mpr["out"])}"' if mpr.get("out") else ""
    if what == "cmp":
        order = [_copy(name + "n"), _ins("+"), _copy(name + "h")]
        if arg == "head":
            order.reverse()
        h_prod = f' headProdRestrictionsMprFeatures="{" ".join(mpr["head_prod"])}"' if (not bare and mpr.get("head_prod")) else ""
        n_prod = f' nonHeadProdRestrictionsMprFeatures="{" ".join(mpr["nonhead_prod"])}"' if (not bare and mpr.get("nonhead_prod")) else ""
        return (f'<CompoundingRule id="{name}" headPartsOfSpeech="v" nonHeadPartsOfSpeech="v" outputPartOfSpeech="v"{h_prod}{n_prod}><Name>{name}</Name>'
                f"<CompoundingSubrules><CompoundingSubrule><HeadMorphologicalInput>{_part(name + 'h', 1, -1)}</HeadMorphologicalInput>"
                f"<NonHeadMorphologicalInput>{_part(name + 'n', 1, -1)}</NonHeadMorphologicalInput>"
                f"<MorphologicalOutput{out_mpr}>{''.join(order)}</MorphologicalOutput></CompoundingSubrule></CompoundingSubrules></CompoundingRule>")
    hint = ""
    p, q = name + "p", name + "q"
    if what == "suf":
        parts, out = _part(p, 1, -1), _copy(p) + _ins("+" + arg)
    elif what == "pre":
        parts, out = _part(p, 1, -1), _ins(arg + "+") + _copy(p)
    elif what == "inf":
        parts, out = _part(p, 1, 1) + _part(q, 1, -1), _copy(p) + _ins("+" + arg + "+") + _copy(q)
    elif what == "trunc":
        drop, keep = name + "d", name + "k"
        if arg == "first":
            parts, out = _part(drop, 1, 1) + _part(keep, 0, -1), _copy(keep)
        else:
            parts, out = _part(keep, 0, -1) + _part(drop, 1, 1), _copy(keep)
    elif arg == "full":
        parts, out, hint = _part(p, 1, -1), _copy(p) + _ins("+") + _copy(p), "suffix"
    elif arg == "first":
        parts, out, hint = _part(p, 1, 1) + _part(q, 0, -1), _copy(p) + _ins("+") + _copy(p) + _copy(q), "prefix"
    else:
        parts, out, hint = _part(q, 0, -1) + _part(p, 1, 1), _copy(q) + _copy(p) + _ins("+") + _copy(p), "suffix"
    in_req = f' requiredMPRFeatures="{" ".join(mpr["req"])}"' if (not bare and mpr.get("req")) else ""
    attr = out_mpr + (f' redupMorphType="{hint}"' if hint else "")
    if clitic:
        pos_attrs = ""
    else:
        out_pos = "" if slot_rule else ' outputPartOfSpeech="v"'
        pos_attrs = f' requiredPartsOfSpeech="v"{out_pos}'
    return (f'<MorphologicalRule id="{name}"{pos_attrs}><Name>{name}</Name>'
            f'<MorphologicalSubrules><MorphologicalSubrule id="{name}s"><MorphologicalInput{in_req}>{parts}</MorphologicalInput>'
            f"<MorphologicalOutput{attr}>{out}</MorphologicalOutput></MorphologicalSubrule></MorphologicalSubrules>"
            f"<MorphemeId>{name}</MorphemeId></MorphologicalRule>")


def grammar_xml(config):
    """config: {roots:[str], phon:[rule], morph:[(name, shape)], rule_first: bool, stem?: [roots with a stem-named form,
    the root + c], cooccur?: [{level, primary, others, adj}], template?: {final, optional, slot_rules, follow_pos?},
    feature?: {features, match_type, group_name, root_features?, morph_out?, morph_req?, comp_head_prod?, comp_nonhead_prod?},
    truncate?: {mode}, stratum?: {mode, clitic_rule},
    bare?: remove stem names, co-occurrence rules, affix template, MPR feature gates, truncation rule, or move clitic rule
    onto Morphology to spell every word the forms could make}"""
    bare = bool(config.get("bare"))
    feats = {"a": ("P", "P"), "b": ("P", "M"), "c": ("M", "P"), "d": ("M", "M")}
    segs = "".join(
        f'<SegmentDefinition id="c_{c}"><Representations><Representation>{c}</Representation></Representations>'
        f'<FeatureValue feature="f" symbolValues="f{v[0]}"/><FeatureValue feature="g" symbolValues="g{v[1]}"/></SegmentDefinition>'
        for c, v in feats.items())
    feat_cfg = config.get("feature") or {}
    planned_slots = set((config.get("template") or {}).get("slot_rules", ()))
    trunc_cfg = config.get("truncate")
    strat_cfg = config.get("stratum")
    clitic_rule = strat_cfg["clitic_rule"] if (strat_cfg and not bare) else None
    active_morph = [item for item in config["morph"] if not (bare and trunc_cfg and item[0] == "M0")]
    morph = []
    clitic_morph = []
    for n, s in active_morph:
        mpr = dict(
            out=feat_cfg.get("morph_out", {}).get(n),
            req=feat_cfg.get("morph_req", {}).get(n),
            head_prod=feat_cfg.get("comp_head_prod") if s.startswith("cmp") else None,
            nonhead_prod=feat_cfg.get("comp_nonhead_prod") if s.startswith("cmp") else None,
        )
        is_clitic = n == clitic_rule
        rendered = morph_xml(n, s, mpr=mpr if any(mpr.values()) else None, bare=bare,
                             slot_rule=n in planned_slots, clitic=is_clitic)
        if is_clitic:
            clitic_morph.append(rendered)
        else:
            morph.append(rendered)
    tpl_cfg = None if bare else config.get("template")
    follow_pos = (config.get("template") or {}).get("follow_pos")
    extra_pos = f'<PartOfSpeech id="{follow_pos}"><Name>{follow_pos}</Name></PartOfSpeech>' if follow_pos else ""
    if follow_pos:
        morph = [m.replace('id="M2" requiredPartsOfSpeech="v" outputPartOfSpeech="v"',
                           f'id="M2" requiredPartsOfSpeech="v" outputPartOfSpeech="{follow_pos}"') for m in morph]
    slot_set = set(tpl_cfg["slot_rules"]) if tpl_cfg else set()
    mrules = " ".join(n for n, _ in active_morph if n not in slot_set and n != clitic_rule)
    phon = config["phon"]
    prules = " ".join(r["name"] for r in phon)
    stem = config.get("stem", [])
    name = "" if bare else ' stemName="sn"'

    def forms(r):
        extra = f'<Allomorph id="s_{r}"{name}><PhoneticShape>{r}c</PhoneticShape></Allomorph>' if r in stem else ""
        return f'<Allomorph id="a_{r}"><PhoneticShape>{r}</PhoneticShape></Allomorph>{extra}'

    root_feats = feat_cfg.get("root_features", {})
    entries = "".join(
        f'<LexicalEntry id="e_{r}" partOfSpeech="v"'
        + (f' ruleFeatures="{" ".join(root_feats[r])}"' if root_feats.get(r) else "")
        + f"><Allomorphs>{forms(r)}</Allomorphs>"
        f"<MorphemeId>r.{r}</MorphemeId></LexicalEntry>" for r in config["roots"])
    head_features = mpr_features = stem_names = ""
    if feat_cfg.get("features"):
        fdefs = "".join(f'<MorphologicalPhonologicalRuleFeature id="{fid}">{fid}</MorphologicalPhonologicalRuleFeature>'
                        for fid in feat_cfg["features"])
        fgrp = (f'<MorphologicalPhonologicalRuleFeatureGroup matchType="{feat_cfg["match_type"]}" outputType="overwrite" '
                f'features="{" ".join(feat_cfg["features"])}"><Name>{feat_cfg["group_name"]}</Name>'
                f"</MorphologicalPhonologicalRuleFeatureGroup>")
        mpr_features = f"<MorphologicalPhonologicalRuleFeatures>{fdefs}{fgrp}</MorphologicalPhonologicalRuleFeatures>"
    if stem:
        head_features = ('<HeadFeatures><SymbolicFeature id="case"><Name>case</Name><Symbols><Symbol id="ill">ill</Symbol>'
                         "</Symbols></SymbolicFeature></HeadFeatures>")
        stem_names = ('<StemNames><StemName id="sn" partsOfSpeech="v"><Name>sn</Name><Regions><Region><AssignedHeadFeatures>'
                      '<FeatureValue feature="case" symbolValues="ill"/></AssignedHeadFeatures></Region></Regions></StemName></StemNames>')
        morph = [m.replace("<MorphemeId>M0</MorphemeId>", '<OutputHeadFeatures><FeatureValue feature="case" symbolValues="ill"/>'
                           "</OutputHeadFeatures><MorphemeId>M0</MorphemeId>") for m in morph]
    affix_templates = ""
    if tpl_cfg:
        final = "true" if tpl_cfg["final"] else "false"
        opt = "true" if tpl_cfg["optional"] else "false"
        affix_templates = (f'<AffixTemplates><AffixTemplate final="{final}" requiredPartsOfSpeech="v"><Name>tpl</Name>'
                           f'<Slot optional="{opt}" morphologicalRules="{" ".join(tpl_cfg["slot_rules"])}">'
                           f"<Name>s0</Name></Slot></AffixTemplate></AffixTemplates>")

    def stratum(name, mr, pr, ent, body, tpls="", morder="unordered", cyclicity=None):
        cyc = f' cyclicity="{cyclicity}"' if cyclicity else ""
        attrs = f'characterDefinitionTable="t"{cyc} morphologicalRuleOrder="{morder}" phonologicalRuleOrder="linear"'
        if mr:
            attrs += f' morphologicalRules="{mr}"'
        if pr:
            attrs += f' phonologicalRules="{pr}"'
        defs = f"<MorphologicalRuleDefinitions>{body}</MorphologicalRuleDefinitions>" if body else ""
        lex = f"<LexicalEntries>{ent}</LexicalEntries>" if ent else ""
        return f"<Stratum {attrs}><Name>{name}</Name>{defs}{tpls}{lex}</Stratum>"

    if strat_cfg:
        if bare:
            strata = stratum("Morphology", mrules, prules, entries, "".join(morph), affix_templates, cyclicity="noncyclic")
        else:
            strata = (stratum("Morphology", mrules, prules, entries, "".join(morph), affix_templates, cyclicity="noncyclic")
                      + stratum("Clitics", clitic_rule, "", "", "".join(clitic_morph), cyclicity="noncyclic")
                      + stratum("Surface", "", "", "", "", morder="linear", cyclicity="noncyclic"))
    elif config.get("rule_first"):
        strata = stratum("S1", "", prules, entries, "") + stratum("S2", mrules, "", "", "".join(morph), affix_templates)
    else:
        strata = stratum("S1", mrules, prules, entries, "".join(morph), affix_templates)
    pdefs = "".join(rule_xml(r, bare=bare) for r in phon)
    pdefs = f"<PhonologicalRuleDefinitions>{pdefs}</PhonologicalRuleDefinitions>" if pdefs else ""
    cooccur = [] if bare else config.get("cooccur", [])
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
        f'<PartsOfSpeech><PartOfSpeech id="v"><Name>v</Name></PartOfSpeech>{extra_pos}</PartsOfSpeech>'
        '<PhonologicalFeatureSystem><SymbolicFeature id="f"><Name>f</Name><Symbols><Symbol id="fP">+</Symbol><Symbol id="fM">-</Symbol></Symbols></SymbolicFeature>'
        '<SymbolicFeature id="g"><Name>g</Name><Symbols><Symbol id="gP">+</Symbol><Symbol id="gM">-</Symbol></Symbols></SymbolicFeature></PhonologicalFeatureSystem>'
        f"{head_features}{mpr_features}{stem_names}"
        f'<CharacterDefinitionTable id="t"><Name>t</Name><SegmentDefinitions>{segs}</SegmentDefinitions>'
        '<BoundaryDefinitions><BoundaryDefinition id="bdry"><Representations><Representation>+</Representation></Representations></BoundaryDefinition></BoundaryDefinitions></CharacterDefinitionTable>'
        '<NaturalClasses><FeatureNaturalClass id="ncAny"><Name>Any</Name></FeatureNaturalClass></NaturalClasses>'
        f"{pdefs}<Strata>{strata}</Strata>{co_xml}</Language></HermitCrabInput>\n")
