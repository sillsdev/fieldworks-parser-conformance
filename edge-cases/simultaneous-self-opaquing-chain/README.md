# simultaneous-self-opaquing-chain

Synthetic. A simultaneous voicing rule `[vless] -> [vd] / [vless] _` over roots `ttt` and `tttt`. The output `[vd]` contradicts the `[vless]` left environment, so C# `AnalysisRewriteRule` marks the subrule self-opaquing and its analysis repeats the un-application until nothing more un-applies.

## What it pins

- `tkk`: parses as root `ttt` (signature `TTT|tkk`). One un-application pass turns `tkk` into `ttk` only (the second `k` has a `k` on its left); the repeat turns it into `ttt`. A parser that computes the flag as false, as one compile path once did for every feature-changing simultaneous subrule, finds no analysis.
- `tkkk`: parses as root `tttt` (signature `TTTT|tkkk`). It needs three un-application passes (`tkkk`, `ttkk`, `tttk`, `tttt`), so a parser that stops after two passes finds no analysis; only a repeat to a fixpoint does.
- `ttt`, `tkt`, `ttk`: no analysis. `tkk` is the only word that tells the alternatives apart (repeat to a fixpoint, single pass, no un-application); `ttt`, `tkt` and `ttk` guard against an analysis accepted without the synthesis check.

## Producibility

Read from the loader, with no FieldWorks witness (AGENTS.md section 1): `HCLoader.LoadRewriteRule` writes the simultaneous rule (`ApplicationMode = RewriteApplicationMode.Simultaneous`, census row `phonological-rule @multipleApplicationOrder=simultaneous`).

## Status

The rows come from the reference engine (see `words.yaml`). Written by the PanGloss grammar builder work (#970); not a FieldWorks round trip.
