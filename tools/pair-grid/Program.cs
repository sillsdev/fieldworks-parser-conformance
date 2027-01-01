// Worker for the rule-pair grid. Reads grammar paths from stdin, one per line, and writes one JSON line each:
// every word the grammar generates (with the rules that applied to it) and what the engine parses each one as, at
// DeletionReapplications 0 and 1. Generation is the engine's own synthesis over every root and rule order, as in
// tools/generation-truth (Morpher._synthesisRule + IsWordValid); it never runs analysis.
using System.Reflection;
using System.Text.Json;
using SIL.Machine.Annotations;
using SIL.Machine.FeatureModel;
using SIL.Machine.Morphology.HermitCrab;
using SIL.Machine.Morphology.HermitCrab.MorphologicalRules;
using SIL.Machine.Rules;

const BindingFlags NonPublic = BindingFlags.NonPublic | BindingFlags.Instance;
FieldInfo synthField = typeof(Morpher).GetField("_synthesisRule", NonPublic) ?? throw new("no Morpher._synthesisRule");
MethodInfo valid = typeof(Morpher).GetMethod("IsWordValid", NonPublic) ?? throw new("no Morpher.IsWordValid");
MethodInfo unapply = typeof(Word).GetMethod("MorphologicalRuleUnapplied", NonPublic) ?? throw new("no Word.MorphologicalRuleUnapplied");
MethodInfo nonHead = typeof(Word).GetMethod("NonHeadUnapplied", NonPublic) ?? throw new("no Word.NonHeadUnapplied");

string line;
while ((line = Console.ReadLine()) != null)
{
    var errors = new List<string>();
    var generated = new Dictionary<string, object>();
    var parsed = new Dictionary<string, Dictionary<string, List<string>>>();
    try
    {
        // "G<tab>path" generates only: parsing is then some other engine's job (pg.py).
        // "P<tab>path<tab>word word ..." parses the given words at DeletionReapplications 1 (stem.py).
        string[] ask = line.Split('\t');
        if (ask[0] == "P")
            Parse(ask[1], ask[2].Split(' ', StringSplitOptions.RemoveEmptyEntries), parsed, errors);
        else
            Run(ask[^1], ask[0] == "G", generated, parsed, errors);
    }
    catch (Exception e)
    {
        errors.Add("load: " + e.GetType().Name + ": " + (e.InnerException ?? e).Message);
    }
    Console.WriteLine(JsonSerializer.Serialize(new { gen = generated.Values, parse = parsed, errors }));
    Console.Out.Flush();
}

void Parse(string path, string[] words, Dictionary<string, Dictionary<string, List<string>>> parsed, List<string> errors)
{
    var m = new Morpher(new TraceManager(), XmlLanguageLoader.Load(path), 1) { DeletionReapplications = 1, MaxStemCount = 3 };
    var result = parsed["1"] = new();
    foreach (var s in words)
    {
        try
        {
            result[s] = m.ParseWord(s).Select(Signature).Distinct().ToList();
        }
        catch (Exception e)
        {
            errors.Add($"parse {s} at 1: {(e.InnerException ?? e).GetType().Name}");
            if (errors.Count > 20) return;
        }
    }
}

