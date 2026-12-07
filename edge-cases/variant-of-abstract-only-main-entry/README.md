# variant-of-abstract-only-main-entry

A FieldWorks variant `su` whose main entry `mo` has only an abstract stem allomorph. HCLoader skips abstract allomorphs (`HCLoader.cs:556`), so `mo` loads no entry of its own, but `LoadLexEntries` walks the variant's entry ref and `LoadLexEntryOfVariant` (`HCLoader.cs:782-856`) loads `su` once under `mo`'s Noun MSA, with `su`'s own allomorph and `mo`'s morpheme name. An engine that selects the main MSA only when the main entry has a loadable stem allomorph either drops the variant or fails an internal consistency check (PanGloss#926).

## What it pins

- `su`: parses as `MO`, the variant under the abstract-only main entry's MSA.
- `mo`: no analysis (control; the abstract allomorph is never loaded).

## Reference

Rows come from `hc-conformance --propose` at the suite pin; see the commit body for the run.

## FieldWorks source witness

None is stored; `fieldworks_producible: true` rests on the loader source (HCLoader.cs lines above), not on a certified witness. Synthetic forms.
