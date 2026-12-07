# variant-of-abstract-only-main-entry

A FieldWorks variant `su` whose main entry `mo` has only an abstract stem allomorph. HCLoader skips abstract stem allomorphs (`HCLoader.cs:598`, `IsValidLexEntryForm`) and runs `LoadLexEntries` only when `stemAllos.Count > 0` (`HCLoader.cs:279-299`), so `mo` loads no entry of its own, but `LoadLexEntries` walks the variant's entry ref and `LoadLexEntryOfVariant` (`HCLoader.cs:782-856`) loads `su` once under `mo`'s Noun MSA, with `su`'s own allomorph and `mo`'s sense gloss (`HCLoader.cs:811, 959`). An engine that selects the main MSA only when the main entry has a loadable stem allomorph either drops the variant or fails an internal consistency check (PanGloss#926).

## What it pins

- `su`: parses as `MO`, the variant under the abstract-only main entry's MSA.
- `mo`: no analysis (control; the abstract allomorph is never loaded).

The grammar holds only the per-copy form (one `su` entry, no `mo`), so the case pins what HCLoader writes, and the loader path is held by the source cites. An engine reading this grammar cannot hit PanGloss#926; that needs a FieldWorks import.

## Reference

Rows come from `hc-conformance --propose` at the suite pin (`reference.commit`, fpc-ref-002bef18), which printed no patch.

## FieldWorks source witness

None is stored; `fieldworks_producible: true` rests on the loader source (HCLoader.cs lines above), not on a certified witness. Synthetic forms.
