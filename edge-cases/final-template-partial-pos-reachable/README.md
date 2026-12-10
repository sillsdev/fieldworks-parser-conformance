A final template, an ordinary suffix `o` after it, and a partial suffix `u` on nominals that a verb-making suffix `e` can reach.

HermitCrab turns the analysis-side final-template refusal off for the whole grammar when any rule is partial (AnalysisAffixTemplateRule.cs:74), and refuses in synthesis instead (SynthesisAffixProcessRule.cs:62-67). A PanGloss analysis prune that refuses a final template followed by `o` for words whose part of speech cannot reach a partial rule must not refuse here: `pomauetio` needs the chain through the part-of-speech change. Words are invented.