void Run(string path, bool generateOnly, Dictionary<string, object> generated, Dictionary<string, Dictionary<string, List<string>>> parsed, List<string> errors)
{
    Language lang = XmlLanguageLoader.Load(path);
    var tracer = new Tracer(lang);
    var gen = new Morpher(tracer, lang, 1) { MaxStemCount = 3 };
    var synth = (IRule<Word, ShapeNode>)synthField.GetValue(gen);
    var roots = lang.Strata.SelectMany(s => s.Entries).ToList();
    var rules = lang.Strata.SelectMany(s =>
            s.MorphologicalRules.Concat(
                s.AffixTemplates.SelectMany(t => t.Slots).SelectMany(sl => sl.Rules)))
        .Distinct()
        .ToList();
    var affixes = rules.Where(r => r is not CompoundingRule).ToList();
    var compounds = rules.OfType<CompoundingRule>().ToList();

    // Each rule is used at most once; a compounding rule up to its MaxApplicationCount.
    IEnumerable<List<(IMorphologicalRule rule, RootAllomorph nonHead)>> Chains(List<(IMorphologicalRule, RootAllomorph)> used)
    {
        yield return new(used);
        foreach (var r in affixes.Where(r => used.All(u => u.Item1 != r)))
        {
            used.Add((r, null));
            foreach (var c in Chains(used)) yield return c;
            used.RemoveAt(used.Count - 1);
        }
        foreach (var cr in compounds.Where(cr => used.Count(u => u.Item1 == cr) < cr.MaxApplicationCount))
            foreach (var nh in roots.SelectMany(r => r.Allomorphs))
            {
                used.Add((cr, nh));
                foreach (var c in Chains(used)) yield return c;
                used.RemoveAt(used.Count - 1);
            }
    }

    var surfaces = new SortedSet<string>(StringComparer.Ordinal);
    var chains = Chains(new()).ToList();
    foreach (var head in roots)
        foreach (var headForm in head.Allomorphs)
        foreach (var chain in chains)
        {
            try
            {
                var w = new Word(headForm, new FeatureStruct());
                foreach (var (rule, nh) in chain)
                {
                    unapply.Invoke(w, new object[] { rule, null });
                    if (nh != null) nonHead.Invoke(w, new object[] { new Word(nh, new FeatureStruct()) });
                }
                w.Freeze();
                foreach (var v in synth.Apply(w).Where(x => (bool)valid.Invoke(gen, new object[] { x })))
                {
                    string surface = v.Shape.ToString(lang.SurfaceStratum.CharacterDefinitionTable, false);
                    string sig = Signature(v);
                    var steps = new List<object>();
                    for (var l = v.CurrentTrace as Link; l != null; l = l.Prev)
                        steps.Add(new { rule = l.Rule, @in = l.In, @out = l.Out, sub = l.Sub });
                    steps.Reverse();
                    if (surface.Length == 0) continue; // every sound deleted: not a word
                    var reading = new { surface, sig, steps };
                    generated[surface + "\t" + sig + "\t" + JsonSerializer.Serialize(steps)] = reading;
                    surfaces.Add(surface);
                }
            }
            catch (Exception e)
            {
                errors.Add($"generate {head.Id} {string.Join("+", chain.Select(c => c.rule.Name))}: {(e.InnerException ?? e).GetType().Name}");
                if (errors.Count > 20) return;
            }
        }

    if (generateOnly) return;

    // 4 is not part of the grid: it is run only on words missed at 1, to tell a miss that more deletion
    // re-applications cure (machine#679) from one they do not.
    var wanted = new Dictionary<string, HashSet<string>>();
    foreach (dynamic r in generated.Keys.Select(k => k.Split('\t')))
        (wanted.TryGetValue((string)r[0], out HashSet<string> set) ? set : wanted[(string)r[0]] = new()).Add((string)r[1]);
    foreach (int reapps in new[] { 0, 1, 4 })
    {
        var m = new Morpher(new TraceManager(), lang, 1) { DeletionReapplications = reapps, MaxStemCount = 3 };
        var result = parsed[reapps.ToString()] = new();
        foreach (var s in surfaces)
        {
            if (reapps == 4 && wanted[s].All(sig => parsed["1"].TryGetValue(s, out var got) && got.Contains(sig))) continue;
            try
            {
                result[s] = m.ParseWord(s).Select(Signature).Distinct().ToList();
            }
            catch (Exception e)
            {
                errors.Add($"parse {s} at {reapps}: {(e.InnerException ?? e).GetType().Name}");
                if (errors.Count > 20) return;
            }
        }
    }
}

// Root and affix identity in morph order; a repeated morpheme (the two halves of an infixed root) counts once.
static string Signature(Word w) => string.Join("+", w.AllomorphsInMorphOrder.Select(a => a.Morpheme.Id));

