namespace SIL.FieldWorks.WordWorks.Parser
{
    // Stub for FieldWorks' HCParser (Src/LexText/ParserCore/HCParser.cs). HCLoader reads only these constants, which are the
    // constant block at lines 35-48 of that file at the vendored commit; the rest of HCParser needs all of ParserCore and is
    // not built here. If a refresh of vendor/fieldworks changes those lines, update this file (the build fails on a new name).
    public static class HCParser
    {
        internal const string CRuleID = "ID";
        internal const string FormID = "ID";
        internal const string FormID2 = "ID2";
        public const string InflTypeID = "InflTypeID";
        public const string MsaID = "ID";
        internal const string PRuleID = "ID";
        internal const string SlotID = "SlotID";
        internal const string TemplateID = "ID";

        internal const string IsNull = "IsNull";
        internal const string IsPrefix = "IsPrefix";
        public const string Env = "Env";
        public const string PrefixEnv = "PrefixEnv";
        public const string SuffixEnv = "SuffixEnv";
    }
}
