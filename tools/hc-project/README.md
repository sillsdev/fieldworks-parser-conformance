# hc-project

A net8 console that projects a FieldWorks witness (`fieldworks/project.fwdata`, [PROTOCOL.md](../../PROTOCOL.md) section 10) to HermitCrab XML on Linux using FieldWorks' own `HCLoader`, so a witness can be inspected without Windows or FieldWorks. The suite's checks never build or run it.

## What it is made of

- [`../../vendor/fieldworks/`](../../vendor/fieldworks): `HCLoader.cs`, `IHCLoadErrorLogger.cs`, and the two exception files, copied unmodified from one FieldWorks commit (named with each file's SHA-256 in `vendor/fieldworks/PROVENANCE`), plus FieldWorks' licence. They are LGPL-2.1-or-later (see [THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md)). Never edit them. `python3 scripts/suite.py check` fails if any differs from `PROVENANCE`.
  - To move the pin, run `python3 scripts/vendor_fieldworks.py refresh --repo <FieldWorks checkout> --commit <sha>` and commit the result (all five files are fetched before any is written).
  - `HCParserConsts.cs` is a hand copy of the constant block of `HCParser.cs` (lines 35-48 at the pinned commit); compare it by eye when moving the pin, because a changed value does not break the build.
- `tools/hc-project/`: net8 console compiling those files with three small stubs and `SlotOrder.cs` against LibLCM `SIL.LCModel` 11.0.0-beta0182 (FieldWorks 9.3.14 pins 11.0.0-beta0180) and Machine `SIL.Machine.Morphology.HermitCrab` 3.9.6 (adds `AffixProcessRule.IsCliticRule`).

## Build and run

Needs the .NET 8 SDK (or a newer runtime with `DOTNET_ROLL_FORWARD=Major`) and SIL's ICU 70 libraries (`libicu{data,uc,i18n,io,tu}.so.70`), which are not on NuGet. Motif's `tools/stage-sil-icu.sh` stages them in `~/.local/share/motif/sil-icu/linux-x64`; set `SIL_ICU_DIR` for another folder. There is no fallback to a system ICU.

```
dotnet build tools/hc-project -c Release -o /tmp/hcp
dotnet /tmp/hcp/HcProject.dll project edge-cases/<case>/fieldworks/project.fwdata /tmp/<case>.xml [--name NAME]
```

`obj/` and `bin/` here are untracked and ignored; the privacy lint reads tracked files only. LibLCM may write beside the project file, so copy the `fieldworks/` directory first to keep the checkout untouched. `--name` sets the language `<Name>` (default: the file name without extension, `project`).

Exit status: `0` projected; `1` usage; `2` project did not load or project (message says why); `3` setup missing (ICU), with the fix. Loader diagnostics (dropped items) go to stderr and are counted in the `OK ... diagnostics=N` line.

## Reading the output

With the FieldWorks 9.3.14 loader and Machine 3.9.6, all 52 witnesses project with exit status `0` and no loader diagnostics, matching their `grammar.xml` counts for morphological rules, phonological rules, and lexical entries. Each emits FieldWorks' three strata (`Morphology`, `Clitics`, `Surface`), `edge-cases/adhoc-prohibition-variant-enclitic-first` emits `isCliticRule="true"` on its four morphological rules, and `edge-cases/empty-required-template-slot` matches `grammar.xml` apart from `<Name>` and the trailing newline. Under the earlier FieldWorks 9.3.10 pin (Machine 3.8.2), comparing the 10 witnesses that had Windows references (ignoring CRLF vs LF and `<Name>`) showed 8 identical and 2 differing only in rule order within an affix-template slot (and thus `mrule` id numbering). LibLCM's hvo numbers appear as `ID` properties and are stable for one project file.

### Order of rules in an affix-template slot

LibLCM returns `MoInflAffixSlot.Affixes` in identity-hash-table iteration order, which is not stored in project data and differs across runtimes. HermitCrab tries every rule of a slot, so order does not change readings, only `mrule` id numbering. `SlotOrder.cs` sorts each slot's rules by MSA id after loading for deterministic output across runtimes; a Windows XML export for a multi-rule slot may list them in another order.
