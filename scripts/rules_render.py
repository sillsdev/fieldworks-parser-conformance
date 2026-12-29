"""Renders the rules of a grammar.xml in notation a linguist reads.

Every line comes from the XML. An element or attribute this module does not know is never skipped: the rendered
text says `[not rendered: ...]` where it stands, and `scripts/features.py check` fails on that mark.

A sound rule reads `h → ∅ / V _ V`: h is deleted between vowels. A class written by name is spelled out in the legend.
`#` is a word edge, `+` a morpheme boundary, `(X)` an optional X, `X*` any number of X, `X+` one or more.

Standard library only.
"""
import re
import xml.etree.ElementTree as ET

UNKNOWN = "not rendered"
ARROW = "→"
NOTHING = "∅"
SUBSCRIPTS = "₀₁₂₃₄₅₆₇₈₉"


def unknown(what: str) -> str:
    return f"[{UNKNOWN}: {what}]"


def meaningful(gloss: str, morpheme_id: str) -> str:
    """The gloss, or nothing when it only repeats the morpheme's name."""
    def plain(text):
        return re.sub(r"[^a-z0-9]", "", re.sub(r"^root\.|_.*$", "", text.lower()))

    return "" if plain(gloss) == plain(morpheme_id) else gloss


def code(text: str) -> str:
    return f"`{text}`"


