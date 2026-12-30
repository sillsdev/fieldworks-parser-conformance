# Dominant/recessive prestressing and default penultimate stress

Models dominant/recessive stress-erasing and prestressing suffixes feeding a word-level default penultimate-stress phonological rule. Inspired by A'ingae verbal stress (Dabkowski 2021, *Phonology* 38(4):591–632; online 2022), using **invented lexemes only**; no A'ingae lexemes or morpheme shapes are copied.

## Inventory (invented)

- Vowels (precomposed NFC acute accents): `a/á`, `e/é`, `i/í`, `o/ó`, `u/ú` (`voc=+`, `str=+/-`).
- Consonants: `t`, `m`, `n`, `l`, `s`, `r`, `d`, `b`, `f` (`voc=-`, `str=-`).
- Roots (`posV`): stressless `tama` (`TAMA`), `nalemo` (`NALEMO`); stressed `séra` (`SERA`), `módula` (`MODULA`).
- Suffixes (optional slots in `<AffixTemplate>`, in order):

| Slot / Rule | Shape | Class |
|---|---|---|
| `mrRecp` (`RECP`) | `-to` | dominant stressless |
| `mrPass` (`PASS`) | `-de` | dominant stressless |
| `mrHab` (`HAB`) | `-ri` | recessive stressless |
| `mrPl` (`PL`) | `-ba` | recessive prestressing |
| `mrIrr` (`IRR`) | `-ne` | recessive prestressing |
| `mrImp` (`IMP`) | `-fu` | dominant prestressing |
| `mrProh` (`PROH`) | `-sata` | dominant prestressing (2-syllable) |

- Phonological rule `prDefault`: assigns stress to the penultimate vowel when no vowel to its left is stressed (`# N _ Cs U Cs #`).

## FieldWorks producibility

Every construct is representable in the FieldWorks editors as well as `fwdata`:

- `<Stratum morphologicalRuleOrder="unordered">` named `Morphology` (`HCLoader.cs:240`).
- `<AffixTemplate>` of optional `<Slot>`s (`HCLoader.cs:1723-1781`).
- Affix rule inputs use only `X` (`OptionalSegmentSequence` of featureless `ncAny`) and single-segment feature-class columns (`AffixRuleFormulaControl` has no occurrence counts).
- Ordered subrules provide the elsewhere case (`HCLoader.cs:1384-1663`).
- `ModifyFromInput` targets only the binary `str` feature (`ncStrP` / `ncNostress`), leaving `voc` unchanged. This keeps every output column to a single feature set and avoids `sillsdev/machine#747` when two `ModifyFromInput` rules touch the same vowel (using `ncStressed`/`ncUnstressed` in `ModifyFromInput` caused the reference at `f444ec0d` to drop `tamabáfu`, `modulatobásata`, and `modulafúsata`).
- `prDefault` uses `OptionalSegmentSequence` in `LeftEnvironment` (`initialBoundaryCondition="true"`) and `RightEnvironment` (`finalBoundaryCondition="true"`) (`HCLoader.cs:2053-2150`, `RegRuleFormulaControl`).

## Words and mutations

56 words total: 33 positive, 23 refused (`expect_fail: true`). Expected parses come from the C# reference at `f444ec0d` (`hc-conformance --propose`, second pass 0 mismatches); PanGloss (`pangloss-dev`) agrees on 56/56 words (`pg-check.py`).

Mutations run in the C# reference at `f444ec0d`:

- Remove `prDefault` from the stratum: 9 default-stress words (`táma`, `nalémo`, `tamáto`, `nalemóde`, `seráto`, `moduláde`, `seratóde`, `nalemóri`, `moduladéri`) lose their parse; 4 unstressed forms (`tama`, `nalemo`, `tamato`, `modulade`) gain parses.
- Replace `ModifyFromInput` (`ncNostress`) with `CopyFromInput` in `mrProh` (`subProh1`): 6 words (`modulásata`, `serásata`, `modulabásata`, `modulatobásata`, `modularísata`, `modulafúsata`) lose their parse.
- Replace `ModifyFromInput` (`ncNostress`) with `CopyFromInput` in `mrPass` (`subPass0`): 4 words (`moduláde`, `moduladéri`, `moduladéba`, `moduladébane`) lose their parse; `moduladésata` shifts from `MODULA+PASS+PROH` to `MODULA+PROH+PASS`; refused `módulade` and `móduladeba` gain parses.
- Drop `subIrr0` (stress-preserving subrule) from `mrIrr`: 5 words (`sérane`, `moduladébane`, `tamábane`, `nalemóbane`, `módulabane`) lose their parse.
