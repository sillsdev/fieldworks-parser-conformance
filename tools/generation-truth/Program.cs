// Generation truth: every (surface word, signature) a grammar can produce, from the grammar alone.
//
// The answers come from the engine's own synthesis (Morpher._synthesisRule + IsWordValid), applied to every
// LEGAL combination of roots and morphological rules, and never from an analysis run:
//   * a template: at most one rule per slot, filled in slot order (slot 0 is applied first), every non-optional
//     slot filled;
//   * rules outside templates: any injective sequence of at most --max-affixes of them, in any order;
//   * a compound: head root, a compounding rule, non-head root (a bare root, as AnalysisCompoundingRule requires),
//     up to --max-roots roots in all, optional free affixes on the head before and a template or free chain on the
//     compound after; Morpher.GenerateWords cannot take a compounding rule (it is not a Morpheme), so synthesis is
//     driven through the same private members Morpher.GenerateWords uses (see RequireMembers).
// A grammar with both a template and free rules is refused: how they interleave is not stated anywhere to test.
//
// usage: generation-truth GRAMMAR.xml [--max-affixes N] [--max-roots N] [--words w1,w2,...] [--no-compounds]
//                                     [--group-by REGEX] [--roundtrip --del-reapps N] | --check-members
// --group-by REGEX: a grammar built by scripts/cellmerge.py holds disjoint cells (a `cell` feature on every segment makes
// a rule of one cell unable to apply to a root of another). The key of a root is REGEX's first group on its id and the key
// of a rule is that group on its name (no match: the empty key); only roots and rules with equal keys are combined. This
// only skips combinations that could not synthesise anything; run without it on a small grammar to see that.
// Output (stdout): "# ..." header lines, then one "surface<TAB>signature" line per distinct reading, sorted ordinally.
// The signature is the one the conformance runner prints: morpheme ids in morph order, "|", the surface shape.
// --roundtrip also parses every surface word with the engine and reports (stderr, "MISSING") readings it did not find.
using System.Diagnostics;
using System.Reflection;
using SIL.Machine.Annotations;
using SIL.Machine.FeatureModel;
using SIL.Machine.Morphology.HermitCrab;
using SIL.Machine.Morphology.HermitCrab.MorphologicalRules;
using SIL.Machine.Rules;

const BindingFlags NonPublic = BindingFlags.NonPublic | BindingFlags.Instance;

static (FieldInfo synth, MethodInfo valid, MethodInfo unapply, MethodInfo nonHead) RequireMembers()
{
    var missing = new List<string>();
    FieldInfo synth = typeof(Morpher).GetField("_synthesisRule", NonPublic);
    MethodInfo valid = typeof(Morpher).GetMethod("IsWordValid", NonPublic);
    MethodInfo unapply = typeof(Word).GetMethod("MorphologicalRuleUnapplied", NonPublic);
    MethodInfo nonHead = typeof(Word).GetMethod("NonHeadUnapplied", NonPublic);
    if (synth == null) missing.Add("Morpher._synthesisRule");
    if (valid == null) missing.Add("Morpher.IsWordValid");
    if (unapply == null) missing.Add("Word.MorphologicalRuleUnapplied");
    if (nonHead == null) missing.Add("Word.NonHeadUnapplied");
    if (missing.Count > 0)
        throw new InvalidOperationException(
            "generation-truth reflects on private engine members that this Machine checkout does not have: "
            + string.Join(", ", missing)
            + ". Update tools/generation-truth to the engine's current shape; there is no fallback."
        );
    return (synth, valid, unapply, nonHead);
}

string grammarPath = null;
int maxAffixes = 3,
    maxRoots = 2,
    delReapps = 0;
bool compounds = true,
    roundtrip = false,
    checkMembers = false;
HashSet<string> wanted = null;
System.Text.RegularExpressions.Regex groupBy = null;
for (int i = 0; i < args.Length; i++)
{
    switch (args[i])
    {
        case "--max-affixes": maxAffixes = int.Parse(args[++i]); break;
        case "--max-roots": maxRoots = int.Parse(args[++i]); break;
        case "--del-reapps": delReapps = int.Parse(args[++i]); break;
        case "--words": wanted = args[++i].Split(',').ToHashSet(); break;
        case "--no-compounds": compounds = false; break;
        case "--roundtrip": roundtrip = true; break;
        case "--check-members": checkMembers = true; break;
        case "--group-by": groupBy = new System.Text.RegularExpressions.Regex(args[++i]); break;
        default:
            if (args[i].StartsWith("--")) throw new ArgumentException("unknown option " + args[i]);
            grammarPath = args[i];
            break;
    }
}
var members = RequireMembers();
if (checkMembers)
{
    Console.WriteLine("members ok");
    return 0;
}
if (grammarPath == null) throw new ArgumentException("usage: generation-truth GRAMMAR.xml [options]");

