# adhoc-prohibition-repeated-key

XAmple-subset (`requires: []`, no phonological features or rules) test case for directional ad hoc prohibitions when the key morpheme or allomorph occurs twice in one word (`[A, X, A]` and `[B1, X, B2]`).

Related issues: `sillsdev/fieldworks-parser-conformance#363`, `sillsdev/machine#752`, `sillsdev/PanGloss#2091`.

## Contract

As decided in `sillsdev/fieldworks-parser-conformance#363`, every occurrence of the key morpheme or allomorph is checked, matching XAmple. A word is rejected when any occurrence of the key violates an `exclude` rule under `adjacentToLeft`, `adjacentToRight`, `somewhereToLeft`, or `somewhereToRight`.

In HermitCrab (`sillsdev/machine#752`), `MorphCoOccurrenceRule.CoOccurs` stops scanning at the first occurrence of the key encountered in the scan direction (`SomewhereToLeft` / `AdjacentToLeft` scan left-to-right; `SomewhereToRight` / `AdjacentToRight` scan right-to-left), and `Word.AllomorphsInMorphOrder` calls `.Distinct()`, dropping repeated occurrences of the same allomorph.

Observed on HermitCrab `04b310d0` (7 tracked `engine-deviation` rows in `status.yaml`):
- Same allomorph `aA` repeated (`[A, X, A]`): `kalaka` (`adjacentToLeft`) and `kasaka` (`somewhereToLeft`) escape because `.Distinct()` drops the second `aA` and left-to-right scanning stops at the first `aA`. `kayaka` (neutral control) parses with its second `A` dropped (`A+Y|ka+?ya+?ka` instead of `A+Y+A|ka+?ya+?ka`). `karaka` (`adjacentToRight`) and `kazaka` (`somewhereToRight`) are still rejected because `.Distinct()` retains the first `aA`, leaving the trigger to its right.
- Distinct allomorphs `aB1`, `aB2` of morpheme `B` (`[B1, X, B2]`): all four directions (`palaba`, `pasaba`, `paraba`, `pazaba`) escape because both allomorphs stay in `AllomorphsInMorphOrder` and scanning stops at the first occurrence of morpheme `B` in each direction. `payaba` (neutral control) matches the contract (`B+Y+B|pa+?ya+?ba`).

## Grammar

One endocentric compounding rule (`crJoin`, default `multipleApplication="1"`, default `MaxStemCount` of 2) joins a suffixed head root with a bare non-head root, placing a derivational trigger suffix strictly between two occurrences of the key root (`((key + X) + key)`). No `morpher:` block, phonology, or pending FieldWorks PR is needed:

- `eA` (`aA` = `ka`, `MorphemeId="A"`): four `AllomorphCoOccurrenceRule`s (`HCLoader.cs:2213-2239`) excluding `subXL` (`adjacentToLeft`), `subXR` (`adjacentToRight`), `subSL` (`somewhereToLeft`), and `subSR` (`somewhereToRight`). Exercises `[A, X, A]` with the same allomorph repeated.
- `eB` (`aB1` = `pa`, `aB2` = `ba`, `MorphemeId="B"`): four `MorphemeCoOccurrenceRule`s (`HCLoader.cs:2263-2308`) excluding `mrXL` (`adjacentToLeft`), `mrXR` (`adjacentToRight`), `mrSL` (`somewhereToLeft`), and `mrSR` (`somewhereToRight`). Exercises `[B1, X, B2]` with two distinct allomorphs of the same morpheme.
- `eR` (`aR` = `da`, `MorphemeId="R"`): neutral root used to place triggers before a key root in direct and distance controls (`((R + X) + key)` and `((R + X + Y) + key)`).
- Five derivational suffixes (`posN -> posN`, `HCLoader.cs:975-1023`): `mrXL` (`-la`), `mrXR` (`-ra`), `mrSL` (`-sa`), `mrSR` (`-za`), and neutral filler `mrY` (`-ya`).

All four directional adjacencies, both rule types, and all six morphological/compounding rules (`crJoin`, `mrXL`, `mrXR`, `mrSL`, `mrSR`, `mrY`) are exercised directly by the listed words.

## Admission rationale

- **Rung 1 (already detected):** Existing directional adjacency cases (`edge-cases/morphotactic-attribute-breadth`, `languages/suffixing-evidential-adjacency-chain`) never repeat the key morpheme or allomorph in one word, and no existing case references `fpc#363`, `machine#752`, or `PanGloss#2091`.
- **Rung 2 (add words):** No existing `adhoc-prohibition-*` grammar allows a morpheme or allomorph carrying a directional prohibition to appear twice in one word (`MaxApplicationCount=1` on their affix rules).
- **Rung 3 (extend an existing grammar):** Adding a repeating key to an existing `adhoc-prohibition-*` grammar would either require `slot-rule/@multipleApplication=2` (unmerged `sillsdev/FieldWorks#1263`) or mix compounding and derivational triggers into a minimal single-purpose sibling.
- **Rung 4 / 5 (family member / named bug):** Added beside `edge-cases/adhoc-prohibition-*` for `sillsdev/machine#752` (`fpc#363`, `PanGloss#2091`), with cannot-merge reason **interaction**.
