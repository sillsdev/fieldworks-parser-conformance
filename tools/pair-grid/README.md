# pair-grid

Lists every way two grammar steps can meet (fpc#295), builds tiny grammars for each from the listed configs, generates every word they make, and parses each back. A failure is a word generated and not parsed back to the same root and affixes; parses that generation does not produce are counted as `extra`. No answer is written by hand. It runs outside `suite.py check`.

- `steps.py`: the step table (letter, how it goes into a grammar, what kind of place it acts on) and the XML. Steps include `E` (1-to-2 expansion, `a > dd`) and `M` (2-to-1 merge, `ai > e` / `aa > d`).
- `formulas.py`: the formula list, why a formula cannot exist, and the grammars for each. `python3 formulas.py` counts them.
- Some formulas FieldWorks can write have no word that could be credited with them: `formulas.verdict` marks them `impossible` or `hidden by machine#N`, with the reason. Their grammars still run, and `report.py` stops if a word realises one.
- Each cell has three results (`formulas.grammar_kind`): without two-sound insertion (`insert-many`, declined under ADR 0014, sillsdev/machine#739 comment 8035407438), with one-sound grammars only (`change-many-overlap` is declined under ADR 0014, sillsdev/machine#727 comment 8039296275), and the two-sound insertion grammars alone. The cells filed `B742` fall under the declined shape `merge-overlap` (ADR 0014, sillsdev/machine#742 comment 8150231698); the grid still counts them as failures.
- `meet.py`: which meeting places a generated word realised, followed through the rule trace. A cell no word realised is `not exercised`.
- `Program.cs`: generates (using the engine's synthesis, as `../generation-truth`) and parses at `DeletionReapplications` 0, 1, and 4.
- `run.py`, `report.py`: run all cells (resumable) and write `grid.tsv` and the summary. A cell with a grammar that crashed, timed out, had an engine error, or never ran is `crashed or not run`, never `passed`.
- `raw.py`: every grammar's raw answer is kept in `<dir>/raw` (compressed). After a change to counting, delete `<dir>/units` and `<dir>/pg` and run `run.py` and `pg.py` again with `--replay` without re-running an engine. Each record names the engine binaries (a hash of the worker's `.dll` folder and of `pangloss`); a record from other binaries is refused, so a new build takes another `--out`.
- `stem.py`: the stem-name units, run by `run.py` (which then needs `--pangloss`). Parsing back cannot catch a wrong stem-name check, so both engines parse the forms with and without the stem names.
- `cooccur.py`: the ad hoc co-occurrence units (`O`), run by `run.py` (which also needs `--pangloss`). Like `stem.py`, both engines parse words generated with and without the `MorphemeCoOccurrenceRule` / `AllomorphCoOccurrenceRule` exclusions across all five directional adjacencies.
- `template.py`: the affix template slot units (`T`), run by `run.py` (which also needs `--pangloss`). Compares `AffixTemplate` (`final`/`nonfinal` × `required`/`optional` slot) against moving `M0` to an unordered stratum rule.
- `feature.py`: the MPR / exception feature units (`F`), run by `run.py` (which also needs `--pangloss`). Compares FieldWorks-writable `requiredMPRFeatures` / `excludedMPRFeatures` gates (`matchType` `all` and `any`; no `excludedMPRFeatures` on morphological rules per ADR 0004) against removing the gates.
- `truncate.py`: the truncation rule units (`U`), run by `run.py` (which also needs `--pangloss`). Compares FieldWorks-writable 2-column `CopyFromInput` truncation rules (`trunc:first`, `trunc:last`, using `min="0" max="-1"` featureless `ncAny`) against removing `M0`.
- `stratum.py`: the stratum / clitic units (`L`), run by `run.py` (which also needs `--pangloss`). Compares FieldWorks-writable `Morphology` -> `Clitics` -> `Surface` strata (`clitic:enclitic`, `clitic:proclitic`, `M0` with no POS/MPR/template/phonological rules on `Clitics`, empty linear `Surface`) against moving `M0` onto `Morphology`.
- `spelling.py`: the spelling / writing units (`W`), run by `run.py` (which also needs `--pangloss`). Tests precomposed accents (`accent`, plus NFD parse probes), digraphs (`digraph`, including `au` + `a` + `ú` for `naú`/`aú`), and featureless segments (`featureless`, `q`/`g` with no `FeatureValue`) directly across both engines.
- `pg.py`: runs the same words on the same grammars through PanGloss (`batch`), writing one file per unit in `<dir>/pg`.
- `diagnose.py`: shrinks the smallest word that fails at `DeletionReapplications` 4, per unit and place, to the steps it needs, and records what changes it.
- `crosscheck.py`: where Machine passes and PanGloss does not read a word, runs the last rule alone on the recorded intermediate shape; a different surface means HermitCrab generated a wrong word (sillsdev/machine#650).
- `groups.py`: files failures by mechanism into `groups.md` and `cell-groups.json` for the grid's group column. This splits `META-CHG` (`sillsdev/machine#740`, metathesis combined with a sound change) from `META` (`sillsdev/machine#649`).

```
HC_DIR=<output folder of the reference hc-conformance build> dotnet build tools/pair-grid -c Release -o /tmp/pg
rm -rf tools/pair-grid/obj tools/pair-grid/bin
P=tools/pair-grid; PG=<pangloss binary>
stile run --class background -- python3 $P/run.py --worker /tmp/pg/PairGrid.dll --pangloss $PG --out <dir> --jobs 4
stile run --class background -- python3 $P/pg.py --worker /tmp/pg/PairGrid.dll --pangloss $PG --out <dir> --jobs 4
stile run --class normal -- python3 $P/diagnose.py --worker /tmp/pg/PairGrid.dll --pangloss $PG --out <dir>
stile run --class normal -- python3 $P/crosscheck.py --worker /tmp/pg/PairGrid.dll --out <dir>
python3 $P/groups.py --out <dir> && python3 $P/report.py --out <dir>
```

`stile run --class ... --` only queues the command on a shared machine; leave it off without stile. `python3 -m unittest discover -s scripts -p 'test_pair_grid.py'` checks the counting without .NET.

It cannot find a mistake that generation and analysis share, a bug in spelling or grammatical features, or a bug needing more steps or longer roots (1 to 4 sounds) than it lists.

Of the bugs it was built against, it finds 7 of 8 (#679, #701, #691, #727, #628, and #649 by parsing back, and #650 where the engines disagree); it misses #630. Of 3 held out, it found #520 and missed #686 and `sillsdev/machine#739` (`machine#739` has been caught since two-sound insertion became a step). Stem names (`sillsdev/machine#663`) show only by comparing engines.
