# class-to-class-feeding-chain

Family member of `edge-cases/class-to-class-voicing-pair-rule` (cannot-merge reason: grammar-wide). This case needs its own one-hot feature system whose three segments a, t, k all
sit under both rules, and the nearest host carries a FieldWorks witness, so editing its `grammar.xml` would make the witness stale.

Roots ata, aaa, tat, kat. prAT rewrites a as t, then prTK rewrites t as k, both simultaneous, one stratum. Every root reaches
kkk (four readings, rows from the reference engine at `reference.commit`); every other word has no analysis.

Source: PanGloss#1174 (screen joint closure restricted to focus rows), PanGloss#1228.
Rust HC (PanGloss) gives the same rows as the reference on this case (per the PanGloss lead's draft batch run).

Mutation (reference engine): removing prAT from the stratum (`phonologicalRules` "prAT prTK" -> "prTK") makes kkk go from
4 readings to none, and the control aaa gains the analysis AAA|aaa. The first flip shows the case detects a broken feed; the
second shows the controls pin obligatory rewriting, so aaa is not a pure control for prAT.
