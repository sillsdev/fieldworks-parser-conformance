# duplicate-environments-free-fluctuate

HermitCrab keeps an allomorph's environments in a `HashSet` and compares two allomorphs with `SetEquals`
(machine `Allomorph.cs`), so an environment listed twice under two identities (two FieldWorks `PhEnvironment`
objects with the same structure) counts once. Two allomorphs whose lists are equal as sets free-fluctuate and
neither blocks the other (`kots` parses). A list that differs by one environment does not (`pols` blocked).

FieldWorks producibility (read from the loader, no witness): `HCLoader.cs` reads each allomorph's environments
into the allomorph's environment set, so two distinct environments of the same shape can be attached to one allomorph.
