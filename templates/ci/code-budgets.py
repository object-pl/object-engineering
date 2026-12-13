#!/usr/bin/env python3
"""Checks the file length budget of guide chapter 10 against a baseline.

Copy this script into the repository, for example scripts/code-budgets.py, and run it
in CI and before a push:

    python3 scripts/code-budgets.py            # check
    python3 scripts/code-budgets.py --ratchet  # write the baseline from today's code

The script counts the lines of every tracked source file without test code (set
COUNT_TEST_CODE when the project's rule covers tests too): files in
test folders and test files are skipped, and in Rust the lines from a `#[cfg(test)]`
line to the end of the file are not counted. A file over MAX_LINES fails unless the
baseline lists it with at least its current size. A baseline entry may only shrink:
when a listed file got smaller, the check fails until the baseline is lowered with
--ratchet in the same pull request. EXCLUDE lists files that are out of the check, each
with its reason in the roadmap (see guide chapter 2, "Project rules").

The other budgets (one type per file, namespace depth and folder, name collisions) are
checked by the language's own linters, for example StyleCop.Analyzers SA1402 and SA1649
and the .NET analyzer IDE0130 for C#, or ESLint max-classes-per-file for TypeScript.
"""
import fnmatch
import json
import subprocess
import sys
from pathlib import Path

MAX_LINES = 300
TARGET_LINES = 150
BASELINE = Path("tools/ci/code-budgets-baseline.json")
SOURCE = ("*.cs", "*.rs", "*.ts", "*.tsx", "*.js", "*.jsx", "*.mjs", "*.cjs", "*.py", "*.go")
TEST = ("tests/*", "*/tests/*", "test/*", "*/test/*", "__tests__/*", "*/__tests__/*",
        "*Tests/*", "*.Tests/*", "*.test.*", "*.spec.*", "*_test.go", "test_*.py")
# COUNT_TEST_CODE = True when the project rule covers test code too: test files and
# folders are then measured, and Rust #[cfg(test)] modules count toward the file.
COUNT_TEST_CODE = False
EXCLUDE = ()  # for example ("src/parser/generated.rs",)


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def counted_lines(path):
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    if path.endswith(".rs") and not COUNT_TEST_CODE:
        for i, line in enumerate(lines):
            if line.strip() == "#[cfg(test)]":
                return i
    return len(lines)


def measure():
    sizes = {}
    for path in tracked_files():
        if not any(fnmatch.fnmatch(path, p) for p in SOURCE):
            continue
        skip = EXCLUDE if COUNT_TEST_CODE else TEST + EXCLUDE
        if any(fnmatch.fnmatch(path, p) for p in skip):
            continue
        n = counted_lines(path)
        if n > MAX_LINES:
            sizes[path] = n
    return sizes


def main():
    sizes = measure()
    if "--ratchet" in sys.argv:
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(dict(sorted(sizes.items())), indent=2) + "\n", encoding="utf-8")
        print(f"Baseline written: {len(sizes)} files over {MAX_LINES} lines.")
        return 0
    baseline = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
    problems = []
    for path, n in sorted(sizes.items()):
        allowed = baseline.get(path)
        if allowed is None:
            problems.append(f"{path}: {n} lines, budget {MAX_LINES} (target {TARGET_LINES}).")
        elif n > allowed:
            problems.append(f"{path}: {n} lines, baseline allows {allowed}; split the file.")
    for path, allowed in sorted(baseline.items()):
        now = counted_lines(path) if Path(path).exists() else 0
        if now < allowed:
            problems.append(f"{path}: baseline {allowed} lines, now {now}; run --ratchet and commit the lower baseline.")
    for p in problems:
        print(p, file=sys.stderr)
    if problems:
        return 1
    print(f"File length budget holds ({len(sizes)} files in the baseline).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
