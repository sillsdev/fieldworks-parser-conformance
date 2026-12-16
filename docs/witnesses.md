# FieldWorks witnesses

A test case may carry a `fieldworks/` directory with a real FieldWorks project.
The standard of evidence is in [fieldworks-cannot-say.md](fieldworks-cannot-say.md): a test case's producibility is
a claim read from the loader until it has a witness. Say in the pull request which of the two you rely on. The same
applies to stress test cases ([stress/README.md](../stress/README.md)).

Today only the 52 test cases that carry one are certified today (twelve of them, `affix-edge-environments`, `athabaskan-prefix-complex`, `bantu-extension-chain`, `bantu-extension-required-slot`, `derivation-chain-homophone-roots`, `early-lexicon-agglutinative`, `excluded-cooccurrence`, `prefix-class-density`, `required-template-slot`, `stem-edge-gating-austronesian-nasal-prefix`, `stem-edge-gating-bantu-concord` and `stem-edge-gating-zero-allomorphs`, are stress test cases; the other 6 stress test cases have none).

[PROTOCOL.md](../PROTOCOL.md) section 10 defines it. This repository stores witnesses and checks their shape;
its checks never open one (the optional `tools/hc-project/` projects one; see
[projecting-witnesses-on-linux.md](projecting-witnesses-on-linux.md)). The PanGloss `xample-projector` tool produces and reads them; it stays in PanGloss.

- Add one only when a real project backs the claim. Do not hand-edit `project.fwdata`.
- The directory holds exactly `project.fwdata`, `phonology-mutations.yaml` and `WritingSystemStore/`, and
  `WritingSystemStore/` holds only `.ldml` files.
- Keep each `.ldml` minimal: only the elements that define the writing system (`identity`, `layout`,
  `characters`, `delimiters`, `collations`, `special`). Remove the CLDR locale data LibLCM copies in
  (dates, numbers, units, display names); nothing reads it. Keep the `generation` date at the value the
  other witnesses use, so identical writing systems stay byte-identical.
- `phonology-mutations.yaml` carries `version: 1` and a `base_sha256` equal to the SHA-256 of
  `project.fwdata`. Recompute it whenever the project changes. `scripts/check_fwdata.py` checks it.
- `fieldworks-witness-entities.tsv` records, for each witness whose README names `xample-projector author` flags
  (`--variant-of`, `--msa-copies`, `--env-copies`, `--enclitic-of`), the minimum count of LexEntryRef, MoStemMsa,
  MoInflAffMsa, PhEnvironment and MoAlloAdhocProhib in `project.fwdata`; `check_fwdata.py` fails when a plain `author`
  run lost them. Add a row when a README gains author flags.
- `fieldworks-witness-grammars.tsv` records the SHA-256 of the `grammar.xml` each witness was authored against
  (line endings normalised, as the manifest hashes it). Add a row only when the witness was authored or regenerated
  against that grammar; never update a hash to make the check pass after editing `grammar.xml`. A grammar edit that
  makes a witness stale is a failure until the witness is regenerated. Witnesses that predate the file are listed in
  `fieldworks-stale-witnesses.tsv` until then. (The hash is not in `phonology-mutations.yaml`: its key vocabulary is
  v1 and sillsdev/machine's gate rejects other keys.)
- `fieldworks-witness-meta.tsv` records, for each witness, the PanGloss sha of the tool that made it, the `verify-parity`
  flags (`--expect`, `--word-timeout-seconds`, `--max-memory-mb`) and the per-word outcomes that were not a verified parse
  (`skip`, `resource-limit`, `infinite-loop`); [PROTOCOL.md](../PROTOCOL.md) section 10 gives the columns. Add or replace the row
  whenever you author or regenerate a witness. A value you cannot recover is `unrecorded` with an `unrecoverable:` note in
  `source`, never a guess. `check_fwdata.py` fails on a missing, extra or malformed row.
- `.gitattributes` marks `*.fwdata` binary: its exact bytes are hashed, so do not let an editor or a checkout
  change its line endings.
- No file may carry a username, email address, or local path. `scripts/privacy_lint.py` fails on them. It lints tracked files, so `git add` a new file before `suite.py check` will see it; it fails (not falls back) if `git ls-files` fails or scans 0 files.

