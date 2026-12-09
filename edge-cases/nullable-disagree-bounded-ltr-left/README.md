# nullable-disagree-bounded-ltr-left

Synthetic back/round disagreement over the whole four-vowel class, with a nullable stretch in the environment that must still allow the rewrite at the word edge; `ia` is the one surface word. The cells differ in the stretch's bound, the rewrite's direction and the environment's side (one cell has no environment). This test case holds 35 cells: its own 9, and the 26 cells of `partial-class-disagree-bounded-ltr-left`, `overridden-alpha-bounded-ltr-left`, `quantified-alpha-bounded-ltr-left` and `ambiguous-disagree-feature-class-bounded-rtl`, folded in (see "Folded from"). The former ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rule, roots and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses (the letters of the Latin-1 block are used when the ASCII ones run out). Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bounded-ltr-left` | `edge-cases/nullable-disagree-bounded-ltr-left` | an optional segment, left-to-right application, environment on the left | unchanged |
| `bounded-ltr-right` | `edge-cases/nullable-disagree-bounded-ltr-right` | an optional segment, left-to-right application, environment on the right | `a`→`b`, `i`→`d`, `u`→`f`, `y`→`g` |
| `bounded-rtl-left` | `edge-cases/nullable-disagree-bounded-rtl-left` | an optional segment, right-to-left application, environment on the left | `a`→`h`, `i`→`j`, `u`→`k`, `y`→`l` |
| `bounded-rtl-right` | `edge-cases/nullable-disagree-bounded-rtl-right` | an optional segment, right-to-left application, environment on the right | `a`→`m`, `i`→`n`, `u`→`o`, `y`→`p` |
| `plain-ltr-right` | `edge-cases/nullable-disagree-plain-ltr-right` | no environment at all, left-to-right application | `a`→`q`, `i`→`r`, `u`→`s`, `y`→`v` |
| `unbounded-ltr-left` | `edge-cases/nullable-disagree-unbounded-ltr-left` | a stretch of any length, including none, left-to-right application, environment on the left | `a`→`w`, `i`→`x`, `u`→`z`, `y`→`à` |
| `unbounded-ltr-right` | `edge-cases/nullable-disagree-unbounded-ltr-right` | a stretch of any length, including none, left-to-right application, environment on the right | `a`→`á`, `i`→`â`, `u`→`ã`, `y`→`ä` |
| `unbounded-rtl-left` | `edge-cases/nullable-disagree-unbounded-rtl-left` | a stretch of any length, including none, right-to-left application, environment on the left | `a`→`å`, `i`→`æ`, `u`→`ç`, `y`→`è` |
| `unbounded-rtl-right` | `edge-cases/nullable-disagree-unbounded-rtl-right` | a stretch of any length, including none, right-to-left application, environment on the right | `a`→`é`, `i`→`ê`, `u`→`ë`, `y`→`ì` |
| `pc` | `edge-cases/partial-class-disagree-bounded-ltr-left` | a disagreement over an explicit vowel class that omits some of the four vowels, in six cells that differ in the class's members, the stretch's bound, the rewrite's direction and the environment's side. | `a`→`ú`, `b`→`û`, `d`→`ü`, `f`→`ý`, `g`→`þ`, `h`→`ÿ`, `i`→`α`, `j`→`β`, `k`→`γ`, `l`→`δ`, `m`→`ε`, `n`→`ζ`, `o`→`η`, `p`→`θ`, `q`→`ι`, `r`→`κ`, `s`→`λ`, `u`→`μ`, `v`→`ν`, `w`→`ξ`, `x`→`ο`, `y`→`π`, `z`→`ρ`, `à`→`σ` |
| `oa` | `edge-cases/overridden-alpha-bounded-ltr-left` | a neutralisation of a feature that an alpha variable also governs, in four cells that differ in the stretch's size (1 to 2, 1 or more, or none), and the rewrite's direction. | `a`→`τ`, `b`→`υ`, `d`→`φ`, `f`→`χ`, `g`→`ψ`, `h`→`ω`, `i`→`а`, `j`→`б`, `k`→`в`, `l`→`г`, `m`→`д`, `n`→`е`, `o`→`ж`, `p`→`з`, `u`→`и`, `y`→`й` |
| `qa` | `edge-cases/quantified-alpha-bounded-ltr-left` | a repeated segment in the environment whose alpha value must agree across the repetition, in twelve cells that differ in the repetition's bound (exactly 2, 2 or more, up to 2 or any number including none), the rewrite's direction and the environment's side. | `a`→`к`, `b`→`л`, `c`→`м`, `d`→`н`, `e`→`о`, `f`→`п`, `g`→`р`, `h`→`с`, `j`→`т`, `k`→`у`, `l`→`ф`, `m`→`х`, `n`→`ц`, `o`→`ч`, `p`→`ш`, `q`→`щ`, `r`→`ā`, `s`→`ă`, `t`→`ą`, `v`→`ć`, `w`→`ĉ`, `x`→`ċ`, `z`→`č`, `à`→`ď`, `á`→`đ`, `â`→`ē`, `ã`→`ĕ`, `ä`→`ė`, `å`→`ę`, `æ`→`ě`, `ç`→`ĝ`, `è`→`ğ`, `é`→`ġ`, `ê`→`ģ`, `ë`→`ĥ`, `ì`→`ħ`, `í`→`ĩ`, `î`→`ī`, `ï`→`ĭ`, `ð`→`į`, `ñ`→`ĳ`, `ò`→`ĵ`, `ó`→`ķ`, `ô`→`ĺ`, `õ`→`ļ`, `ö`→`ľ`, `ø`→`ŀ`, `ù`→`ł` |
| `ad` | `edge-cases/ambiguous-disagree-feature-class-bounded-rtl` | 4 cells in one grammar, each with its own rules and words. `bounded-rtl`: an optional segment, right-to-left application, environment on the right; `unbounded-ltr`: a stretch of any length, including none, left-to-right application, environment on the right; `mixed-plus`: no environment at all, left-to-right application; `repeated-minus`: one segment, left-to-right application, environment on the left. | `a`→`ń`, `b`→`ņ`, `d`→`ň`, `f`→`ŋ`, `g`→`ō`, `h`→`ŏ`, `i`→`ő`, `j`→`œ`, `k`→`ŕ`, `l`→`ŗ`, `m`→`ř`, `n`→`ś`, `o`→`ŝ`, `p`→`ş`, `u`→`š`, `y`→`ţ` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv`.

Reference: hc.dll, Machine `18cf242f`; 16 complete rows per cell.
Divergence: PanGloss `docs/divergences/065-nullable-rewrite-environment.md` (also 067).
FieldWorks: `HCLoader.cs:2338-2344,2745-2770`.
Upstream PR: none (Rust-only defect).
Every cell was graduated from PanGloss staging into this suite; the ordered words, statuses and analysis-signature multiplicities are preserved.
The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `partial-class-disagree-bounded-ltr-left` (cell `pc`)

Synthetic ambiguous disagreement over an explicit vowel class that omits some members of the four-vowel table: the rule flips backness at the first position and rounding at the second, so hc.dll accepts `ia` as `AU|ia` and rejects the other fifteen words. The cells differ in the class's members, the repeated stretch's bound, the rewrite's direction and the environment's side. This test case holds all 6 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rule, roots and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses (the letters of the Latin-1 block are used when the ASCII ones run out). Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bounded-ltr-left` | `edge-cases/partial-class-disagree-bounded-ltr-left` | class `i`, `a`; an optional segment, left-to-right application, environment on the left | unchanged |
| `bounded-rtl-left` | `edge-cases/partial-class-disagree-bounded-rtl-left` | class `a`, `u`; an optional segment, right-to-left application, environment on the left | `a`→`b`, `i`→`d`, `u`→`f`, `y`→`g` |
| `bounded-rtl-right` | `edge-cases/partial-class-disagree-bounded-rtl-right` | class `i`, `y`, `a`; an optional segment, right-to-left application, environment on the right | `a`→`h`, `i`→`j`, `u`→`k`, `y`→`l` |
| `unbounded-ltr-right` | `edge-cases/partial-class-disagree-unbounded-ltr-right` | class `i`, `a`; a stretch of any length, including none, left-to-right application, environment on the right | `a`→`m`, `i`→`n`, `u`→`o`, `y`→`p` |
| `unbounded-rtl-left` | `edge-cases/partial-class-disagree-unbounded-rtl-left` | class `i`, `y`, `a`; a stretch of any length, including none, right-to-left application, environment on the left | `a`→`q`, `i`→`r`, `u`→`s`, `y`→`v` |
| `unbounded-rtl-right` | `edge-cases/partial-class-disagree-unbounded-rtl-right` | class `a`, `u`; a stretch of any length, including none, right-to-left application, environment on the right | `a`→`w`, `i`→`x`, `u`→`z`, `y`→`à` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv`.

Reference: hc.dll, Machine `18cf242f`; 16 complete rows per cell, in PanGloss `docs/divergences/evidence/067-ambiguous-disagreement/` and `evidence/079-partial-explicit-class/`.
Ledger: PanGloss `docs/divergences/079-partial-explicit-class-disagreement.md` (also 067).
FieldWorks: `HCLoader.cs:2338-2344,2745-2770,2799-2808`.
Upstream PR: none (Rust-only defect).
Every cell was graduated from PanGloss staging into this suite; the ordered words, statuses and analysis-signature multiplicities are preserved.
The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

### `overridden-alpha-bounded-ltr-left` (cell `oa`)

Synthetic neutralisation of an alpha-governed feature: a vowel focus binds plus alpha backness, its left environment is a vowel with minus alpha backness, and the replacement is the literal `i`, which overwrites the governed backness. hc.dll requires `ii` from the root `iu`. The cells differ in how many segments the environment's repeated stretch holds and in the rewrite's direction. This test case holds all 4 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rule, roots and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses (the letters of the Latin-1 block are used when the ASCII ones run out). Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bounded-ltr-left` | `edge-cases/overridden-alpha-bounded-ltr-left` | 1 to 2 segments, left-to-right application, environment on the left | unchanged |
| `bounded-rtl-left` | `edge-cases/overridden-alpha-bounded-rtl-left` | 1 to 2 segments, right-to-left application, environment on the left | `a`→`b`, `i`→`d`, `u`→`f`, `y`→`g` |
| `plain-ltr-left` | `edge-cases/overridden-alpha-plain-ltr-left` | no repeated stretch, left-to-right application, environment on the left | `a`→`h`, `i`→`j`, `u`→`k`, `y`→`l` |
| `unbounded-ltr-left` | `edge-cases/overridden-alpha-unbounded-ltr-left` | 1 or more segments, left-to-right application, environment on the left | `a`→`m`, `i`→`n`, `u`→`o`, `y`→`p` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv`.

Reference: hc.dll, Machine `18cf242f`; 16 complete rows per cell, all recorded in PanGloss `docs/divergences/evidence/069-overridden-alpha/`.
Owner regression: PanGloss `docs/divergences/069-analysis-binds-overridden-alpha.md` (also 067).
FieldWorks: `HCLoader.cs:2033-2067,2338-2344,2745-2770,2799-2808`.
Upstream PR: none (Rust-only defect).
Every cell was graduated from PanGloss staging into this suite; the ordered words, statuses and analysis-signature multiplicities are preserved.
The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

### `quantified-alpha-bounded-ltr-left` (cell `qa`)

Synthetic repeated-alpha environment: C# requires every repetition of the voice variable to agree. Mixed `c`/`t` repetitions must leave the root unchanged and uniform repetitions must permit the rewrite. The cells differ in the repetition's bound (exactly two, two or more, up to two, any number including none), the rewrite's direction and the environment's side. In the `zero` cells the stretch may be empty and four more roots are declared. This test case holds all 12 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rule, roots and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses (the letters of the Latin-1 block are used when the ASCII ones run out). Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bounded-ltr-left` | `edge-cases/quantified-alpha-bounded-ltr-left` | exactly 2 segments, left-to-right application, environment on the left | unchanged |
| `bounded-ltr-right` | `edge-cases/quantified-alpha-bounded-ltr-right` | exactly 2 segments, left-to-right application, environment on the right | `a`→`b`, `c`→`d`, `e`→`f`, `t`→`g` |
| `bounded-rtl-left` | `edge-cases/quantified-alpha-bounded-rtl-left` | exactly 2 segments, right-to-left application, environment on the left | `a`→`h`, `c`→`j`, `e`→`k`, `t`→`l` |
| `bounded-rtl-right` | `edge-cases/quantified-alpha-bounded-rtl-right` | exactly 2 segments, right-to-left application, environment on the right | `a`→`m`, `c`→`n`, `e`→`o`, `t`→`p` |
| `bounded-zero-left` | `edge-cases/quantified-alpha-bounded-zero-left` | up to 2 segments, including none, left-to-right application, environment on the left | `a`→`q`, `c`→`r`, `e`→`s`, `t`→`v` |
| `bounded-zero-right` | `edge-cases/quantified-alpha-bounded-zero-right` | up to 2 segments, including none, left-to-right application, environment on the right | `a`→`w`, `c`→`x`, `e`→`z`, `t`→`à` |
| `unbounded-ltr-left` | `edge-cases/quantified-alpha-unbounded-ltr-left` | 2 or more segments, left-to-right application, environment on the left | `a`→`á`, `c`→`â`, `e`→`ã`, `t`→`ä` |
| `unbounded-ltr-right` | `edge-cases/quantified-alpha-unbounded-ltr-right` | 2 or more segments, left-to-right application, environment on the right | `a`→`å`, `c`→`æ`, `e`→`ç`, `t`→`è` |
| `unbounded-rtl-left` | `edge-cases/quantified-alpha-unbounded-rtl-left` | 2 or more segments, right-to-left application, environment on the left | `a`→`é`, `c`→`ê`, `e`→`ë`, `t`→`ì` |
| `unbounded-rtl-right` | `edge-cases/quantified-alpha-unbounded-rtl-right` | 2 or more segments, right-to-left application, environment on the right | `a`→`í`, `c`→`î`, `e`→`ï`, `t`→`ð` |
| `unbounded-zero-left` | `edge-cases/quantified-alpha-unbounded-zero-left` | a stretch of any length, including none, left-to-right application, environment on the left | `a`→`ñ`, `c`→`ò`, `e`→`ó`, `t`→`ô` |
| `unbounded-zero-right` | `edge-cases/quantified-alpha-unbounded-zero-right` | a stretch of any length, including none, left-to-right application, environment on the right | `a`→`õ`, `c`→`ö`, `e`→`ø`, `t`→`ù` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv`.

Reference: hc.dll, Machine `18cf242f`; 17 complete word rows per cell (19 in the `zero` cells) recorded with the conformance batch adapter, no skipped or capped rows.
Divergence: PanGloss `docs/divergences/058-repeated-environment-alpha-agreement.md`.
FieldWorks: `HCLoader.cs:2338-2344,2745-2770`.
Upstream PR: none (Rust-only bug).
Every cell was graduated from PanGloss staging into this suite; the ordered words, statuses and analysis-signature multiplicities are preserved.
The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

### `ambiguous-disagree-feature-class-bounded-rtl` (cell `ad`)

Synthetic ambiguous disagreement over alpha-governed back and round values on the four-vowel table, where hc.dll requires `ia` and rejects the other words. The cells differ in the rewrite's environment and the class it ranges over. This test case holds all 4 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bounded-rtl` | `edge-cases/ambiguous-disagree-feature-class-bounded-rtl` | an optional segment, right-to-left application, environment on the right. | unchanged |
| `unbounded-ltr` | `edge-cases/ambiguous-disagree-feature-class-unbounded-ltr` | a stretch of any length, including none, left-to-right application, environment on the right. | `a`→`b`, `i`→`d`, `u`→`f`, `y`→`g` |
| `mixed-plus` | `edge-cases/ambiguous-disagree-mixed-plus-class` | no environment at all, left-to-right application. | `a`→`h`, `i`→`j`, `u`→`k`, `y`→`l` |
| `repeated-minus` | `edge-cases/ambiguous-disagree-repeated-minus-partial-focus` | one segment, left-to-right application, environment on the left. | `a`→`m`, `i`→`n`, `u`→`o`, `y`→`p` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

