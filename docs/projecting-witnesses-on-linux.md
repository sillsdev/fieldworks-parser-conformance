# Projecting a FieldWorks witness on Linux

A witness (`fieldworks/project.fwdata`, [PROTOCOL.md](../PROTOCOL.md) section 10) becomes HermitCrab input when FieldWorks'
`HCLoader` reads it. `tools/hc-project/` runs that loader on Linux, so a witness can be projected without Windows or
FieldWorks. The suite's checks never build or run it; it is an optional tool for someone who wants to see what a witness
projects to.

What it is made of:

- `vendor/fieldworks/`: `HCLoader.cs`, `IHCLoadErrorLogger.cs` and the two exception files, copied byte for byte from one
  FieldWorks commit (named, with each file's SHA-256, in `vendor/fieldworks/PROVENANCE`), and FieldWorks' licence. They are
  LGPL-2.1-or-later (see [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md)). Never edit them.
  `python3 scripts/suite.py check` fails if one differs from PROVENANCE. To move the pin, run
  `python3 scripts/vendor_fieldworks.py refresh --repo <FieldWorks checkout> --commit <sha>` and commit the result.
- `tools/hc-project/`: a net8 console that compiles those files together with three small stubs of its own, against the
  NuGet packages LibLCM `SIL.LCModel` 11.0.0-beta0182 and Machine `SIL.Machine.Morphology.HermitCrab` 3.8.2 (the version
  FieldWorks 9.3.10 pins). It adds `SlotOrder.cs`, explained below.

## Build and run

You need the .NET 8 SDK (or a newer SDK and `DOTNET_ROLL_FORWARD=Major` to run on a newer runtime) and SIL's ICU 70
libraries (`libicu{data,uc,i18n,io,tu}.so.70`), which are not on NuGet. Motif's `tools/stage-sil-icu.sh` stages them in
`~/.local/share/motif/sil-icu/linux-x64`; point `SIL_ICU_DIR` at another folder if you keep them elsewhere. The build stops
with a message if they are missing, and the tool exits 3 with the fix if they are not beside it at run time. There is no
fallback to a system ICU.

```
dotnet build tools/hc-project -c Release -o /tmp/hcp
dotnet /tmp/hcp/HcProject.dll project edge-cases/<case>/fieldworks/project.fwdata /tmp/<case>.xml
rm -rf tools/hc-project/obj   # it holds absolute paths, which the privacy lint rejects
```

Copy the `fieldworks/` directory first if you do not want LibLCM to touch the checkout. Exit status: 0 projected; 2 the
project did not load or project (the message says why); 3 setup missing; 1 usage. Loader diagnostics (dropped items) go to
stderr and are counted in the `OK ... diagnostics=N` line. `--name NAME` sets the `<Name>` of the language, which otherwise
is the file name without extension (`project`).

## Reading the output

Same project, same XML, byte for byte, apart from line endings (Windows writes CRLF, this tool LF) and the language
`<Name>`. The XML was compared with the one FieldWorks 9.3.10 on Windows wrote for the same witness; the numbers are in the
change that added the tool. LibLCM's hvo numbers appear as `ID` properties and are stable for one project file.

### Order of rules in an affix-template slot

LibLCM returns the affixes of a template slot (`MoInflAffixSlot.Affixes`) in the iteration order of a hash table keyed by
object identity hashes, so the order is not in the project data and differs between runtimes. HermitCrab tries every rule of a
slot, so the order does not change which readings exist, but it numbers the `mrule` ids. `SlotOrder.cs` sorts the rules of
each slot by their MSA id after loading, so the output is the same on every runtime. A slot with one rule is unaffected;
the Windows XML of a witness whose slot holds several rules can list them in another order.
