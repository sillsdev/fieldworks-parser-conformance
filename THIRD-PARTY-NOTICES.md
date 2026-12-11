# Third-party notices

The suite is released under the MIT License (see [LICENSE](LICENSE)). The notice below covers the one third-party
data family copied into the repository; [NOTICE](NOTICE) names the other sources.

## Unicode CLDR data in the `.ldml` writing-system files

The `.ldml` files under `fieldworks/WritingSystemStore/` of each witness derive from data of the Unicode Common
Locale Data Repository (CLDR), by way of the SIL Locale Data Repository and LibLCM.

The CLDR-derived writing-system data is covered by the Unicode License v3, https://www.unicode.org/license.txt.

## FieldWorks HCLoader in `vendor/fieldworks/`

`vendor/fieldworks/` holds byte-for-byte copies of four C# files and the licence file of FieldWorks
(https://github.com/sillsdev/FieldWorks): `HCLoader.cs`, `IHCLoadErrorLogger.cs`,
`InvalidAffixProcessException.cs` and `InvalidReduplicationFormException.cs` from `Src/LexText/ParserCore/`, and
`License.htm` (as `LICENSE.htm`). They are Copyright (c) SIL International and licensed under the GNU Lesser General
Public License, version 2.1 or later (http://www.gnu.org/licenses/lgpl-2.1.html); the licence text is
`vendor/fieldworks/LICENSE.htm`. The FieldWorks commit and each file's SHA-256 are in `vendor/fieldworks/PROVENANCE`;
`python3 scripts/suite.py check` fails if a file differs from it. The files are never edited here. `tools/hc-project/`
compiles them into a separate console tool that projects a FieldWorks witness to HermitCrab XML; the MIT-licensed
suite itself (the grammars, words and scripts) does not link them.
