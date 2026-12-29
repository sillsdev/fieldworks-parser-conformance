# mpr-gated-exception

A phonological rule or a suffix that a root or an affix switches off with a morphological feature
(`excludedMPRFeatures`), with nasal assimilation and junction deletion beside it, and `mrRedupFull`
(full reduplication of a stem, `tuliktulik`).

`edge-cases/deletion-reduplication-exception-composite` was folded in (fpc#74, wave-2026-12-14). Its grammar was this
one without `mrDelExclSrc`, `eTanuk` and `prObstruentDeletion`'s `excludedMPRFeatures`, plus `mrRedupFull`; nine of its ten
words were already here with the same results, so only `mrRedupFull` and `tuliktulik` moved. It added no letters: the
reduplication rule sits in the same stratum, over the same TULIK root, as it did there, so no cell with its own letters
was needed. The nine carried words keep the composite's behaviour labels (`MPR features/groups`, `RewriteRule Iterative
(epenthesis/deletion/feature/expansion/merge)`); `tuliktulik` carries `AffixProcessRule: reduplication (ReduplicationHint)`.
`mrSuf` and `mrSufAlt` sit in one slot of a posMPR-gated affix template so that `excludedMPRFeatures` is producible
(`HCLoader.cs` `LoadAffixTemplate`).

The listed-class cell (part of speech `vListedClass`, rules `mrListedPfx`, `mrListedSuf`, `prRound`) pins a segment
natural class over featured phonemes (`HCLoader.cs` `TryLoadNaturalClass`, `LoadCharacterDefinitionTable`): `Listed`
lists p b k, and it takes every phoneme with, feature by feature, a value that one of the listed phonemes has
(consonant, non-nasal, either voicing, a bilabial or velar place), so it also takes g.
`angon`, `akgon`, `ango` and `anga` are the detecting words and `anbon` the control. `akton`, `anton`, `anta` and
`anto` show that t, a place no listed sound has, is refused. Mutation: with the class cut to p b, the reference gives
no analysis for `angon` and `ango`, one for `akgon` and `anga`, and `anbon` is unchanged.