static string Git(string dir, string cmd)
{
    var p = Process.Start(new ProcessStartInfo("git", $"-C \"{dir}\" {cmd}") { RedirectStandardOutput = true, RedirectStandardError = true })!;
    string o = p.StandardOutput.ReadToEnd().Trim();
    p.WaitForExit();
    return o;
}
string machineDir = typeof(Program).Assembly.GetCustomAttributes<AssemblyMetadataAttribute>().First(a => a.Key == "MachineDir").Value;
Console.WriteLine($"# generation-truth for {Path.GetFileName(Path.GetDirectoryName(Path.GetFullPath(grammarPath)))}");
Console.WriteLine($"# engine assembly {System.IO.Path.GetFileName(typeof(Morpher).Assembly.Location)}");
if (Directory.Exists(machineDir))
    Console.WriteLine($"# machine {Git(machineDir, "rev-parse HEAD")}{(Git(machineDir, "status --porcelain --untracked-files=no").Length > 0 ? " (dirty)" : "")}");
Console.WriteLine($"# max-affixes {maxAffixes} max-roots {maxRoots} compounds {compounds}");

Language lang = XmlLanguageLoader.Load(grammarPath);
var morpher = new Morpher(new TraceManager(), lang, 1) { DeletionReapplications = delReapps, MaxStemCount = maxRoots };
var synth = (IRule<Word, ShapeNode>)members.synth.GetValue(morpher);

string Key(string text)
{
    if (groupBy == null) return "";
    var m = groupBy.Match(text ?? "");
    return m.Success ? m.Groups[1].Value : "";
}
var allRoots = lang.Strata.SelectMany(s => s.Entries).ToList();
var strata = lang.Strata.ToList();
var allTemplates = strata.SelectMany(s => s.AffixTemplates).ToList();
var allFree = strata
    .SelectMany(s => s.MorphologicalRules)
    .Where(r => !(r is CompoundingRule) && !(r is MorphemicMorphologicalRule m && m.IsTemplateRule))
    .ToList();
var allCrules = strata.SelectMany(s => s.MorphologicalRules).OfType<CompoundingRule>().ToList();
string TemplateKey(AffixTemplate t) => Key(t.Slots.SelectMany(sl => sl.Rules).Select(r => r.Name).FirstOrDefault() ?? t.Name);
var keys = allRoots.Select(r => Key(r.Id)).Distinct().ToList();

var found = new List<string>();
var errors = 0;

void Emit(Word w)
{
    string surface = w.Shape.ToString(lang.SurfaceStratum.CharacterDefinitionTable, false);
    string sig =
        string.Join("+", w.AllomorphsInMorphOrder.Select(a => a.Morpheme.Id))
        + "|"
        + w.Shape.ToRegexString(w.Stratum.CharacterDefinitionTable, true);
    if (wanted == null || wanted.Contains(surface))
        found.Add(surface + "\t" + sig);
}

void Generate(IEnumerable<(IMorphologicalRule rule, LexEntry nonHead)> steps, LexEntry head)
{
    var stepList = steps.ToList();
    // every allomorph of every root takes part, as in Morpher.GenerateWords
    IEnumerable<(RootAllomorph head, List<RootAllomorph> nh)> Choices()
    {
        var nhLists = stepList.Select(s => s.nonHead == null ? new List<RootAllomorph> { null } : s.nonHead.Allomorphs.ToList()).ToList();
        IEnumerable<List<RootAllomorph>> Product(int i)
        {
            if (i == nhLists.Count) { yield return new(); yield break; }
            foreach (var a in nhLists[i])
                foreach (var rest in Product(i + 1)) { rest.Insert(0, a); yield return rest; }
        }
        foreach (var ha in head.Allomorphs)
            foreach (var p in Product(0)) yield return (ha, p);
    }
    foreach (var (ha, nhs) in Choices())
    {
        try
        {
            var w = new Word(ha, new FeatureStruct());
            for (int i = 0; i < stepList.Count; i++)
            {
                members.unapply.Invoke(w, new object[] { stepList[i].rule, null });
                if (nhs[i] != null)
                    members.nonHead.Invoke(w, new object[] { new Word(nhs[i], new FeatureStruct()) });
            }
            w.Freeze();
            foreach (var v in synth.Apply(w).Where(x => (bool)members.valid.Invoke(morpher, new object[] { x })))
                Emit(v);
        }
        catch (Exception e)
        {
            errors++;
            Console.Error.WriteLine($"ERROR {head.Id} {string.Join("+", stepList.Select(s => s.rule.Name))}: {e.GetType().Name}: {(e.InnerException ?? e).Message}");
        }
    }
}


