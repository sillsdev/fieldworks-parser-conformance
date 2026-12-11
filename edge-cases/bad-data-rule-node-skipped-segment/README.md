# bad-data-rule-node-skipped-segment

A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips it (HCLoader.cs 2733-2739). A rewrite
rule node that names it is dropped alone: `LoadPatternNode` returns false and `LoadRewriteRule` (2053-2142) adds nothing. Three
rules with disjoint alphabets pin the three places a node sits: the environment (`prEnv`), the input (`prLhs`) and the output
(`prRhs`). Each keeps its other nodes. Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The reference loader that mirrors the drop is
sillsdev/machine#665 (`reference.commit`).

The input of a rule that loses every input node stays an empty pattern, which HCLoader loads as an epenthesis rule
(`prule.StrucDescOS.Count > 0` counts the project's nodes, 2083), so no case here drops all of them: the reference stops with an
infinite-loop error on that shape.

Mutation: respell `dup` as `z q`. The three rules keep their dropped nodes, which now match nothing, so `ey`, `ay`, `us`, `ut` and `ui`
flip. Without #665 the grammar throws at load.

## Cells

This test case holds 5 cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 4 ids are in `docs/renames.tsv`. Cell `rulenode` (the survivor, `edge-cases/bad-data-rule-node-skipped-segment`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `rulenode` | `edge-cases/bad-data-rule-node-skipped-segment` | a rewrite rule node that names a skipped phoneme is dropped alone, in the environment, the input and the output, and the rule keeps its other nodes (8 words). | unchanged |
| `affixenv` | `edge-cases/bad-data-affix-environment-and-unsegmentable-allomorph` | a suffix allomorph with one valid and one broken required environment applies after any stem, and lexicon forms that spell a skipped phoneme drop only that allomorph or, when it is the only one, the entry; a suffix allomorph that spells one is dropped alone (11 words). | `a`→`b`, `k`→`d`, `m`→`f`, `q`→`g`, `t`→`h`, `y`→`j` |
| `allomorphenv` | `edge-cases/bad-data-allomorph-environment-skipped-segment` | a root allomorph whose only required environment names a skipped phoneme loses that environment and applies anywhere (2 words). | `a`→`l`, `k`→`n`, `m`→`p`, `q`→`r`, `y`→`w` |
| `classmember` | `edge-cases/bad-data-class-skipped-member` | a segment class that lists a skipped phoneme is dropped whole, so the rule that names it loses that environment node, and a suffix whose only required environment names it loses that environment and applies after any stem (10 words). | `a`→`x`, `e`→`z`, `q`→`à`, `y`→`á` |
| `switch` | `edge-cases/bad-data-metathesis-skipped-switch` | a metathesis rule with a skipped phoneme as a switch is dropped, and another metathesis rule still applies (4 words). | `a`→`â`, `q`→`ã`, `t`→`ä`, `u`→`å`, `v`→`æ` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (8 + 11 + 2 + 6 + 4 = 31 words, plus the 4 words of the classmember suffixes added later, 35; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `affixenv`: `edge-cases/bad-data-affix-environment-and-unsegmentable-allomorph`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips the whole definition
(HCLoader.cs 2733-2739) and its second spelling `q` is no segment either. Two more drops follow from it. Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md);
the reference loader that mirrors the drops is sillsdev/machine#665 (`reference.commit`).

- Affix allomorph with a broken environment. Suffix `-t` requires a right environment `y` or `dup`. HCLoader writes a
  suffix's right environment (1626). `GetAffixAllomorphEnvironments` (1217-1220) takes `GetValidEnvironments` (1227-1248), which drops the
  invalid environment and, because one was invalid, yields a blank environment beside the valid ones, so `-t` applies with nothing
  after it: `kat` parses, as does `katy` through the outer suffix `-y`. `-k` has the valid environment alone, so it needs the `-y`
  (`kak` has no parse, `kaky` parses). The root path (`LoadRootAllomorph`, 858-880) only drops the environment; that is the sibling case.
- Unsegmentable allomorph. A lexicon form that spells `q` cannot be segmented. `LoadLexEntry` (773-776) catches
  `InvalidShapeException`, logs it and leaves that allomorph out; `AddEntry` (730-737) adds an entry only if it has an allomorph.
  Root `R2` has `qa` and `ma`: only `qa` goes, `ma` parses. Root `R3` has `kq` alone and is dropped. `qa` and `kq` are `expect_skip` words:
  the engine cannot segment them, and with `dup` respelled `z q` they become words of `R2` and `R3`, so they catch a loader that keeps the
  skipped definition's second spelling. The affix-allomorph path catches the same exception (`LoadAffixProcessAllomorphs`, 1181; the circumfix, process and variant paths at 1122, 1149 and 1204 are not exercised). Suffix `SFXQ` has two allomorphs, one spelling `q` (unsegmentable) and one `-ff`: only the first is dropped, so `dbff` parses (`R1`+`SFXQ`) and `dbg` is skipped. `SFXC` has two loadable allomorphs (`fd`, `fj`) and is the control: `dbfd` and `dbfj` parse. HermitCrab ignores allomorph order, so these words do not pin an order, only that the loadable allomorph survives the dropped one. Line numbers here are FieldWorks origin/main 87fa0be9c0.
- Not pinned, on purpose: an empty affix form is unreachable from FieldWorks (`IsValidRuleForm` 549-558 drops it, and an empty affix-process insert throws `InvalidAffixProcessException`, 1438-1455), so there is no Machine issue; an empty root form (`IsValidLexEntryForm` 598) detects nothing because the entry parses either way; abstract and clitic-type forms leave no trace in the grammar XML, so the loader's skip of them is untestable here (`IsValidRuleForm` 556, 561-584; `IsValidLexEntryForm` 598, 601).

Shape: HCLoader makes one allomorph per environment (1166-1191), the blank one included. This grammar has one subrule with two
required environments, which stands for one FieldWorks allomorph with two environments. That is the only shape that detects what #665
closed: with a subrule per environment, the broken one is dropped and applies anywhere under the old loader too, so the old and the new
result are the same. ADR 0010 admits the shape.

Producibility (ADR 0004, amended by ADR 0010): HCLoader writes the grammar after the drops, so this is the project data before them: a
FieldWorks allomorph with several phonological environments, one naming a duplicate-spelled phoneme, and a lexicon form that uses a spelling
the table rejected.

Mutation: respell `dup` as `z q`. The second environment then names a real phoneme `z`, so `-t` needs a right `y` or `z`, and `kat` flips to no parse.

### Cell `allomorphenv`: `edge-cases/bad-data-allomorph-environment-skipped-segment`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips it (HCLoader.cs 2733-2739). Root `ka` has one
required environment that names it. `LoadRootAllomorph` (858-880) logs `InvalidEnvironment` and adds nothing, so `ka` has no
environment and applies anywhere. Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The reference loader that mirrors the drop is
sillsdev/machine#665 (`reference.commit`).

A root with two required environments is not covered here; an affix allomorph with one valid and one broken environment is in
[bad-data-affix-environment-and-unsegmentable-allomorph](README.md).

Mutation: respell `dup` as `z q`. The environment now names a real phoneme `z` that a bare word never has, so `ka` flips to no parse.
Without #665 the grammar throws at load.

### Cell `classmember`: `edge-cases/bad-data-class-skipped-member`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme. HCLoader skips it (`LoadCharacterDefinitionTable`,
`DuplicateGrapheme`, HCLoader.cs 2733-2739) and drops every segment class that lists it, whole (`TryLoadNaturalClass`, 2838-2877).
The rule `prAE` (a becomes e before class `ncDup`, which lists `dup` and `e`) then loses its environment node
(`LoadPatternNode`, 2363-2437) and applies before anything. Producibility and scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The reference loader that mirrors
the drop is sillsdev/machine#665 (`reference.commit`).

Mutation: respell `dup` as `z q`, so it no longer repeats `a`. The class keeps both members, `prAE` applies only before `e`, and
`ey`, `e`, `ay` and `a` flip. Without #665 the grammar throws at load.

### Cell `switch`: `edge-cases/bad-data-metathesis-skipped-switch`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips it (HCLoader.cs 2733-2739). Metathesis rule
`mrLost` names it as a switch, so it loses that switch context. `LoadMetathesisRule` (2153-2201) today loads the rule without the
group, and it throws when applied; FieldWorks will drop such a rule and warn (LT-22930, fix PR sillsdev/FieldWorks#1274, open), and the reference loader does the same
(sillsdev/machine#665). `mrKept`, which swaps `u` and `v`, is the control. No word reaches `mrLost`, so the case pins only that the
load survives and the other rule still applies. [ADR 0010](../../docs/adr/0010-bad-data-cases.md) gives the scope and
the FieldWorks#1274 row in `status.yaml`.

Mutation: none changes a row, because the dropped rule matches nothing either way. Without #665 the grammar throws at load.

## Added after the fold: cell `classmember`, suffixes whose environment names the dropped class (fpc#24)

Three suffixes join the cell. `SFXD_classmember` (`ç`) has one required right environment that names the dropped class `ncDup`. `SFXC_classmember` (`ï`) has one that names `ncW`, a segment class holding only the new segment `ë`; `SFXW_classmember` (`ë`) is the outer suffix that supplies it. HCLoader writes a lone suffix's environment on its right (`GetAffixAllomorphEnvironments`; `IsValidEnvironment` 1255-1275 calls an environment whose class holds an invalid phoneme `InvalidEnvironment`, and `GetValidEnvironments` 1227-1248 then adds the blank environment; FieldWorks origin/main adaaa51dc4), so `SFXD` loses its environment and applies with nothing after it. The reference reaches the same result through `LoadSimpleContext` (XmlLanguageLoader 1691-1706) and `LoadAllomorphEnvironment` (608-640). Producibility is a claim read from the loader (no witness); the shape census gate test (`FieldWorksProducibleShape`) accepts the grammar. The new letters (`ç`, `ï`, `ë`) appear in no other word, so no existing row moved.

| Word | Result | Pins |
|---|---|---|
| `zzç` | one parse, `R1+SFXD`, with `prAE` | the suffix ends the word: its dropped-class environment is gone and nothing follows it |
| `záç` | one parse, `R2+SFXD`, with `prAE` | the same after a root that ends in another segment |
| `záï` | no parse | control: `SFXC` names an intact class and has nothing after it |
| `záïë` | one parse, `R2+SFXC+SFXW`, with `prAE` | control: `SFXC` before the outer suffix `ë`, the one member of its class |

Mutation: respell `dup` as `à` alone. The class keeps both members, so `SFXD` needs a following `à` or `z` and `zzç` and `záç` flip to no parse (measured with `--propose` on a copy; `záïë` also moves, because `prAE` names the same class).
