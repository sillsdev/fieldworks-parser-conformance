# pair-grid

Lists every way two grammar steps can meet (fpc#295), builds tiny grammars for each, generates every word they make and
parses each back. A failure is a word generated and not parsed to the same root and affixes; parses that generation does
not give are counted as `extra`. No answer is written by hand. It is not part of the checks.

- `steps.py`: the step table (letter, how it goes into a grammar, what kind of place it acts on) and the XML.
- `formulas.py`: the formula list, why a formula cannot be, and the grammars for each. `python3 formulas.py` counts them.
- `meet.py`: which meeting places a generated word realised, followed through the rule trace. A cell no word realised is
  `not exercised`.
- `Program.cs`: generates (the engine's synthesis, as `../generation-truth`) and parses at DeletionReapplications 0, 1 and 4.
- `run.py`, `report.py`: run all cells (resumable) and write `grid.tsv` and the summary.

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
stile run --class background -- python3 $P/run.py --worker /tmp/pg/PairGrid.dll --out <dir> --jobs 4
stile run --class background -- python3 $P/pg.py --worker /tmp/pg/PairGrid.dll --pangloss $PG --out <dir> --jobs 4
stile run --class normal -- python3 $P/diagnose.py --worker /tmp/pg/PairGrid.dll --pangloss $PG --out <dir>
stile run --class normal -- python3 $P/crosscheck.py --worker /tmp/pg/PairGrid.dll --out <dir>
python3 $P/groups.py --out <dir> && python3 $P/report.py --out <dir>
```

It cannot find a mistake generation and analysis share, a bug in spelling or grammatical features, or one that needs
more steps or longer roots (1 to 4 sounds) than it lists.

Acceptance. Of the bugs it was built against it finds 7 of 8: #679, #701, #691, #727, #628, #649 by parsing back, and
#650 where the engines disagree; it misses #630. Of 3 held out it found #520 and missed #686 and machine#739.
