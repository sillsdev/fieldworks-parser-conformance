#!/usr/bin/env python3
"""Refresh vendor/fieldworks/ from one pinned FieldWorks commit, or check that it still matches vendor/fieldworks/PROVENANCE.

    python3 scripts/vendor_fieldworks.py refresh --repo PATH --commit SHA    copy the files with `git show SHA:path`, rewrite PROVENANCE
    python3 scripts/vendor_fieldworks.py check                               fail if a vendored file's sha256 differs from PROVENANCE

The vendored files are byte-for-byte copies of FieldWorks files (LGPL-2.1-or-later, see vendor/fieldworks/LICENSE.htm). Never edit
them: change the pin with `refresh`. tools/hc-project/ source-links them and carries its own stubs. Standard library only.
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

from suite import ROOT

VENDOR = ROOT / "vendor" / "fieldworks"
PROVENANCE = VENDOR / "PROVENANCE"
REPO_URL = "https://github.com/sillsdev/FieldWorks"
# (path in the FieldWorks repository, file name here)
FILES = (
    ("Src/LexText/ParserCore/HCLoader.cs", "HCLoader.cs"),
    ("Src/LexText/ParserCore/IHCLoadErrorLogger.cs", "IHCLoadErrorLogger.cs"),
    ("Src/LexText/ParserCore/InvalidAffixProcessException.cs", "InvalidAffixProcessException.cs"),
    ("Src/LexText/ParserCore/InvalidReduplicationFormException.cs", "InvalidReduplicationFormException.cs"),
    ("License.htm", "LICENSE.htm"),
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def render_provenance(commit: str, hashes: dict, note: str = "") -> str:
    lines = [
        "# Vendored FieldWorks files: byte-for-byte copies, never edited here. Refresh with scripts/vendor_fieldworks.py.",
        f"repo\t{REPO_URL}",
        f"commit\t{commit}",
    ]
    if note:
        lines.append(f"note\t{note}")
    lines += [f"sha256\t{name}\t{hashes[name]}\t{src}" for src, name in FILES]
    return "\n".join(lines) + "\n"


def parse_provenance(text: str):
    """Return (commit, {file name: sha256}, {file name: source path})."""
    commit, hashes, sources = None, {}, {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if cols[0] == "commit":
            commit = cols[1]
        elif cols[0] == "sha256" and len(cols) == 4:
            hashes[cols[1]], sources[cols[1]] = cols[2], cols[3]
    return commit, hashes, sources


def problems(vendor: Path = VENDOR) -> list:
    """Why vendor/fieldworks/ no longer matches PROVENANCE (empty when it does)."""
    provenance = vendor / "PROVENANCE"
    if not vendor.is_dir():
        return ["vendor/fieldworks/ is missing: restore it (git checkout vendor/fieldworks) or run scripts/vendor_fieldworks.py refresh"]
    if not provenance.is_file():
        return [f"{provenance.name} is missing: run scripts/vendor_fieldworks.py refresh"]
    commit, hashes, _ = parse_provenance(provenance.read_text(encoding="utf-8"))
    found = []
    if not commit or len(commit) != 40:
        found.append("PROVENANCE has no 40-character commit line")
    for _src, name in FILES:
        if name not in hashes:
            found.append(f"PROVENANCE has no sha256 row for {name}")
            continue
        path = vendor / name
        if not path.is_file():
            found.append(f"{name} is missing from vendor/fieldworks/")
        elif digest(path.read_bytes()) != hashes[name]:
            found.append(f"{name} differs from its PROVENANCE sha256: vendored files are never edited; "
                         f"revert it (git checkout) or re-pin with scripts/vendor_fieldworks.py refresh")
    known = {name for _src, name in FILES} | {"PROVENANCE"}
    for extra in sorted(p.name for p in vendor.iterdir() if p.name not in known):
        found.append(f"{extra} is not a vendored file listed in scripts/vendor_fieldworks.py")
    return found


def main() -> int:
    found = problems()
    for line in found:
        print(f"  vendor/fieldworks: {line}")
    if not found:
        print("  vendor/fieldworks matches PROVENANCE")
    return 1 if found else 0


def refresh(repo: str, commit: str, note: str) -> int:
    def git(*args):
        return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True).stdout

    full = git("rev-parse", "--verify", commit + "^{commit}").decode().strip()
    blobs = {name: git("show", f"{full}:{src}") for src, name in FILES}  # fetch all first: a failure writes nothing
    hashes = {name: digest(data) for name, data in blobs.items()}
    VENDOR.mkdir(parents=True, exist_ok=True)
    for name, data in blobs.items():
        (VENDOR / name).write_bytes(data)
    PROVENANCE.write_text(render_provenance(full, hashes, note), encoding="utf-8", newline="\n")
    print(f"vendored {len(FILES)} files from {full}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("refresh")
    r.add_argument("--repo", required=True, help="a FieldWorks git checkout")
    r.add_argument("--commit", required=True)
    r.add_argument("--note", default="", help="one line saying why this commit (refresh rewrites PROVENANCE, so repeat the old note if you want to keep it)")
    sub.add_parser("check")
    a = ap.parse_args()
    sys.exit(refresh(a.repo, a.commit, a.note) if a.cmd == "refresh" else main())