Label re-check of the `bounded-rtl` cell: on the reference, flipping the rule to left-to-right, raising the environment's upper bound to 2 or to no bound, and deleting the optional element each leave all 16 results unchanged, so neither the direction nor the bound is exercised and the old `bounded repeat` label is not evidenced. Making the element mandatory (minimum 1) changes `ia` and `au`. The 14 other words of the cell carry the alpha-variable label; `ia` and `au` carry `zero-minimum repeat`, the construct their results depend on.

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `bounded-rtl`: former README of `ambiguous-disagree-feature-class-bounded-rtl`

##### ambiguous-disagree-feature-class-bounded-rtl: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### ambiguous-disagree-feature-class-bounded-rtl

Synthetic feature-defined vowel class with an ambiguous minus-alpha rewrite context and a bounded right-to-left optional environment. This test case is a negative witness for the still-refused lowerability shape; the authored class is a FeatureNaturalClass, not an explicit SegmentNaturalClass.

Reference: hc.dll, Machine `18cf242f`; 16 complete rows, 0 skipped. The reference accepts only `ia` as `AU|[iy]a`. Evidence: `docs/divergences/evidence/079-partial-explicit-class/refusal-witnesses/`.
FieldWorks/Machine: `HCLoader.cs:2338-2344, 2745-2770`; Machine `XmlLanguageLoader.cs:696-719`.
Ledger: `docs/divergences/079-partial-explicit-class-disagreement.md`.
Upstream PR: none (network closed).

