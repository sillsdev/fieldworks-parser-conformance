# A reference-defect row that chooses between defensible behaviours cites a ruling

Status: accepted (owner, 2026-12-07); amends [ADR 0011](0011-consumers-implement-the-intended-answer.md); amended by [ADR 0014](0014-declined-rules.md), which adds the `Won't fix:` citation in the same form

## Context

ADR 0011 grades every consumer against a reference-defect row's `intended` answer, so that answer steers each consumer's engine. Most such rows are plain defects: the reference crashes, contradicts itself, or gives no parse or a wrong parse where its own synthesis, FieldWorks' documented behaviour or XAmple gives the intended answer. A few pick between behaviours that are each defensible, such as whether an allomorph environment is evaluated at each piece of a split root or over the whole span (sillsdev/machine#630). There the intended answer is a decision, and until now it was recorded as "the best-supported reading" in `reason`, with nothing to show who decided.

## Decision

- A reference-defect row needs a **ruling** only when its `intended` picks between behaviours that are each defensible. A ruling is the owner's comment on the upstream issue, posted before the row lands. A row where the reference is plainly broken needs none.
- The row records the ruling in `reason` as the exact text `Owner ruling: <URL>`, where the URL has the form `https://github.com/<owner>/<repo>/issues/<N>#issuecomment-<digits>`. No new `status.yaml` key is added.
- `suite.py check` verifies that every `Owner ruling:` is followed by a URL of that form, that `<owner>/<repo>#<N>` equals the row's `ref`, and that it appears only on a `kind: reference-defect` row that has `intended`. It cannot tell whether a row picks between behaviours, so the LAND review enforces that a choice row carries a ruling.
- If the upstream maintainers later disagree with a ruling, the row is dropped. Any remaining difference becomes a consumer divergence recorded in the consumer's repository (ADR 0007).
- Every row citing sillsdev/machine#630 carries the ruling at https://github.com/sillsdev/machine/issues/630#issuecomment-7413395603. Six existed when it was posted; the circumfix word of `infix-split-root-allomorph-environment` falls under its circumfix paragraph.

## Consequences

- A consumer's lead can see which `intended` values are the owner's decisions and which are corrections of plain defects.
- A ruling is one more thing to write before a choice row lands.
- The check proves the citation is well formed and names the right issue, not that the comment exists or says what the row claims.

## Alternatives considered

- **Every reference-defect row needs a ruling.** Rejected: 51 of the 57 current rows are plain defects, and a ruling on each would be noise.
- **Machine maintainers must accept the bug first.** Rejected: it blocks consumers indefinitely.
- **A lead's judgement kept in the lead's notes.** Rejected: the ruling steers every consumer, and it is invisible.
- **A separate `ruling:` key.** Rejected because Machine's strict `status.yaml` reader (`StatusYaml.cs` `RowKeys`), already in the reference build fpc-ref-002bef18, rejects unknown keys. A key would need a Machine change, a new reference tag and a full re-run, for provenance that consumers never read as data.
