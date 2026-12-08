# simultaneous-self-opaquing-chain

Synthetic. A simultaneous voicing rule `[vless] -> [vd] / [vless] _` over one root `ttt`. The output `[vd]` contradicts the `[vless]` left environment, so C# `AnalysisRewriteRule` marks the subrule self-opaquing and its analysis repeats the un-application until nothing more un-applies.

## What it pins

- `tkk`: parses as root `ttt` (signature `TTT|tkk`). One un-application pass turns `tkk` into `ttk` only (the second `k` has a `k` on its left); the repeat turns it into `ttt`. A parser that computes the flag as false, as one compile path once did for every feature-changing simultaneous subrule, finds no analysis.
- `ttt`, `tkt`, `ttk`: no analysis.

## Status

The rows come from the reference engine (see `words.yaml`). Written by the PanGloss grammar builder work (#970); not a FieldWorks round trip.
