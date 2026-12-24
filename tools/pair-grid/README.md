# pair-grid

Lists every way two of the listed grammar steps can meet (fpc#295), builds tiny grammars for each from the listed configs, generates every word they make and
parses each back. A failure is a word generated and not parsed to the same root and affixes; parses that generation does
not give are counted as `extra`. No answer is written by hand. It is not part of the checks.

- `steps.py`: the step table (letter, how it goes into a grammar, what kind of place it acts on) and the XML.
- `formulas.py`: the formula list, why a formula cannot be, and the grammars for each. `python3 formulas.py` counts them.
- Some formulas FieldWorks can write have no word that could be credited with them: `formulas.verdict` marks them
  `impossible` or `hidden by machine#N`, with the reason. Their grammars still run, and `report.py` stops if a word
  realises one.
- Each cell has three results (`formulas.grammar_kind`): without two-sound insertion (won't fix, machine#727 comment
  8035406800), with one-sound grammars only (a change of two sounds is on hold: real grammars use it), and the two-sound
  insertion grammars alone.
- `meet.py`: which meeting places a generated word realised, followed through the rule trace. A cell no word realised is
  `not exercised`.
- `Program.cs`: generates (the engine's synthesis, as `../generation-truth`) and parses at DeletionReapplications 0, 1 and 4.
- `run.py`, `report.py`: run all cells (resumable) and write `grid.tsv` and the summary. A cell with a grammar that
  crashed, timed out, had an engine error or never ran is `crashed or not run`, never `passed`.
- `raw.py`: every grammar's raw answer is kept in `<dir>/raw` (compressed). After a change to the counting, delete
  `<dir>/units` and `<dir>/pg` and run `run.py` and `pg.py` again with `--replay`: no engine runs. Each record names
  the engine binaries (a hash of the worker's `.dll` folder, and of `pangloss`); a record from other binaries is
  refused, so a new build takes another `--out`.

- `stem.py`: the stem-name units, run by `run.py` (which then needs `--pangloss`). Parsing back cannot see a wrong
  stem-name check, so both engines parse the words the forms make with and without the stem names.
- `pg.py`: the same words on the same grammars through PanGloss (`batch`), one file per unit in `<dir>/pg`.
- `diagnose.py`: shrinks the smallest word that fails at DeletionReapplications 4, per unit and place, to the steps it
  needs, and records what changes it.
- `crosscheck.py`: where Machine passes and PanGloss does not read a word, runs the last rule alone on the recorded
  intermediate shape; another surface means HermitCrab generated a wrong word (machine#650).
- `groups.py`: files those by mechanism: `groups.md`, and `cell-groups.json` for the grid's group column.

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

`stile run --class ... --` only queues the command on a shared machine; leave it off without stile.
`python3 -m unittest discover -s scripts -p 'test_pair_grid.py'` checks the counting without .NET.

It cannot find a mistake generation and analysis share, a bug in spelling or grammatical features, or one that needs
more steps or longer roots (1 to 4 sounds) than it lists.

Acceptance. Of the bugs it was built against it finds 7 of 8: #679, #701, #691, #727, #628, #649 by parsing back, and
#650 where the engines disagree; it misses #630. Of 3 held out it found #520 and missed #686 and machine#739;
machine#739 is found since two-sound insertion became a step. Stem names (machine#663) show only by comparing engines.
