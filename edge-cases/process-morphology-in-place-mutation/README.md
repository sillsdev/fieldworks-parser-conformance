# In-place mutation

3 cells in one grammar; the `cell` feature keeps their segments apart.

| Cell | Words | What it tests |
|---|---|---|
| `ablaut` | `i`, `a`, `u` | tense expressed only by `ModifyFromInput` on the root's one segment |
| `voicing` | `dpo`, `dbo`, `dpe`, `pe` | a prefix that devoices the root's first consonant, under a rule b > p |
| `tone` | `kytæsø`, `kytæsǿ`, `kytæsǿlǽnǽ`, `mǿtæsæny`, `mǿtǽsǽný`, `mǿtǽsǽnýlǽnǽ`, `mǿtæsæný`, `mǿtæsænylænǽ` | high tone on the final vowel as the only object marker (`ModifyFromInput`), a high-toned focus suffix, and unbounded tone plateauing between two high tones |

`voicing`: the detecting word is `dpo`. The C# reference generates it from `M_voice+PO_voice` and cannot parse it (sillsdev/machine#747). The controls are `dbo`, `dpe` and `pe`.

`tone`: uses disjoint NFC segments (`æ`/`ǽ`, `y`/`ý`, `ø`/`ǿ`; `k`, `t`, `s`, `m`, `n`, `l`) and `posRoot_tone`. Roots are `kytæsø` (all-low, "book") and `mǿtæsæny` (initial-high, "son"); affixes are `mrPl_tone` (`-læ`), `mrFoc_tone` (`-nǽ`) and `mrObj_tone` (final vowel → high). Rule `prPlat_tone` raises every `ncVow_tone` to `ncHigh_tone` between two `ncHigh_tone` segments across `ncAny_tone*`. FieldWorks producibility: `HCLoader.LoadAffixProcessAllomorph` (lines 1459–1468, `MoModifyFromInputTags.kClassId` emitting `ModifyFromInput`), `HCLoader.LoadRewriteRule` (lines 2053–2150) and `HCLoader.LoadPatternNode` (lines 2388–2396, `PhIterationContextTags.kClassId` emitting `Quantifier`).

The detecting words are `mǿtǽsǽný` (OBJ raises final `y` → `ý`, plateauing raises both intervening vowels), `mǿtǽsǽnýlǽnǽ` (plateauing raises all four intervening low vowels between `ǿ` and FOC's `ǽ`) and `kytæsǿlǽnǽ` (plateauing raises PL's `læ` between OBJ's `ǿ` and FOC's `ǽ`). The controls are `kytæsø`, `kytæsǿ`, `mǿtæsæny`, and the refused unplateaued forms `mǿtæsæný` and `mǿtæsænylænǽ`.

Mutations, run in the reference at f444ec0d:

- Rule `prDevoice_voice` removed from the stratum: `dpo` parses and `pe` does not.
- `ModifyFromInput` replaced by `CopyFromInput`: `dpo` parses. The other words keep their signatures.
- Root `po` changed to `bo`: `dpo` parses. The other words keep their results.
- Rule `prPlat_tone` removed from the stratum: `kytæsǿlǽnǽ`, `mǿtǽsǽný` and `mǿtǽsǽnýlǽnǽ` no longer parse; `mǿtæsæný` parses as `SON_tone+OBJ_tone|mǿtæsæný`; `mǿtæsænylænǽ` parses as `SON_tone+PL_tone+FOC_tone+OBJ_tone|mǿtæsænylænǽ` and `SON_tone+PL_tone+FOC_tone|mǿtæsænylænǽ`. The other words keep their results.
- Rule `mrObj_tone` removed from the stratum: `kytæsǿ`, `kytæsǿlǽnǽ` and `mǿtǽsǽný` no longer parse; `mǿtǽsǽnýlǽnǽ` drops from 4 parses to `SON_tone+PL_tone+FOC_tone|mǿtǽsǽnýlǽnǽ`. The other words keep their results.

No `voicing` word fails on a parser that ignores `ModifyFromInput`, because b > p gives the same surfaces. The `ablaut` word `a` and the `tone` word `kytæsǿ` cover that.
