# compound-head-excluded-exception-feature

A head-last N+N compound rule whose head input excludes one exception feature (`HeadMorphologicalInput excludedMPRFeatures="mprBar"`). Roots BOR and GIS carry mprBar; KUL and TAB do not.

Aspirational under ADR 0001: FieldWorks cannot write an excluded exception feature on a compound member today (`HCLoader.LoadEndoCompoundingRule` reads only the part of speech and the required production restrictions). Jira LT-22941 asks for it; `status.yaml` carries the `pending-upstream` row and `fieldworks-writable-shapes.tsv` and `docs/fieldworks-cannot-say.md` (row 10) cite it. The reference already supports the attribute, so the rows come from the pinned reference build.

What the words pin: a barred root cannot be the head (`tabbor`, `kulgis`: no parse); the same roots may be the first member (`borkul`, `gistab`: parse), because the exclusion is on the head only; an allowed head parses (`tabkul`); the roots parse alone (`bor`, `kul`). Mutation: removing the attribute makes `tabbor` and `kulgis` parse, and nothing else changes.

Provenance: expected rows from `--propose` on the reference at 002bef18 (second run printed no patch). One excluded feature only, so sillsdev/machine#668 (any-of groups) does not apply.
