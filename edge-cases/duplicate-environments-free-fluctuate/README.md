# duplicate-environments-free-fluctuate

HermitCrab keeps an allomorph's environments in a `HashSet` and compares two allomorphs with `SetEquals`
(machine `Allomorph.cs`), so an environment listed twice under two identities (two FieldWorks `PhEnvironment`
objects with the same structure) counts once. Two allomorphs whose lists are equal as sets free-fluctuate and
neither blocks the other (`kots` parses). A list that differs by one environment does not (`pols` blocked).

FieldWorks producibility (read from the loader, no witness; ADR 0004): `HCLoader.LoadRootAllomorph`
(`Src/LexText/ParserCore/HCLoader.cs`, FieldWorks `936ae91fe7`, lines 864-870) loops over `allo.PhoneEnvRC` and
calls `hcAllo.Environments.Add(new AllomorphEnvironment(...) { Name = env.StringRepresentation.Text })` once per
`IPhEnvironment`. The name is not part of `AllomorphEnvironment` equality, so two distinct `PhEnvironment` objects of
the same shape reach the allomorph's `HashSet` as equal members. Affix allomorphs add one environment per
`IPhEnvironment` the same way (lines 1626 and 1653).
