#!/usr/bin/env python3
"""Fail on private material in any file of this public repository.

Lints the files git tracks (the filesystem walk only when there is no .git; a failing git is an error). Looks for: email addresses; home-directory and drive paths (Linux /home/<user>, macOS /Users/<user>,
Windows C:\\Users\\<user>, WSL /mnt/<drive>/); and any extra literal strings listed in the environment
variable PRIVACY_LINT_EXTRA (comma separated, case-insensitive), which is how a maintainer adds a
login or a project name without writing it into this file. Findings print file and line only, never
the matched text. Standard library only.
"""
import os
import re
import subprocess
import sys

from suite import ROOT

PATTERNS = {
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    "linux home path": re.compile(r"(?<![\w.])/home/[A-Za-z0-9_.-]+"),
    "macos home path": re.compile(r"(?<![\w.])/Users/[A-Za-z0-9_.-]+"),
    "windows user path": re.compile(r"[A-Za-z]:\\{1,2}Users\\{1,2}[^\\\s\"'`<>]+", re.I),
    "wsl or drive mount path": re.compile(r"(?<![\w.])/mnt/[a-z](?:/|\b)"),
    "windows repo path": re.compile(r"[A-Za-z]:\\{1,2}(?:repos|Documents)\\", re.I),
}
SKIP_DIRS = {".git", "__pycache__"}


def extra_terms():
    raw = os.environ.get("PRIVACY_LINT_EXTRA", "")
    return [t.strip().lower() for t in raw.split(",") if t.strip()]


def walk_files(root):
    """Every file under root except .git and __pycache__ (the fallback outside a git checkout)."""
    for directory, subdirs, files in os.walk(root):
        subdirs[:] = [d for d in subdirs if d not in SKIP_DIRS]
        for name in files:
            if name == ".git":  # a linked worktree's pointer file, not a tracked file
                continue
            yield os.path.relpath(os.path.join(directory, name), root).replace(os.sep, "/")


class LintError(Exception):
    """The lint could not decide what to scan; the message says how to fix it."""


def lint_files(root):
    """Paths (relative, '/'-separated) to lint: the tracked files of a git checkout, so untracked build output
    (tools/hc-project/obj holds absolute paths) is not linted; the plain filesystem walk only when root has no .git.
    Inside a checkout a failing `git ls-files` raises LintError: it never falls back to the walk."""
    if not os.path.exists(os.path.join(root, ".git")):
        return sorted(walk_files(root))
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        detail = error.stderr.decode("utf-8", errors="replace").strip() if isinstance(error, subprocess.CalledProcessError) else str(error)
        raise LintError(f"privacy lint: `git ls-files` failed in {root} ({detail}). Fix: install git and make sure "
                        f"`git -C {root} ls-files` works (git status, safe.directory), then rerun.") from error
    names = [n for n in out.decode("utf-8", errors="replace").split("\0") if n]
    return sorted(n for n in names if os.path.isfile(os.path.join(root, n)))


def main() -> int:
    extras = extra_terms()
    findings, scanned = [], 0
    try:
        files = lint_files(ROOT)
    except LintError as error:
        print(error)
        return 2
    if not files:
        print(f"privacy lint: scanned 0 files in {ROOT}. Fix: run from the repository checkout; a new file must be "
              "`git add`ed before the lint sees it.")
        return 2
    for relative in files:
        path = os.path.join(ROOT, relative)
        scanned += 1
        with open(path, "rb") as handle:
            text = handle.read().decode("utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in PATTERNS.items():
                if pattern.search(line):
                    findings.append(f"{relative}:{number}: {label}")
            lowered = line.lower()
            for term in extras:
                if term in lowered:
                    findings.append(f"{relative}:{number}: configured term")
    for finding in findings:
        print(finding)
    print(f"privacy lint: {scanned} files, {len(findings)} findings, {len(extras)} extra terms configured")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
