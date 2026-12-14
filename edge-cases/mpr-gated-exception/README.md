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
