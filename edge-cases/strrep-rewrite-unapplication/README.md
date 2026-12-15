# strrep-rewrite-unapplication: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

# StrRep-only rewrite inversion

This synthetic test case pins literal `m -> p / x_` when segments have no authored
phonological features. `StrRep` is the only segment identity in Machine.

`xpuma` is independently justified by forward synthesis from `XMUMA`: the first
`m` follows `x`, changes to `p`, and the remaining `uma` is unchanged. The original
reference loses this analysis. The other five rows record the reference where it agrees.
The test case deliberately remains red against that original reference; do not replace
the derived answer with the observed failure.

The proposed Machine fix is on `fix/hc-strrep-unapplication` at `a873d60d`.
The additional synthetic `kad`/`kat` regression is committed at `a57d923d`.
See PanGloss divergence 071 for exact reference revisions, runs, and revert checks.
The regression also requires rejecting a second, vacuous unapplication after
the target has already widened to include both input and output spellings.

Upstream PR: [sillsdev/machine#538](https://github.com/sillsdev/machine/pull/538).

FieldWorks 9.3.10 ships SIL.Machine 3.8.2, without machine#538 (first in Machine 3.9.6, FieldWorks 9.3.13). Under it, "xpuma" gets 0 analyses, so this witness (fieldworks/, 6 verified with PanGloss xample-projector) needs a FieldWorks 9.3.13+ build (Machine 3.9.6).
