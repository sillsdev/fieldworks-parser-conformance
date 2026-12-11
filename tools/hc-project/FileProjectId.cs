using System.IO;
using SIL.LCModel;

namespace HcProject
{
    /// <summary>An IProjectIdentifier for a .fwdata file on disk (the project's Name, which HCLoader copies into the Language name, defaults to the file name).</summary>
    public sealed class FileProjectId : IProjectIdentifier
    {
        public FileProjectId(string path, string name = null)
        {
            Path = System.IO.Path.GetFullPath(path);
            Name = name ?? System.IO.Path.GetFileNameWithoutExtension(Path);
        }
        public string Name { get; }
        public string UiName => Name;
        public string Path { get; set; }
        public string Handle => Path;
        public string PipeHandle => Path;
        public string ProjectFolder => System.IO.Path.GetDirectoryName(Path);
        public BackendProviderType Type => BackendProviderType.kXML;
    }
}
