# hc-project

A net8 console that projects a FieldWorks witness (`fieldworks/project.fwdata`) to HermitCrab XML with FieldWorks' own
`HCLoader`, on Linux. It compiles the unmodified files in [`../../vendor/fieldworks`](../../vendor/fieldworks) with three
small stubs of its own and `SlotOrder.cs`. The suite's checks never build or run it. Full explanation, the FieldWorks pin and
licence handling: [docs/projecting-witnesses-on-linux.md](../../docs/projecting-witnesses-on-linux.md).

## Build

Needs the .NET 8 SDK and SIL's ICU 70 libraries (`libicu{data,uc,i18n,io,tu}.so.70`), which are not on NuGet. Motif's
`tools/stage-sil-icu.sh` stages them in `~/.local/share/motif/sil-icu/linux-x64`; set `SIL_ICU_DIR` to use another folder.
The build stops with the fix if they are missing. There is no fallback to a system ICU.

```
dotnet build tools/hc-project -c Release -o /tmp/hcp
```

`obj/` and `bin/` here are untracked and ignored; the privacy lint reads tracked files only, so they need no cleanup.

## Run

```
dotnet /tmp/hcp/HcProject.dll project <in.fwdata> <out.xml> [--name NAME]
```

With only a newer .NET runtime installed, set `DOTNET_ROLL_FORWARD=Major`. LibLCM may write beside the project file, so copy
the `fieldworks/` directory first if you want the checkout untouched. `--name` sets the language `<Name>` (default: the file
name without extension).

Exit status: 0 projected; 1 usage; 2 the project did not load or project (the message says why); 3 setup missing (ICU), with
the fix. Loader diagnostics (dropped items) go to stderr and are counted in the `OK ... diagnostics=N` line.
