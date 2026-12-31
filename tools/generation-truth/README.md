# generation-truth

Prints every reading a grammar can generate, from the grammar alone, so a contract answer is computed and not typed
by hand. It is the tool behind the contract answer in `words.yaml` for an `engine-deviation` row that says "generation gives exactly
the intended readings" (ADR 0002, ADR 0016, and the owner ruling on sillsdev/machine#679). It is not part of the checks:
`python3 scripts/suite.py check` never builds or runs it.

## Build against a named engine

There is no default engine. Build against the sillsdev/machine checkout the answer is for: the `reference.commit`
checkout (tag `fpc-ref-<first 8 characters>`), or the #670 stack for rows that only a #670 build produces. The
output's `# machine <sha>` line records which one was used; copy it into the commit body.

```
MACHINE_DIR=/path/to/machine dotnet build tools/generation-truth -c Release -o /tmp/gt
dotnet /tmp/gt/GenerationTruth.dll edge-cases/<case>/grammar.xml --words pa,kit
rm -rf tools/generation-truth/obj   # it holds absolute paths, which the privacy lint rejects
```

## What it enumerates, and what it refuses

It drives the engine's own synthesis (`Morpher._synthesisRule` then `IsWordValid`, the code
`Morpher.GenerateWords` runs) over every *legal* combination, never an analysis run:

- **Template**: at most one rule per slot, applied in slot order (slot 0 first), every non-optional slot filled.
- **Rules outside any template**: every injective sequence of at most `--max-affixes` (default 3), in any order.
- **Compound**: head root, a compounding rule, a bare non-head root (as `AnalysisCompoundingRule` requires), up to
  `--max-roots` roots in all (default 2), free affixes on the head before compounding, a template or free chain
  after. A word with an affix on the non-head is never generated, matching the engine's analysis.
- A grammar with both template rules and rules outside templates is refused (`NotSupportedException`): how they
  interleave is not stated anywhere a test could check.
- Any exception during synthesis is printed (`ERROR ...`) and makes the exit status 1. Nothing is skipped quietly.

Output is `surface<TAB>signature`, sorted, one line per derivation (a multiset, as ADR 0006 and PROTOCOL section 12 make an answer: a reading reached by two compounding rules, or two routes of one rule, prints twice), after `#` header lines (grammar, engine assembly, machine commit and
whether its tracked files are dirty, the bounds used). The signature is the one the conformance runner prints:
morpheme ids in morph order (a repeated root prints once within one signature), `|`, the surface shape. `--words` keeps only those surface
words. `--roundtrip --del-reapps N` also parses every generated word with the engine at that DelReapps and prints
`MISSING` for each generated reading the engine's analysis did not find (information, not part of the answer).

`--group-by REGEX` enumerates per group, the key being regex group 1 applied to a root's id or a rule's name (no
match gives the empty key), and pools the output. It is a pure optimisation, valid only when the groups are disjoint
cells (built as the building-grammars skill, maintaining.md, says: absorbed cells carry an `_suffix` on ids and names): without it a
grammar of many cells enumerates every cross-cell combination. The template-and-free refusal applies per group.

## Private members

`Morpher.GenerateWords` takes only `Morpheme`s and a `CompoundingRule` is not one, so compounds are synthesised
through private members (`Morpher._synthesisRule`, `Morpher.IsWordValid`, `Word.MorphologicalRuleUnapplied`,
`Word.NonHeadUnapplied`), copying `Morpher.cs` `GenerateWords`. `--check-members` (and the start of every run) throws
a message naming the members that are gone; there is no fallback.

## Test

`MACHINE_DIR=... python3 tools/generation-truth/test.py` builds the tool, runs `--check-members`, and checks the tool
against the committed rows of `infix-interdigitation` (its `site` cell has the AffixTemplate slots, run with `--group-by`, since the grammar has template and free rules; a word spelled with a segment's other representation is compared under the first) and `compound-allomorph-identity` (engine rows that are complete).
