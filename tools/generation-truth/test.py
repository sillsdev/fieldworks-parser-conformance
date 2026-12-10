#!/usr/bin/env python3
"""Small test of generation-truth (never run by `suite.py check`).

usage: MACHINE_DIR=<sillsdev/machine checkout> python3 tools/generation-truth/test.py

1. Builds the tool against MACHINE_DIR (stops with a message when it is unset: there is no default engine).
2. `--check-members` must exit 0: it fails loudly when the private engine members the tool reflects on
   (Morpher._synthesisRule, Morpher.IsWordValid, Word.MorphologicalRuleUnapplied, Word.NonHeadUnapplied) are gone.
3. For two fixtures whose committed rows are the engine's own and complete (a slotted infix grammar and a compound
   grammar), the tool's readings must equal the committed `parses` of every word that has any.
"""
import os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIXTURES = ["infix-split-root-allomorph-environment", "compound-allomorph-identity"]


def main():
    machine = os.environ.get("MACHINE_DIR")
    if not machine:
        sys.exit("MACHINE_DIR is not set: name the sillsdev/machine checkout to build against")
    out = tempfile.mkdtemp(prefix="generation-truth-")
    try:
        subprocess.run(["dotnet", "build", HERE, "-c", "Release", "-o", out, "-v", "q", "-nologo"], check=True)
    finally:
        # obj/ holds absolute paths; privacy_lint scans the working tree, so leave none behind
        shutil.rmtree(os.path.join(HERE, "obj"), ignore_errors=True)
    dll = os.path.join(out, "GenerationTruth.dll")
    subprocess.run(["dotnet", dll, "--check-members"], check=True)
    failures = 0
    for fx in FIXTURES:
        d = os.path.join(ROOT, "edge-cases", fx)
        y = yaml.safe_load(open(os.path.join(d, "words.yaml"), encoding="utf-8"))
        words = [w for w in y["words"] if w.get("parses")]
        max_roots = (y.get("morpher") or {}).get("MaxRoots", 2)
        r = subprocess.run(
            ["dotnet", dll, os.path.join(d, "grammar.xml"), "--max-roots", str(max_roots), "--words", ",".join(w["word"] for w in words)],
            capture_output=True, text=True, check=True)
        got = {}
        for line in r.stdout.splitlines():
            if not line.startswith("#"):
                surface, sig = line.split("\t")
                got.setdefault(surface, []).append(sig)
        for w in words:
            want = [p["signature"] for p in w["parses"]]
            if sorted(got.get(w["word"], [])) != sorted(want):
                failures += 1
                print(f"FAIL {fx} {w['word']}: committed {sorted(want)} tool {sorted(got.get(w['word'], []))}")
    print("generation-truth test:", "FAIL" if failures else "ok")
    sys.exit(1 if failures else 0)


main()
