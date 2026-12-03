# bad-data-affix-environment-and-unsegmentable-allomorph

A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips the whole definition
(HCLoader.cs 2733-2739) and its second spelling `q` is no segment either. Two more drops follow from it. Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md);
the reference loader that mirrors the drops is sillsdev/machine#665 (`reference.commit`).

- Affix allomorph with a broken environment. Suffix `-t` requires a right environment `y` or `dup`. HCLoader writes a
  suffix's right environment (1626). `GetAffixAllomorphEnvironments` (1217-1220) takes `GetValidEnvironments` (1227-1248), which drops the
  invalid environment and, because one was invalid, yields a blank environment beside the valid ones, so `-t` applies with nothing
  after it: `kat` parses, as does `katy` through the outer suffix `-y`. `-k` has the valid environment alone, so it needs the `-y`
  (`kak` has no parse, `kaky` parses). The root path (`LoadRootAllomorph`, 858-880) only drops the environment; that is the sibling case.
- Unsegmentable allomorph. A lexicon form that spells `q` cannot be segmented. `LoadLexEntry` (773-776) catches
  `InvalidShapeException`, logs it and leaves that allomorph out; `AddEntry` (730-737) adds an entry only if it has an allomorph.
  Root `R2` has `qa` and `ma`: only `qa` goes, `ma` parses. Root `R3` has `kq` alone and is dropped. `qa` and `kq` are `expect_skip` words:
  the engine cannot segment them, and with `dup` respelled `z q` they become words of `R2` and `R3`, so they catch a loader that keeps the
  skipped definition's second spelling. The affix-allomorph paths (1122, 1149, 1181, 1204) catch the same exception and are not exercised here.

Shape: HCLoader makes one allomorph per environment (1166-1191), the blank one included. This grammar has one subrule with two
required environments, which stands for one FieldWorks allomorph with two environments. That is the only shape that detects what #665
closed: with a subrule per environment, the broken one is dropped and applies anywhere under the old loader too, so the old and the new
result are the same. ADR 0010 admits the shape.

Producibility (ADR 0004, amended by ADR 0010): HCLoader writes the grammar after the drops, so this is the project data before them: a
FieldWorks allomorph with several phonological environments, one naming a duplicate-spelled phoneme, and a lexicon form that uses a spelling
the table rejected.

Mutation: respell `dup` as `z q`. The second environment then names a real phoneme `z`, so `-t` needs a right `y` or `z`, and `kat` flips to no parse.