sealed record Link(Link Prev, string Rule, int Sub, List<string> In, List<string> Out);

// Records, on each word, the chain of rules that changed it: the shape before and after, one token per node,
// with "~" in front of a node a rule has marked deleted.
sealed class Tracer : ITraceManager
{
    private static readonly MethodInfo Deleted = typeof(Morpher).Assembly.GetType("SIL.Machine.Morphology.HermitCrab.HermitCrabExtensions")
        .GetMethods(BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Static)
        .First(m => m.Name == "IsDeleted" && m.GetParameters()[0].ParameterType == typeof(ShapeNode));
    private readonly CharacterDefinitionTable _table;

    public Tracer(Language lang) => _table = lang.Strata[0].CharacterDefinitionTable;

    private List<string> Tokens(Word w) =>
        w.Shape.Select(n => ((bool)Deleted.Invoke(null, new object[] { n }) ? "~" : "") + (_table.GetMatchingStrReps(n).FirstOrDefault() ?? "?")).ToList();

    private void Add(string rule, int sub, Word input, Word output) =>
        output.CurrentTrace = new Link((Link)output.CurrentTrace, rule, sub, Tokens(input), Tokens(output));

    public bool IsTracing { get => true; set { } }
    public void PhonologicalRuleApplied(IPhonologicalRule rule, int subruleIndex, Word input, Word output) => Add(rule.Name, subruleIndex, input, output);
    public void MorphologicalRuleApplied(IMorphologicalRule rule, int subruleIndex, Word input, Word output) => Add(rule.Name, subruleIndex, input, output);

    public object GenerateWords(Language lang) => null;
    public void AnalyzeWord(Language lang, Word input) { }
    public void BeginUnapplyStratum(Stratum stratum, Word input) { }
    public void EndUnapplyStratum(Stratum stratum, Word output) { }
    public void PhonologicalRuleUnapplied(IPhonologicalRule rule, int subruleIndex, Word input, Word output) { }
    public void PhonologicalRuleNotUnapplied(IPhonologicalRule rule, int subruleIndex, Word input) { }
    public void BeginUnapplyTemplate(AffixTemplate template, Word input) { }
    public void EndUnapplyTemplate(AffixTemplate template, Word output, bool unapplied, FailureReason reason, object failureObj) { }
    public void MorphologicalRuleUnapplied(IMorphologicalRule rule, int subruleIndex, Word input, Word output) { }
    public void MorphologicalRuleNotUnapplied(IMorphologicalRule rule, int subruleIndex, Word input) { }
    public void CompoundingRuleNotUnapplied(IMorphologicalRule rule, int subruleIndex, Word input, FailureReason reason, object failureObj) { }
    public void CompoundingRuleNotApplied(IMorphologicalRule rule, int subruleIndex, Word input, FailureReason reason, object failureObj) { }
    public void LexicalLookup(Stratum stratum, Word input) { }
    public void SynthesizeWord(Language lang, Word input) { }
    public void BeginApplyStratum(Stratum stratum, Word input) { }
    public void NonFinalTemplateAppliedLast(Stratum stratum, Word word) { }
    public void ApplicableTemplatesNotApplied(Stratum stratum, Word word) { }
    public void EndApplyStratum(Stratum stratum, Word output) { }
    public void PhonologicalRuleNotApplied(IPhonologicalRule rule, int subruleIndex, Word input, FailureReason reason, object failureObj) { }
    public void BeginApplyTemplate(AffixTemplate template, Word input) { }
    public void EndApplyTemplate(AffixTemplate template, Word output, bool applied) { }
    public void MorphologicalRuleNotApplied(IMorphologicalRule rule, int subruleIndex, Word input, FailureReason reason, object failureObj) { }
    public void Blocked(IHCRule rule, Word output) { }
    public void Successful(Language lang, Word word) { }
    public void Failed(Language lang, Word word, FailureReason reason, Allomorph allomorph, object failureObj) { }
}