class Grammar:
    def __init__(self, path):
        self.root = ET.parse(path).getroot()
        self.parents = {child: parent for parent in self.root.iter() for child in parent}
        self.by_id = {e.get("id"): e for e in self.root.iter() if e.get("id")}
        self.segments = {}
        for definition in self.root.iter("SegmentDefinition"):
            features = {f.get("feature"): set((f.get("symbolValues") or "").split()) for f in definition.findall(".//FeatureValue")}
            self.segments[definition.get("id")] = (self._spelling(definition), features)
        self.cited = set()  # affix rules a template on show refers to by name
        self.boundaries = {b.get("id"): self._spelling(b) for b in self.root.iter("BoundaryDefinition")}
        self.features = {}
        self.symbols = {}
        for feature in self.root.iter():
            if feature.tag in ("SymbolicFeature", "ComplexFeature"):
                self.features[feature.get("id")] = self.name(feature) or feature.get("id")
                for symbol in feature.iter("Symbol"):
                    self.symbols[symbol.get("id")] = (symbol.text or "").strip() or symbol.get("id")

    @staticmethod
    def _spelling(definition) -> str:
        return "/".join((r.text or "").strip() for r in definition.iter("Representation"))

    def name(self, element) -> str:
        return (element.findtext("Name") or (element.text or "")).strip() if element is not None else ""

    def stray(self, element, attributes=(), children=()) -> str:
        """The marks for whatever `element` holds that the caller does not render."""
        found = [unknown(f"{element.tag} {a}={element.get(a)!r}") for a in element.attrib
                 if a not in attributes and a != "id" and (a, element.get(a)) != ("isActive", "yes")]
        found += [unknown(f"<{c.tag}>") for c in element if c.tag not in children]
        return "".join(" " + mark for mark in found)

    def holder(self, element, *children) -> str:
        """The marks for a wrapper element, which only holds `children` and renders nothing of its own."""
        return "" if element is None else self.stray(element, (), children)

    # -- morphemes -------------------------------------------------------------------------------------------------

    def morpheme_elements(self, morpheme_id: str) -> list:
        return [e for e in self.root.iter() if e.tag in ("LexicalEntry", "MorphologicalRule", "RealizationalRule")
                and (e.findtext("MorphemeId") or "").strip() == morpheme_id]

    def gloss(self, morpheme_id: str) -> str:
        for element in self.morpheme_elements(morpheme_id):
            text = (element.findtext("Gloss") or element.findtext("Name") or "").strip()
            if text:
                return meaningful(text, morpheme_id)
        return ""

    def labelled(self, ref: str) -> str:
        """A morpheme, allomorph, category or feature id as a reader sees it."""
        element = self.by_id.get(ref)
        if element is None:
            return unknown(f"reference {ref!r}")
        if element.tag == "Allomorph":
            return code(self._shape(element))
        if element.tag == "LexicalEntry":
            form = self._shape(element.find(".//Allomorph"))
            return f"{code(form)} ‘{(element.findtext('Gloss') or '').strip()}’"
        if element.tag == "MorphologicalSubrule":
            return self._affix_form(element)
        text = (element.findtext("Gloss") or element.findtext("Name") or (element.text or "")).strip()
        return text or ref

    def _affix_form(self, subrule) -> str:
        """One form of an affix, named by the sounds it adds and by its affix."""
        owner = self.parents.get(subrule)
        while owner is not None and owner.tag not in ("MorphologicalRule", "RealizationalRule"):
            owner = self.parents.get(owner)
        name = (owner.findtext("Gloss") or owner.findtext("Name") or "").strip() if owner is not None else ""
        added = "".join((s.findtext("PhoneticShape") or "").strip() for s in subrule.iter("InsertSegments"))
        if added:
            return f"{code(added)} ‘{name}’"
        return f"a form of ‘{name}’" if name else unknown(f"affix form {subrule.get('id')!r}")

    def labels(self, refs: str, joiner=", ") -> str:
        return joiner.join(self.labelled(r) for r in (refs or "").split())

    # -- natural classes and patterns ------------------------------------------------------------------------------

    def members(self, natural_class) -> list:
        if natural_class.tag == "SegmentNaturalClass":
            return [self.segments[s.get("segment")][0] for s in natural_class.findall("Segment") if s.get("segment") in self.segments]
        wanted = {f.get("feature"): set((f.get("symbolValues") or "").split()) for f in natural_class.findall("FeatureValue")}
        return [spelling for spelling, have in self.segments.values()
                if all(have.get(feature, set()) & values for feature, values in wanted.items())]

    def is_any(self, natural_class) -> bool:
        return natural_class.tag == "FeatureNaturalClass" and not natural_class.findall("FeatureValue")

    def class_text(self, ref: str, legend: dict) -> str:
        natural_class = self.by_id.get(ref)
        if natural_class is None:
            return unknown(f"natural class {ref!r}")
        if self.is_any(natural_class):
            legend["X"] = "any sound"
            return "X"
        members = self.members(natural_class)
        if len(members) == 1:
            return members[0]
        name = self.name(natural_class) or ref
        legend[name] = " ".join(members) if members else "no sound of this grammar"
        return name

    def atom(self, element, legend: dict) -> str:
        tag = element.tag
        if tag == "SimpleContext":
            text = self.class_text(element.get("naturalClass"), legend)
            alphas = []
            variables = {v.get("id"): v for v in self.root.iter("VariableFeature")}
            for alpha in element.iter("AlphaVariable"):
                variable = variables.get(alpha.get("variableFeature"))
                if variable is None:
                    alphas.append(unknown(f"variable {alpha.get('variableFeature')!r}"))
                    continue
                feature = variable.get("phonologicalFeature")
                polarity = alpha.get("polarity", "plus")
                sign = {"plus": "", "minus": "−"}.get(polarity, unknown(f"polarity {polarity!r}"))
                alphas.append(f"{sign}{variable.get('name')} {self.features.get(feature, feature)}"
                              + self.stray(variable, ("name", "phonologicalFeature"))
                              + self.stray(alpha, ("variableFeature", "polarity")))
            if alphas:
                text += "[" + ", ".join(alphas) + "]"
            text += self.holder(element.find("AlphaVariables"), "AlphaVariable")
            return text + self.stray(element, ("naturalClass",), ("AlphaVariables",))
        if tag == "Segment":
            found = self.segments.get(element.get("segment"))
            return (found[0] if found else unknown(f"segment {element.get('segment')!r}")) + self.stray(element, ("segment",))
        if tag == "BoundaryMarker":
            return self.boundaries.get(element.get("boundary"), "+") + self.stray(element, ("boundary",))
        if tag == "Segments":
            return (element.findtext("PhoneticShape") or "").strip() + self.stray(element, (), ("PhoneticShape",))
        if tag == "OptionalSegmentSequence":
            inner = self.sequence(element, legend)
            stray = self.stray(element, ("min", "max"), [child.tag for child in element])
            if " " in inner:
                inner = f"({inner})"
            low, high = element.get("min", "0"), element.get("max", "-1")
            if (low, high) == ("0", "1"):
                return (inner if inner.startswith("(") else f"({inner})") + stray
            if (low, high) == ("0", "-1"):
                return inner + "*" + stray
            if (low, high) == ("1", "-1"):
                return inner + "+" + stray
            return f"{inner}{{{low},{'' if high == '-1' else high}}}{stray}"
        return unknown(f"<{tag}>")

    def sequence(self, element, legend: dict) -> str:
        if element is None:
            return ""
        text = " ".join(self.atom(child, legend) for child in element if not self._optional_boundaries(child))
        if element.tag == "PhoneticSequence":
            text += self.stray(element, (), [child.tag for child in element])
        return text

    @staticmethod
    def _optional_boundaries(element) -> bool:
        """True for "any boundaries here, or none", which every affix may hold and the notation leaves out."""
        inner = list(element)
        return (element.tag == "OptionalSegmentSequence" and element.get("min", "0") == "0" and bool(inner)
                and all(child.tag == "BoundaryMarker" for child in inner))

    def side(self, environment, side: str, legend: dict) -> str:
        holder = environment.find(side) if environment is not None else None
        if holder is None:
            return ""
        template = holder.find("PhoneticTemplate")
        if template is None:
            return unknown(f"{side} without a PhoneticTemplate")
        text = self.sequence(template.find("PhoneticSequence"), legend)
        if template.get("initialBoundaryCondition") == "true":
            text = ("# " + text).strip()
        if template.get("finalBoundaryCondition") == "true":
            text = (text + " #").strip()
        return text + self.holder(holder, "PhoneticTemplate") + self.template_stray(template)

    def template_stray(self, template) -> str:
        return self.stray(template, ("initialBoundaryCondition", "finalBoundaryCondition"), ("PhoneticSequence",))

    def required_environments(self, element, legend: dict) -> list:
        holder = element.find("RequiredEnvironments")
        if holder is None:
            return []
        found = " or ".join(code(self.environment(e, legend)) for e in holder.findall("Environment"))
        return [f"only where {found}{self.holder(holder, 'Environment')}"]

    def environment(self, environment, legend: dict) -> str:
        if environment is None:
            return ""
        left = self.side(environment, "LeftEnvironment", legend)
        right = self.side(environment, "RightEnvironment", legend)
        stray = self.stray(environment, (), ("LeftEnvironment", "RightEnvironment"))
        return (f"{left} _ {right}".strip() if left or right else "") + stray

    # -- sound rules -----------------------------------------------------------------------------------------------

    def phonological(self, rule, legend: dict) -> list:
        if rule.tag == "MetathesisRule":
            return self.metathesis(rule, legend)
        source = self.sequence(rule.find("PhoneticInput/PhoneticSequence"), legend) or NOTHING
        order = {"simultaneous": "all matches change at once", "rightToLeftIterative": "right to left",
                 "leftToRightIterative": "left to right", None: "left to right"}
        direction = order.get(rule.get("multipleApplicationOrder"), unknown(rule.get("multipleApplicationOrder", "")))
        lines = []
        for subrule in rule.findall("PhonologicalSubrules/PhonologicalSubrule"):
            output = subrule.find("PhoneticOutput")
            target = self.sequence(output.find("PhoneticSequence"), legend) or NOTHING
            text = f"{source} {ARROW} {target}"
            environment = self.environment(subrule.find("Environment"), legend)
            if environment:
                text += f" / {environment}"
            lines.append(code(text) + self.conditions(subrule)
                         + self.stray(subrule, ("requiredPartsOfSpeech", "requiredMPRFeatures", "excludedMPRFeatures"),
                                      ("PhoneticOutput", "Environment"))
                         + self.holder(output, "PhoneticSequence"))
        head = f"Sound rule ({direction})"
        stray = self.stray(rule, ("multipleApplicationOrder",), ("Name", "PhoneticInput", "PhonologicalSubrules", "VariableFeatures"))
        stray += self.holder(rule.find("PhoneticInput"), "PhoneticSequence")
        stray += self.holder(rule.find("PhonologicalSubrules"), "PhonologicalSubrule")
        stray += self.holder(rule.find("VariableFeatures"), "VariableFeature")
        if len(lines) == 1:
            return [f"{head}: {lines[0]}{stray}"]
        return [f"{head}, the first case that fits:{stray}"] + ["  " + line for line in lines]

    def metathesis(self, rule, legend: dict) -> list:
        template = rule.find("StructuralDescription/PhoneticTemplate")
        parts = list(template.find("PhoneticSequence"))
        ids = [p.get("id") for p in parts]
        switches = (rule.get("leftSwitch"), rule.get("rightSwitch"))
        if any(s not in ids for s in switches):
            return [f"Swap rule {unknown('switch that is not in the pattern')}"]
        texts = [self.atom(p, legend) for p in parts]
        first, second = sorted(ids.index(s) for s in switches)
        texts[first] += SUBSCRIPTS[1]
        texts[second] += SUBSCRIPTS[2]
        swapped = list(texts)
        swapped[first], swapped[second] = texts[second], texts[first]
        before, after = " ".join(texts), " ".join(swapped)
        if template.get("initialBoundaryCondition") == "true":
            before, after = "# " + before, "# " + after
        if template.get("finalBoundaryCondition") == "true":
            before, after = before + " #", after + " #"
        order = rule.get("multipleApplicationOrder", "leftToRightIterative")
        direction = {"rightToLeftIterative": "right to left",
                     "leftToRightIterative": "left to right"}.get(order, unknown(order))
        stray = self.stray(rule, ("leftSwitch", "rightSwitch", "multipleApplicationOrder"), ("Name", "StructuralDescription"))
        stray += self.holder(rule.find("StructuralDescription"), "PhoneticTemplate") + self.template_stray(template)
        stray += self.holder(template.find("PhoneticSequence"), *[p.tag for p in parts])
        return [f"Swap rule ({direction}): {code(f'{before} {ARROW} {after}')}{stray}"]

    # -- conditions shared by rules --------------------------------------------------------------------------------

    def conditions(self, element) -> str:
        found = []
        if element.get("requiredPartsOfSpeech"):
            found.append(f"only on {self.labels(element.get('requiredPartsOfSpeech'), ' or ')} words")
        if element.get("requiredMPRFeatures"):
            found.append(f"only for words marked {self.labels(element.get('requiredMPRFeatures'))}")
        if element.get("excludedMPRFeatures"):
            found.append(f"never for words marked {self.labels(element.get('excludedMPRFeatures'))}")
        return f" ({'; '.join(found)})" if found else ""

    def feature_values(self, element, attributes=()) -> str:
        found = []
        for value in element.findall("FeatureValue"):
            feature = self.features.get(value.get("feature"), value.get("feature"))
            if value.get("symbolValues"):
                found.append(f"{feature} = " + " or ".join(self.symbols.get(s, s) for s in value.get("symbolValues").split())
                             + self.stray(value, ("feature", "symbolValues")))
            else:
                found.append(f"{feature} [{self.feature_values(value, ('feature',))}]")
        return ", ".join(found) + self.stray(element, attributes, ("FeatureValue",))

    # -- affixes ---------------------------------------------------------------------------------------------------

    def operation(self, morphological_input, output, legend: dict) -> str:
        """What one affix form does to a stem."""
        parts = morphological_input.findall("PhoneticSequence")
        stray = ""
        ids = [p.get("id") for p in parts]
        anything = len(parts) == 1 and self._is_stretch(parts[0])
        steps, used = [], []
        for step in output:
            if step.tag == "CopyFromInput":
                index = ids.index(step.get("index")) if step.get("index") in ids else -1
                used.append(index)
                stray += self.stray(step, ("index",))
                steps.append(("copy", index, ""))
            elif step.tag == "ModifyFromInput":
                index = ids.index(step.get("index")) if step.get("index") in ids else -1
                used.append(index)
                stray += self.stray(step, ("index",), ("SimpleContext",))
                steps.append(("change", index, self.atom(step.find("SimpleContext"), legend)))
            elif step.tag == "InsertSegments":
                steps.append(("add", None, (step.findtext("PhoneticShape") or "").strip()
                              + self.stray(step, ("characterDefinitionTable",), ("PhoneticShape",))))
            elif step.tag == "InsertSimpleContext":
                stray += self.stray(step, (), ("SimpleContext",))
                steps.append(("add", None, self.atom(step.find("SimpleContext"), legend)))
            else:
                steps.append(("add", None, unknown(f"<{step.tag}>")))
        if anything and used == [0] and all(kind != "change" for kind, _, _ in steps):
            at = [kind for kind, _, _ in steps].index("copy")
            before = "".join(t for _, _, t in steps[:at])
            after = "".join(t for _, _, t in steps[at + 1:])
            zero = lambda text: text and not text.strip("^*&0∅+ ")
            if (zero(before) or not before) and (zero(after) or not after):
                return (f"adds nothing audible (a zero form, written {code(before + after)})" if before + after
                        else "adds nothing") + stray
            if before and after:
                return f"adds {code(before)} before the stem and {code(after)} after it{stray}"
            return (f"adds {code(before)} before the stem" if before else f"adds {code(after)} after the stem") + stray
        if anything and used == [0, 0] and all(kind == "copy" for kind, _, _ in steps):
            return "copies the whole stem, so it stands twice" + stray

        def number(index):
            return str(index + 1) if index >= 0 else unknown("copy of a part that is not there")

        pieces = " ".join(f"[{i + 1}: {self.sequence(p, legend)}]" for i, p in enumerate(parts))
        result = []
        for kind, index, text in steps:
            result.append(number(index) if kind == "copy" else
                          f"{number(index)}({ARROW}{text})" if kind == "change" else text)
        removed = [str(i + 1) for i in range(len(parts)) if i not in used]
        text = f"splits the stem as {code(pieces)} and builds {code(' '.join(result))}"
        if removed:
            text += f"; part {', '.join(removed)} is removed"
        return text + stray

    def _is_stretch(self, sequence) -> bool:
        """True for a part that takes any run of sounds, with nothing further to say about it."""
        children = [child for child in sequence if not self._optional_boundaries(child)]
        if len(children) != 1 or children[0].tag != "OptionalSegmentSequence" or children[0].get("max", "-1") != "-1":
            return False
        run = children[0]
        inner = list(run)
        natural_class = self.by_id.get(inner[0].get("naturalClass")) if len(inner) == 1 else None
        return (natural_class is not None and self.is_any(natural_class) and run.get("min", "0") in ("0", "1")
                and not self.stray(sequence, (), [child.tag for child in sequence]) and not self.stray(run, ("min", "max"), ("SimpleContext",))
                and not self.stray(inner[0], ("naturalClass",)))

    def affix(self, rule, legend: dict) -> list:
        notes = []
        out, source = rule.get("outputPartOfSpeech"), rule.get("requiredPartsOfSpeech")
        if out and out != source:
            notes.append(f"turns {self.labels(source, ' or ')} into {self.labels(out)}" if source else f"makes it {self.labels(out)}")
        elif source:
            notes.append(f"only on {self.labels(source, ' or ')} words")
        if rule.get("multipleApplication", "1") != "1":
            notes.append(f"may be added up to {rule.get('multipleApplication')} times")
        if rule.get("requiredStemName"):
            notes.append(f"needs the stem form {self.labels(rule.get('requiredStemName'))}")
        if rule.get("partial") == "true":
            notes.append("has no full classification of its own (partial)")
        if rule.get("isCliticRule") == "true":
            notes.append("is a clitic")
        for tag, words in (("RequiredHeadFeatures", "only on a word with"), ("OutputHeadFeatures", "marks the word")):
            holder = rule.find(tag)
            if holder is not None:
                notes.append(f"{words} {self.feature_values(holder)}")
        name = (rule.findtext("Gloss") or rule.findtext("Name") or rule.get("id")).strip()
        if rule.get("id") not in self.cited:
            name = meaningful(name, (rule.findtext("MorphemeId") or "").strip())
        head = f"Affix *{name}*" if name else "Affix"
        if notes:
            head += f" ({'; '.join(notes)})"
        head += self.stray(rule, ("requiredPartsOfSpeech", "outputPartOfSpeech", "multipleApplication", "requiredStemName",
                                  "partial", "isCliticRule"),
                           ("Name", "Gloss", "MorphemeId", "MorphologicalSubrules", "OutputHeadFeatures", "RequiredHeadFeatures",
                            "Properties"))
        head += self.holder(rule.find("MorphologicalSubrules"), "MorphologicalSubrule")
        forms = []
        for subrule in rule.findall("MorphologicalSubrules/MorphologicalSubrule"):
            morphological_input = subrule.find("MorphologicalInput")
            output = subrule.find("MorphologicalOutput")
            text = self.operation(morphological_input, output, legend)
            extra = []
            extra += self.required_environments(subrule, legend)
            holder = subrule.find("RequiredHeadFeatures")
            if holder is not None:
                extra.append(f"only on a word with {self.feature_values(holder)}")
            for attribute, words in (("requiredMPRFeatures", "only for stems marked"), ("excludedMPRFeatures", "not for stems marked")):
                if morphological_input.get(attribute):
                    extra.append(f"{words} {self.labels(morphological_input.get(attribute))}")
            if output.get("MPRFeatures"):
                extra.append(f"marks the word {self.labels(output.get('MPRFeatures'))}")
            redup = output.get("redupMorphType", "implicit")
            if redup != "implicit":
                kind = redup if redup in ("prefix", "suffix") else unknown(f"redupMorphType {redup!r}")
                extra.append(f"the copy counts as a {kind}")
            if extra:
                text += " (" + "; ".join(extra) + ")"
            text += self.stray(morphological_input, ("requiredMPRFeatures", "excludedMPRFeatures"), ("PhoneticSequence",))
            text += self.stray(output, ("MPRFeatures", "redupMorphType"), [c.tag for c in output])
            text += self.stray(subrule, (), ("MorphologicalInput", "MorphologicalOutput", "RequiredEnvironments",
                                             "RequiredHeadFeatures", "Properties"))
            forms.append(text)
        if len(forms) == 1:
            return [f"{head}: {forms[0]}"]
        return [f"{head}, the first form that fits:"] + ["  " + form for form in forms]

    # -- stems -----------------------------------------------------------------------------------------------------

    def _shape(self, allomorph) -> str:
        return (allomorph.findtext("PhoneticShape") or "").strip() if allomorph is not None else ""

    def stem(self, entry, legend: dict) -> list:
        forms = []
        for allomorph in entry.findall("Allomorphs/Allomorph"):
            text = code(self._shape(allomorph))
            extra = []
            if allomorph.get("stemName"):
                extra.append(f"stem form {self.stem_name(allomorph.get('stemName'))}")
            if allomorph.get("isBound") == "true":
                extra.append("bound: cannot stand alone")
            extra += self.required_environments(allomorph, legend)
            if extra:
                text += " (" + "; ".join(extra) + ")"
            forms.append(text + self.stray(allomorph, ("stemName", "isBound"), ("PhoneticShape", "RequiredEnvironments", "Properties"))
                         + self.holder(allomorph.find("PhoneticShape")))
        notes = [self.labels(entry.get("partOfSpeech"))] if entry.get("partOfSpeech") else []
        if entry.get("ruleFeatures"):
            notes.append(f"marked {self.labels(entry.get('ruleFeatures'))}")
        if entry.get("partial") == "true":
            notes.append("partial")
        holder = entry.find("AssignedHeadFeatures")
        if holder is not None:
            notes.append(self.feature_values(holder))
        stray = self.stray(entry, ("partOfSpeech", "ruleFeatures", "partial"),
                           ("Allomorphs", "Gloss", "MorphemeId", "AssignedHeadFeatures", "Properties"))
        stray += self.holder(entry.find("Allomorphs"), "Allomorph")
        gloss = meaningful((entry.findtext("Gloss") or "").strip(), (entry.findtext("MorphemeId") or "").strip())
        head = f"Stem ‘{gloss}’" if gloss else "Stem"
        if notes:
            head += f" ({'; '.join(notes)})"
        return [f"{head}: {', '.join(forms)}{stray}"]

    def stem_name(self, ref: str) -> str:
        stem_name = self.by_id.get(ref)
        if stem_name is None:
            return unknown(f"stem name {ref!r}")
        regions = []
        for region in stem_name.findall("Regions/Region"):
            holder = region.find("AssignedHeadFeatures")
            regions.append(self.feature_values(holder) if holder is not None else unknown("region without head features"))
            regions[-1] += self.stray(region, (), ("AssignedHeadFeatures",))
        words = stem_name.get("partsOfSpeech")
        where = f" on {self.labels(words, ' or ')} words" if words else ""
        stray = self.stray(stem_name, ("partsOfSpeech",), ("Name", "Regions")) + self.holder(stem_name.find("Regions"), "Region")
        return f"*{self.name(stem_name)}*, used for {' or '.join(regions)}{where}{stray}"

    # -- compounds, templates, strata, co-occurrence ---------------------------------------------------------------

    def compound(self, rule, legend: dict) -> list:
        lines = []
        for subrule in rule.findall("CompoundingSubrules/CompoundingSubrule"):
            head = subrule.find("HeadMorphologicalInput")
            other = subrule.find("NonHeadMorphologicalInput")
            result = subrule.find("MorphologicalOutput")
            named, shapes, stray = {}, [], ""
            for who, holder in (("head", head), ("other", other)):
                parts = holder.findall("PhoneticSequence")
                for number, part in enumerate(parts, 1):
                    named[part.get("id")] = who if len(parts) == 1 else f"{who}-part-{number}"
                if not all(self._is_stretch(part) for part in parts):
                    pieces = " ".join(f"[{named[p.get('id')]}: {self.sequence(p, legend)}]" for p in parts)
                    shapes.append(f"the {who} is read as {code(pieces)}")
            stray += self.stray(head, ("requiredMPRFeatures", "excludedMPRFeatures"), ("PhoneticSequence",))
            stray += self.stray(other, (), ("PhoneticSequence",))
            output, copied = [], []
            for step in result:
                if step.tag == "CopyFromInput":
                    output.append(named.get(step.get("index"), unknown("copy of a part that is not there")))
                    copied.append(step.get("index"))
                    stray += self.stray(step, ("index",))
                elif step.tag == "InsertSegments":
                    output.append((step.findtext("PhoneticShape") or "").strip())
                    stray += self.stray(step, ("characterDefinitionTable",), ("PhoneticShape",))
                else:
                    output.append(unknown(f"<{step.tag}>"))
            stray += self.stray(result, ("MPRFeatures",), [c.tag for c in result])
            text = code(" ".join(output))
            extra = shapes + [f"the {name} is removed" for part, name in named.items() if part not in copied]
            if head.get("requiredMPRFeatures"):
                extra.append(f"the head must be marked {self.labels(head.get('requiredMPRFeatures'))}")
            if head.get("excludedMPRFeatures"):
                extra.append(f"the head may not be marked {self.labels(head.get('excludedMPRFeatures'))}")
            if result.get("MPRFeatures"):
                extra.append(f"marks the word {self.labels(result.get('MPRFeatures'))}")
            if extra:
                text += " (" + "; ".join(extra) + ")"
            text += stray + self.stray(subrule, (), ("HeadMorphologicalInput", "NonHeadMorphologicalInput", "MorphologicalOutput"))
            lines.append(text)
        notes = []
        for attribute, words in (("headPartsOfSpeech", "head"), ("nonHeadPartsOfSpeech", "other member"), ("outputPartOfSpeech", "result")):
            if rule.get(attribute):
                notes.append(f"{words}: {self.labels(rule.get(attribute), ' or ')}")
        for attribute, words in (("headProdRestrictionsMprFeatures", "head must be marked"),
                                 ("nonHeadProdRestrictionsMprFeatures", "other member must be marked")):
            if rule.get(attribute):
                notes.append(f"{words} {self.labels(rule.get(attribute))}")
        if rule.get("multipleApplication", "1") != "1":
            notes.append(f"may apply up to {rule.get('multipleApplication')} times in one word")
        holder = rule.find("NonHeadRequiredHeadFeatures")
        if holder is not None:
            notes.append(f"the other member needs {self.feature_values(holder)}")
        stray = self.stray(rule, ("headPartsOfSpeech", "nonHeadPartsOfSpeech", "outputPartOfSpeech", "multipleApplication",
                                  "headProdRestrictionsMprFeatures", "nonHeadProdRestrictionsMprFeatures"),
                           ("Name", "CompoundingSubrules", "NonHeadRequiredHeadFeatures"))
        stray += self.holder(rule.find("CompoundingSubrules"), "CompoundingSubrule")
        head = f"Compound rule ({'; '.join(notes)}){stray}" if notes else f"Compound rule{stray}"
        if len(lines) == 1:
            return [f"{head}: {lines[0]}"]
        return [f"{head}, the first pattern that fits:"] + ["  " + line for line in lines]

    def template(self, template, legend: dict) -> list:
        slots = []
        for number, slot in enumerate(template.findall("Slot"), 1):
            need = "optional" if slot.get("optional") == "true" else "required"
            fillers = self.labels(slot.get("morphologicalRules"), " or ")
            slots.append(f"slot {number} ({need}): {fillers}" + self.stray(slot, ("optional", "morphologicalRules"), ("Name",)))
        notes = [f"for {self.labels(template.get('requiredPartsOfSpeech'), ' or ')}"] if template.get("requiredPartsOfSpeech") else []
        if template.get("final") == "false":
            notes.append("more derivation may follow it")
        stray = self.stray(template, ("requiredPartsOfSpeech", "final"), ("Name", "Slot"))
        return [f"Affix template ({'; '.join(notes)}){stray}: " + "; ".join(slots)]

    def strata(self) -> list:
        """The layers in application order, when there is more than one."""
        found = [self.name(s) or s.get("id") for s in self.root.iter("Stratum") if s.get("isActive") != "no"]
        return [f"Layers, applied in this order: {f' {ARROW} '.join(found)}"] if len(found) > 1 else []

    def cooccurrence(self, rule, legend: dict) -> list:
        kind = "allomorph" if rule.tag == "AllomorphCoOccurrenceRule" else "morpheme"
        if kind == "morpheme":
            primary = self.labelled(rule.get("primaryMorpheme"))
            others = self.labels(rule.get("otherMorphemes"), " together with ")
        else:
            primary = self.labelled(rule.get("primaryAllomorph"))
            others = self.labels(rule.get("otherAllomorphs"), " together with ")
        where = {"anywhere": "anywhere in the word", None: "anywhere in the word", "somewhereToLeft": "somewhere before it",
                 "somewhereToRight": "somewhere after it", "adjacentToLeft": "immediately before it",
                 "adjacentToRight": "immediately after it"}.get(rule.get("adjacency"), unknown(f"adjacency {rule.get('adjacency')}"))
        verb = {"exclude": "may not occur with", "require": "must occur with"}.get(rule.get("type"), unknown(f"type {rule.get('type')}"))
        stray = self.stray(rule, ("type", "adjacency", f"primary{kind.title()}", f"other{kind.title()}s"))
        return [f"Co-occurrence limit: the {kind} {primary} {verb} {others} {where}{stray}"]

    # -- selection -------------------------------------------------------------------------------------------------

    RENDERERS = {"PhonologicalRule": "phonological", "MetathesisRule": "phonological", "MorphologicalRule": "affix",
                 "LexicalEntry": "stem", "CompoundingRule": "compound", "AffixTemplate": "template"}

    def render(self, element, legend: dict) -> list:
        method = self.RENDERERS.get(element.tag)
        if method is None:
            return [unknown(f"<{element.tag}>")]
        return getattr(self, method)(element, legend)

    def templates_using(self, rule_ids) -> list:
        return [t for t in self.root.iter("AffixTemplate")
                if any(set((s.get("morphologicalRules") or "").split()) & set(rule_ids) for s in t.findall("Slot"))]

    def cooccurrences_of(self, ids) -> list:
        found = [r for r in self.root.iter("MorphemeCoOccurrenceRule")
                 if r.get("isActive") != "no" and r.get("primaryMorpheme") in ids]
        for allomorph_rule in self.root.iter("AllomorphCoOccurrenceRule"):
            primary = self.by_id.get(allomorph_rule.get("primaryAllomorph"))
            owner = primary
            while owner is not None and owner.tag not in ("LexicalEntry", "MorphologicalRule"):
                owner = self.parents.get(owner)
            if allomorph_rule.get("isActive") != "no" and owner is not None and owner.get("id") in ids:
                found.append(allomorph_rule)
        return found

    def explain(self, morpheme_ids, extra_ids=(), templates=False, layers=False, limits=False) -> tuple:
        """(lines, legend) for a parse's morphemes and the rules named; affix slots, stratum order and co-occurrence
        limits only when asked for."""
        chosen = []
        for element_id in extra_ids:
            element = self.by_id.get(element_id)
            if element is None:
                raise KeyError(element_id)
            chosen.append(element)
        for morpheme_id in morpheme_ids:
            chosen += self.morpheme_elements(morpheme_id)
        unique = []
        for element in chosen:
            if element not in unique:
                unique.append(element)
        ids = [e.get("id") for e in unique]
        if templates:
            unique += [t for t in self.templates_using(ids) if t not in unique]
        self.cited = {r for t in unique if t.tag == "AffixTemplate" for s in t.findall("Slot")
                      for r in (s.get("morphologicalRules") or "").split()}
        ranks = {"LexicalEntry": 0, "MorphologicalRule": 1, "CompoundingRule": 2, "AffixTemplate": 3,
                 "PhonologicalRule": 4, "MetathesisRule": 4}
        order = list(self.root.iter())
        stated = [r for s in self.root.iter("Stratum") for r in (s.get("phonologicalRules") or "").split()]

        def position(element):
            rank = ranks.get(element.tag, 5)
            within = stated.index(element.get("id")) if rank == 4 and element.get("id") in stated else order.index(element)
            return rank, within

        legend, lines = {}, []
        for element in sorted(unique, key=position):
            if element.tag.endswith("CoOccurrenceRule"):
                continue
            lines += self.render(element, legend)
        for rule in (self.cooccurrences_of(ids) if limits else []) + [e for e in unique if e.tag.endswith("CoOccurrenceRule")]:
            for line in self.cooccurrence(rule, legend):
                if line not in lines:
                    lines.append(line)
        return lines + (self.strata() if layers else []), legend
