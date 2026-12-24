# pair-grid

Lists every way two grammar steps can meet (fpc#295), builds tiny grammars for each, generates every word they make and
parses each back. A failure is a word generated and not parsed to the same root and affixes; parses that generation does
not give are counted as `extra`. No answer is written by hand. It is not part of the checks.

- `steps.py`: the step table (letter, how it goes into a grammar, what kind of place it acts on) and the XML.
- `formulas.py`: the formula list, why a formula cannot be, and the grammars for each. `python3 formulas.py` counts them.
- `meet.py`: which meeting places a generated word realised, followed through the rule trace. A cell no word realised is
  `not exercised`.
- `Program.cs`: generates (the engine's synthesis, as `../generation-truth`) and parses at DeletionReapplications 0 and 1.
- `run.py`, `report.py`: run all cells (resumable) and write `grid.tsv` and the summary.

```
HC_DIR=<output folder of the reference hc-conformance build> dotnet build tools/pair-grid -c Release -o /tmp/pg
rm -rf tools/pair-grid/obj tools/pair-grid/bin
stile run --class background -- python3 tools/pair-grid/run.py --worker /tmp/pg/PairGrid.dll --out <dir> --jobs 4
python3 tools/pair-grid/report.py --out <dir>
```

It cannot find a mistake generation and analysis share, a bug in spelling or grammatical features, or one that needs
more steps or longer roots (1 to 4 sounds) than it lists.
