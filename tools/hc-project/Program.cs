// hc-project: project a FieldWorks project (.fwdata) to HermitCrab XML with FieldWorks' own HCLoader, on Linux.
//   HcProject project <in.fwdata> <out.xml> [--name NAME]
// Exit 0: projected. 1: usage. 2: the project did not load or project (the message says why). 3: setup missing (ICU), with the fix.
using System;
using System.ComponentModel;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using SIL.FieldWorks.WordWorks.Parser;
using SIL.LCModel;
using SIL.LCModel.Core.Text;
using SIL.LCModel.Core.WritingSystems;
using SIL.LCModel.Utils;
using SIL.WritingSystems;

namespace HcProject
{
    internal class Sync : ISynchronizeInvoke
    {
        public bool InvokeRequired => false;
        public IAsyncResult BeginInvoke(Delegate method, object[] args) => throw new NotSupportedException();
        public object EndInvoke(IAsyncResult result) => throw new NotSupportedException();
        public object Invoke(Delegate method, object[] args) => method.DynamicInvoke(args);
    }

    internal class Dirs : ILcmDirectories
    {
        public string ProjectsDirectory { get; set; }
        public string TemplateDirectory => null;
    }

    /// <summary>The headless UI LCModel needs, and the loader's diagnostics sink: every message is printed and counted.</summary>
    internal class Ui : ILcmUI, IHCLoadErrorLogger
    {
        public int Count;
        void R(string k, string m) { Count++; Console.Error.WriteLine("[{0}] {1}", k, m); }
        public ISynchronizeInvoke SynchronizeInvoke { get; } = new Sync();
        public bool ConflictingSave() => false;
        public DateTime LastActivityTime => DateTime.Now;
        public FileSelection ChooseFilesToUse() => throw new NotImplementedException();
        public bool RestoreLinkedFilesInProjectFolder() => throw new NotImplementedException();
        public YesNoCancel CannotRestoreLinkedFilesToOriginalLocation() => throw new NotImplementedException();
        public void DisplayMessage(MessageType type, string message, string caption, string helpTopic) => R(type.ToString(), message);
        public void ReportException(Exception error, bool isLethal) => R("Exception", error.ToString());
        public void ReportDuplicateGuids(string errorText) => R("DupGuids", errorText);
        public void DisplayCircularRefBreakerReport(string msg, string caption) => R(caption, msg);
        public bool Retry(string msg, string caption) => false;
        public bool OfferToRestore(string projectPath, string backupPath) => false;
        public void InvalidShape(string str, int errorPos, IMoMorphSynAnalysis msa) => R("InvalidShape", str);
        public void InvalidAffixProcess(IMoAffixProcess a, bool l, IMoMorphSynAnalysis msa) => R("InvalidAffixProcess", "");
        public void InvalidPhoneme(IPhPhoneme p) => R("InvalidPhoneme", "");
        public void DuplicateGrapheme(IPhPhoneme p) => R("DuplicateGrapheme", "");
        public void InvalidEnvironment(IMoForm f, IPhEnvironment e, string r, IMoMorphSynAnalysis m) => R("InvalidEnvironment", r);
        public void InvalidReduplicationForm(IMoForm f, string r, IMoMorphSynAnalysis m) => R("InvalidReduplicationForm", r);
        public void InvalidRewriteRule(IPhRegularRule p, string r) => R("InvalidRewriteRule", r);
        public void InvalidStrata(string s, string r) => R("InvalidStrata", r);
        public void OutOfScopeSlot(IMoInflAffixSlot s, IMoInflAffixTemplate t, string r) => R("OutOfScopeSlot", r);
        public void UnmatchedReduplicationIndexedClass(IMoForm f, string r, string e) => R("Unmatched", r);
    }

    internal sealed class SetupException : Exception
    {
        public SetupException(string message) : base(message) { }
    }

    internal static class Program
    {
        const int IcuVersion = 70;

