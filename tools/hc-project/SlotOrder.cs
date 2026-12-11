using System.Collections.Generic;
using System.Linq;
using SIL.Machine.Morphology.HermitCrab;

namespace HcProject
{
    /// <summary>
    /// Makes the order of the rules inside each affix-template slot a function of the project data.
    /// HCLoader.LoadAffixTemplate (vendored HCLoader.cs, the `foreach (IMoInflAffMsa msa in slot.Affixes)` loop) takes the rules in
    /// the order LCModel's MoInflAffixSlot.Affixes returns them. That property reads the slot's incoming references from a
    /// SimpleBag, which holds more than one item in a ConcurrentDictionary keyed by the referencing collection, whose hash is
    /// the identity hash of the MoInflAffMsa object. An identity hash depends on the runtime, so the order differs between
    /// .NET Framework and .NET 8 and depends on what the process hashed before. The order carries no meaning (HermitCrab tries
    /// every rule of a slot), but it decides the mrule/msubrule ids in the XML. We sort the rules of each slot by the id of
    /// their MSA (a LibLCM object handle, the same on every runtime for one project file), keeping the loader's order
    /// for rules without one (the null affixes it appends) and for rules of one MSA.
    /// </summary>
    internal static class SlotOrder
    {
        public static void Apply(Language language)
        {
            foreach (var stratum in language.Strata)
                foreach (var template in stratum.AffixTemplates)
                    for (int i = 0; i < template.Slots.Count; i++)
                    {
                        var slot = template.Slots[i];
                        var sorted = slot.Rules.Select((rule, index) => (rule, index))
                            .OrderBy(t => MsaId(t.rule)).ThenBy(t => t.index).Select(t => t.rule).ToArray();
                        if (!sorted.SequenceEqual(slot.Rules))
                            template.Slots[i] = new AffixTemplateSlot(sorted) { Name = slot.Name, Optional = slot.Optional };
                    }
        }

        // Rules of ID-less origin (the appended null affixes) sort after every MSA, in loader order.
        static int MsaId(MorphemicMorphologicalRule rule) =>
            rule.Properties.TryGetValue("ID", out var id) && id is int hvo ? hvo : int.MaxValue;
    }
}