##### Cell `unbounded-ltr`: former README of `ambiguous-disagree-feature-class-unbounded-ltr`

##### ambiguous-disagree-feature-class-unbounded-ltr: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### ambiguous-disagree-feature-class-unbounded-ltr

Synthetic feature-defined vowel class with an ambiguous minus-alpha rewrite context and an unbounded left-to-right optional environment. This test case is a negative witness for the still-refused lowerability shape; the authored class is a FeatureNaturalClass, not an explicit SegmentNaturalClass.

Reference: hc.dll, Machine `18cf242f`; 16 complete rows, 0 skipped. The reference accepts only `ia` as `AU|[iy]a`. Evidence: `docs/divergences/evidence/079-partial-explicit-class/refusal-witnesses/`.
FieldWorks/Machine: `HCLoader.cs:2338-2344, 2745-2770`; Machine `XmlLanguageLoader.cs:696-719`.
Ledger: `docs/divergences/079-partial-explicit-class-disagreement.md`.
Upstream PR: none (network closed).

##### Cell `mixed-plus`: former README of `ambiguous-disagree-mixed-plus-class`

##### ambiguous-disagree-mixed-plus-class: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### ambiguous-disagree-mixed-plus-class

Synthetic ambiguous minus alpha on a complete class, with an agreeing occurrence
on a partial class. hc.dll still requires ia, despite the omitted u in that class.
Reference: hc.dll, Machine `18cf242f`; 16 complete rows.
Entry: docs/divergences/067-ambiguous-disagreement-proposals.md.
FieldWorks: HCLoader.cs:2745-2770,2799-2808.
Upstream PR: none (network closed).

##### Cell `repeated-minus`: former README of `ambiguous-disagree-repeated-minus-partial-focus`

##### ambiguous-disagree-repeated-minus-partial-focus: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### ambiguous-disagree-repeated-minus-partial-focus

Synthetic repeated minus alpha on a complete class and an agreeing focus on
a partial class. hc.dll requires ii from iu.
Reference: hc.dll, Machine `18cf242f`; 16 complete rows.
Analysis binding: docs/divergences/069-analysis-binds-overridden-alpha.md.
Confirmed FST proposal: docs/divergences/067-ambiguous-disagreement-proposals.md.
FieldWorks: HCLoader.cs:2338-2344,2745-2770,2799-2808.
Upstream PR: none (network closed).