        // Motif's Linux recipe (FwDataProjectLoader.Init): SIL's ICU 70 beside the exe, its data directory from the
        // SIL.LCModel.Core content files. Every missing piece throws a SetupException with the fix.
        static void InitIcu()
        {
            var baseDir = AppContext.BaseDirectory;
            var data = Path.Combine(baseDir, "IcuData", $"icudt{IcuVersion}l");
            if (!Directory.Exists(data) || !File.Exists(Path.Combine(baseDir, "IcuData", "data", "UnicodeDataOverrides.txt")))
                throw new SetupException($"ICU data not found under '{baseDir}/IcuData'. Rebuild with `dotnet build tools/hc-project -c Release -o <dir>` after `dotnet restore` (the SIL.LCModel.Core package supplies it).");
            string icuuc = null;
            foreach (var lib in new[] { "data", "uc", "i18n", "io", "tu" })
            {
                var path = Path.Combine(baseDir, $"libicu{lib}.so.{IcuVersion}");
                if (!File.Exists(path))
                    throw new SetupException($"SIL ICU {IcuVersion} library '{Path.GetFileName(path)}' not found beside the tool. Stage SIL's ICU libraries (Motif's tools/stage-sil-icu.sh, or set SIL_ICU_DIR to a folder holding libicu{{data,uc,i18n,io,tu}}.so.{IcuVersion}) and rebuild.");
                NativeLibrary.Load(path);
                if (lib == "uc") icuuc = path;
            }
            Icu.Wrapper.DataDirectory = data;
            NativeLibrary.SetDllImportResolver(typeof(CustomIcu).Assembly, (name, _, _) =>
                string.Equals(name, $"icuuc{IcuVersion}.dll", StringComparison.OrdinalIgnoreCase) ? NativeLibrary.Load(icuuc) : IntPtr.Zero);
            Environment.SetEnvironmentVariable("ICU_DATA", data);
            CustomIcu.InitIcuDataDir();
            if (!CustomIcu.HaveCustomIcuLibrary)
                throw new SetupException("LCModel did not find the SIL ICU libraries (HaveCustomIcuLibrary is false). Check that libicu*.so.70 beside the tool are SIL's build and rebuild.");
            Sldr.Initialize(offlineTestMode: true);
        }

        static int Project(string fwdata, string outXml, string name)
        {
            if (!File.Exists(fwdata)) { Console.Error.WriteLine($"No such project file: {fwdata}"); return 2; }
            var ui = new Ui();
            var full = Path.GetFullPath(fwdata);
            var dirs = new Dirs { ProjectsDirectory = Path.GetDirectoryName(Path.GetDirectoryName(full)) };
            try
            {
                using (var cache = LcmCache.CreateCacheFromExistingData(new FileProjectId(full, name), "en", ui, dirs,
                    new LcmSettings { DisableDataMigration = true }, null))
                {
                    var language = HCLoader.Load(cache, ui);
                    SlotOrder.Apply(language);
                    SIL.Machine.Morphology.HermitCrab.XmlLanguageWriter.Save(language, outXml);
                    Console.WriteLine($"OK strata={language.Strata.Count} diagnostics={ui.Count} bytes={new FileInfo(outXml).Length} {outXml}");
                }
                return 0;
            }
            catch (Exception e)
            {
                Console.Error.WriteLine($"FAIL {e.GetType().Name}: {e.Message}");
                return 2;
            }
        }

        static int Main(string[] args)
        {
            string name = null;
            var rest = args.ToList();
            var at = rest.IndexOf("--name");
            if (at >= 0 && at + 1 < rest.Count) { name = rest[at + 1]; rest.RemoveRange(at, 2); }
            if (rest.Count != 3 || rest[0] != "project")
            {
                Console.Error.WriteLine("usage: HcProject project <in.fwdata> <out.xml> [--name NAME]");
                return 1;
            }
            try { InitIcu(); }
            catch (SetupException e) { Console.Error.WriteLine("SETUP: " + e.Message); return 3; }
            return Project(rest[1], rest[2], name);
        }
    }
}
