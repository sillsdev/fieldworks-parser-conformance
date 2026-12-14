# class-to-class-feeding-chain

Family member of `edge-cases/class-to-class-voicing-pair-rule` (cannot-merge reason: grammar-wide and interaction). That grammar
carries a FieldWorks witness, so editing its `grammar.xml` would make the witness stale, and this one needs its own
one-hot feature system whose three segments a, t, k all sit under both rules.

Roots ata, aaa, tat, kat. prAT rewrites a as t, then prTK rewrites t as k, both simultaneous, one stratum. Every root reaches
kkk (four readings, rows from the reference engine at `reference.commit`); every other word has no analysis.

Source: PanGloss#1174 (screen joint closure restricted to focus rows), PanGloss#1228.
Rust HC (PanGloss) gives the same rows as the reference on this case (per the PanGloss lead's draft batch run).
