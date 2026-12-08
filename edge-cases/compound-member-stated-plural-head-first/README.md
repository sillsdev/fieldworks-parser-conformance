# compound-member-stated-plural-head-first

The compound rule states the form of its non-head member (plural, head-first) in `NonHeadRequiredHeadFeatures`. The proposed rule (sillsdev/PanGloss#939, sillsdev/machine#677): a root answers to the features of the member it sits in; a required stem name passes when one of its regions is compatible (unifiable) with them, and the default allomorph is ruled out when they lie inside another allomorph's region. An unstated feature is unknown, and unknown is compatible.

The expected rows are the reference's (`--propose` at `reference.commit`). The reference checks a non-head's stem name against the head's whole word and ignores the stated features (machine#663), so the words where it differs from the proposed rule are `reference-defect` rows in `status.yaml`, with `intended` the answer under that rule (derived from the grammar, as PanGloss#950 implements it; no fixed hc.dll build exists).
