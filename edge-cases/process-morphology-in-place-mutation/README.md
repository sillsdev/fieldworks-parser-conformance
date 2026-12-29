# In-place mutation

2 cells in one grammar; the `cell` feature keeps their segments apart.

| Cell | Words | What it tests |
|---|---|---|
| `ablaut` | `i`, `a`, `u` | tense expressed only by `ModifyFromInput` on the root's one segment |
| `voicing` | `dpo`, `dbo`, `dpe`, `pe` | a prefix that devoices the root's first consonant, under a rule b > p |

`voicing`: the detecting word is `dpo`. The C# reference generates it from `M_voice+PO_voice` and cannot parse it (sillsdev/machine#747). The controls are `dbo`, `dpe` and `pe`.

Mutations, run in the reference at f444ec0d:

- Rule `prDevoice_voice` removed from the stratum: `dpo` parses and `pe` does not.
- `ModifyFromInput` replaced by `CopyFromInput`: `dpo` parses. The other words keep their signatures.
- Root `po` changed to `bo`: `dpo` parses. The other words keep their results.

No `voicing` word fails on a parser that ignores `ModifyFromInput`, because b > p gives the same surfaces. The `ablaut` word `a` covers that.
