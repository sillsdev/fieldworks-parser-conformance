# Projecting a FieldWorks witness on Linux

A witness (`fieldworks/project.fwdata`, [PROTOCOL.md](../PROTOCOL.md) section 10) becomes HermitCrab input when FieldWorks'
`HCLoader` reads it. `tools/hc-project/` runs that loader on Linux, so a witness can be projected without Windows or
FieldWorks. The suite's checks never build or run it; it is an optional tool for someone who wants to see what a witness
projects to.

What it is made of:

- `vendor/fieldworks/`: `HCLoader.cs`, `IHCLoadErrorLogger.cs` and the two exception files, copied unmodified from one
  FieldWorks commit (named, with each file's SHA-256, in `vendor/fieldworks/PROVENANCE`), and FieldWorks' licence. They are
  LGPL-2.1-or-later (see [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md)). Never edit them. (`obj/` and `bin/` under `tools/hc-project/` are untracked and ignored; the privacy lint reads tracked files only.)
  `python3 scripts/suite.py check` fails if one differs from PROVENANCE. To move the pin, run
  `python3 scripts/vendor_fieldworks.py refresh --repo <FieldWorks checkout> --commit <sha>` and commit the result. The refresh fetches all five files before it writes any, so a bad commit leaves the folder as it was.
  `tools/hc-project/HCParserConsts.cs` is a hand copy of the constant block of `HCParser.cs` (lines 35-48 at the pinned commit);
  compare it by eye when you move the pin, because a changed value, unlike a new name, does not break the build.
- `tools/hc-project/`: a net8 console that compiles those files together with three small stubs of its own, against the
  NuGet packages LibLCM `SIL.LCModel` 11.0.0-beta0182 (FieldWorks 9.3.14 pins 11.0.0-beta0180) and Machine
  `SIL.Machine.Morphology.HermitCrab` 3.9.6 (the version FieldWorks 9.3.14 pins in `Build/SilVersions.props`, which adds
  `AffixProcessRule.IsCliticRule`). It adds `SlotOrder.cs`, explained below.

## Build and run

You need the .NET 8 SDK (or a newer SDK and `DOTNET_ROLL_FORWARD=Major` to run on a newer runtime) and SIL's ICU 70
libraries (`libicu{data,uc,i18n,io,tu}.so.70`), which are not on NuGet. Motif's `tools/stage-sil-icu.sh` stages them in
`~/.local/share/motif/sil-icu/linux-x64`; point `SIL_ICU_DIR` at another folder if you keep them elsewhere. The build stops
with a message if they are missing, and the tool exits 3 with the fix if they are not beside it at run time. There is no
fallback to a system ICU.

```
dotnet build tools/hc-project -c Release -o /tmp/hcp
dotnet /tmp/hcp/HcProject.dll project edge-cases/<case>/fieldworks/project.fwdata /tmp/<case>.xml
```

Copy the `fieldworks/` directory first if you do not want LibLCM to touch the checkout. Exit status: 0 projected; 2 the
project did not load or project (the message says why); 3 setup missing; 1 usage. Loader diagnostics (dropped items) go to
stderr and are counted in the `OK ... diagnostics=N` line. `--name NAME` sets the `<Name>` of the language, which otherwise
is the file name without extension (`project`).

## Reading the output

With the FieldWorks 9.3.14 loader and Machine 3.9.6, all 52 witnesses project with exit status 0 and no loader diagnostics,
and `edge-cases/adhoc-prohibition-variant-enclitic-first` emits `isCliticRule="true"` on its four morphological rules.
All 52 match their `grammar.xml` counts for morphological rules, phonological rules, and lexical entries; each projected
file carries FieldWorks' three strata (`Morphology`, `Clitics`, `Surface`), and `edge-cases/empty-required-template-slot`
matches `grammar.xml` apart from `<Name>` and the trailing newline. Under the earlier FieldWorks 9.3.10 pin (Machine 3.8.2),
the XML of each of the 10 witnesses that had a FieldWorks 9.3.10 Windows reference was compared with it, ignoring line
endings (Windows writes CRLF, this tool LF) and the language `<Name>`: 8 were identical and 2 differed only in the order of
the rules of an affix-template slot (and so in the `mrule` ids that number them; see below). LibLCM's hvo numbers appear as
`ID` properties and are stable for one project file.

### Order of rules in an affix-template slot

LibLCM returns the affixes of a template slot (`MoInflAffixSlot.Affixes`) in the iteration order of a hash table keyed by
object identity hashes, so the order is not in the project data and differs between runtimes. HermitCrab tries every rule of a
slot, so the order does not change which readings exist, but it numbers the `mrule` ids. `SlotOrder.cs` sorts the rules of
each slot by their MSA id after loading, so the output is the same on every runtime. A slot with one rule is unaffected;
the Windows XML of a witness whose slot holds several rules can list them in another order.