foreach (var key in keys)
{
    var roots = allRoots.Where(r => Key(r.Id) == key).ToList();
    var templates = allTemplates.Where(t => TemplateKey(t) == key).ToList();
    var free = allFree.Where(r => Key(r.Name) == key).ToList();
    var crules = allCrules.Where(r => Key(r.Name) == key).ToList();
    if (templates.Count > 0 && free.Count > 0)
        throw new NotSupportedException(
            "the grammar has both template rules and rules outside any template" + (key == "" ? "" : " in cell " + key)
            + "; generation-truth does not guess how they interleave"
        );
// Chains are listed outermost rule first, the order Morpher.GenerateWords unapplies them in.
IEnumerable<List<IMorphologicalRule>> FreeChains(int n, List<IMorphologicalRule> used)
{
    yield return new List<IMorphologicalRule>(used);
    if (n == 0) yield break;
    foreach (var r in free)
        if (!used.Contains(r))
        {
            used.Add(r);
            foreach (var c in FreeChains(n - 1, used)) yield return c;
            used.RemoveAt(used.Count - 1);
        }
}
IEnumerable<List<IMorphologicalRule>> TemplateChains(AffixTemplate t, int slot, List<IMorphologicalRule> acc)
{
    // slot 0 is applied first, so the outermost rule comes from the highest slot
    if (slot < 0)
    {
        yield return new List<IMorphologicalRule>(acc);
        yield break;
    }
    var s = t.Slots[slot];
    if (s.Optional)
        foreach (var c in TemplateChains(t, slot - 1, acc)) yield return c;
    foreach (var r in s.Rules)
    {
        acc.Add(r);
        foreach (var c in TemplateChains(t, slot - 1, acc)) yield return c;
        acc.RemoveAt(acc.Count - 1);
    }
}
List<List<IMorphologicalRule>> outerChains =
    templates.Count > 0
        ? templates.SelectMany(t => TemplateChains(t, t.Slots.Count - 1, new())).Distinct(new ChainComparer()).ToList()
        : FreeChains(maxAffixes, new()).ToList();
List<List<IMorphologicalRule>> innerChains = FreeChains(maxAffixes, new()).ToList();

foreach (var head in roots)
{
    foreach (var outer in outerChains)
        Generate(outer.Select(r => (r, (LexEntry)null)), head);
    if (!compounds || crules.Count == 0 || maxRoots < 2) continue;
    // compound shapes: ((head cr1 nh1) cr2 nh2) ... with at most maxRoots roots
    IEnumerable<List<(CompoundingRule, LexEntry)>> Steps(int n)
    {
        if (n == 0) { yield return new(); yield break; }
        foreach (var cr in crules)
            foreach (var nh in roots)
                foreach (var rest in Steps(n - 1)) { var l = new List<(CompoundingRule, LexEntry)> { (cr, nh) }; l.AddRange(rest); yield return l; }
    }
    for (int depth = 1; depth <= maxRoots - 1; depth++)
        foreach (var st in Steps(depth))
            foreach (var pre in innerChains)
                foreach (var post in outerChains)
                {
                    if (templates.Count == 0 && pre.Count + post.Count > maxAffixes) continue;
                    var all = new List<(IMorphologicalRule, LexEntry)>();
                    all.AddRange(post.Select(r => (r, (LexEntry)null)));
                    all.AddRange(st.Select(s => ((IMorphologicalRule)s.Item1, s.Item2)));
                    all.AddRange(pre.Select(r => (r, (LexEntry)null)));
                    Generate(all, head);
                }
}
}

found.Sort(StringComparer.Ordinal);
foreach (var line in found) Console.WriteLine(line);

if (roundtrip)
{
    var byWord = found.Distinct().Select(l => l.Split('\t')).GroupBy(p => p[0]).ToList();
    int missing = 0;
    foreach (var g in byWord)
    {
        var got = morpher.ParseWord(g.Key).Select(w =>
            string.Join("+", w.AllomorphsInMorphOrder.Select(a => a.Morpheme.Id)) + "|" + w.Shape.ToRegexString(w.Stratum.CharacterDefinitionTable, true)).ToHashSet();
        foreach (var p in g)
            if (!got.Contains(p[1])) { missing++; Console.Error.WriteLine($"MISSING (DelReapps {delReapps}) {g.Key}\t{p[1]}"); }
    }
    Console.Error.WriteLine($"roundtrip: {found.Count} readings, {missing} not found by the engine's analysis at DelReapps {delReapps}");
}
Console.Error.WriteLine($"{found.Count} readings, {errors} errors");
return errors == 0 ? 0 : 1;

sealed class ChainComparer : IEqualityComparer<List<IMorphologicalRule>>
{
    public bool Equals(List<IMorphologicalRule> a, List<IMorphologicalRule> b) => a.SequenceEqual(b);
    public int GetHashCode(List<IMorphologicalRule> l) => l.Aggregate(17, (h, r) => h * 31 + r.GetHashCode());
}
