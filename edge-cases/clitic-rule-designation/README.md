# clitic-rule-designation

Synthetic. A morphological rule is a clitic rule (allowed after a final affix template) when its stratum is named `Clitics`, or when it carries `isCliticRule="true"`.

## Cells

The original words (letters `s a g d z k o l p u i`) pin the stratum designation. Cell `isclitic` uses its own letters `b e m n t` and its own part of speech `R`, so it cannot interact with them.

## Cell `isclitic`: isCliticRule on a Main-stratum prefix rule

Intake: `isCliticRule on a stem-MSA prefix rule changes which words parse after a Final template | menebem | parses`. FieldWorks 9.3.14 (LT-22872, FieldWorks PR #1223) sets `isCliticRule="true"` on the rule built from a `MoStemMsa` of an entry with an affix-typed form (`LoadCliticAffixProcessRule`, HCLoader.cs 1079-1093, line 1088), in any stratum. PanGloss#1376 is the consumer difference (a rule it does not treat as a clitic is refused after the Final template).

Admission: rung 3 (extend a grammar). Every existing word replayed unchanged under `--propose` (reference 14dbef92); only the four new words needed rows.

- `mrNe` (`ne-`): the only slot of the final template `rootTemplate` (obligatory).
- `mrCl` (`me-`): `isCliticRule="true"`, in Main's rule list.
- `mrPre` (`te-`): same shape, no `isCliticRule` (control).

| Word | Label | Reference |
|---|---|---|
| `menebem` | detecting | `CL+NE+BEM` |
| `tenebem` | control: plain rule refused after the final template | no parse |
| `nebem` | control: template alone | `NE+BEM` |
| `bem` | control: obligatory slot | no parse |

Mutation: set `isCliticRule="false"` on `mrCl` and run `--propose`: `menebem` flips to no parse; `tenebem`, `nebem`, `bem` and the original words do not move.

## FieldWorks witness

None. `fieldworks-witness-refusals.tsv` already refuses this case (the `author` tool does not support AffixTemplates in this grammar shape), so there is no `fieldworks/` to stale. A Windows run on FieldWorks >= 9.3.14 needs a project with prefix `me-` (an inflectional-affix MSA plus a `MoStemMsa`, entry affix-typed), `ne-` in a Final-marked template, `te-` (affix MSA only), stem `bem`; the projected HC XML must hold `isCliticRule="true"` on the `me-` stem-MSA rule only. Not run.
