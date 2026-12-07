#!/usr/bin/env bash
# This script runs cargo-mutants on the Rust source files changed against a base ref.
# Copy this script into the repository, for example scripts/mutants-pr.sh,
# and call it from the project's task runner and from CI:
#
#   mutants:
#     runs-on: ubuntu-latest
#     steps:
#       - uses: actions/checkout@v4
#         with:
#           fetch-depth: 0
#       - uses: Swatinem/rust-cache@v2
#       - uses: taiki-e/install-action@cargo-mutants
#       - run: bash scripts/mutants-pr.sh "origin/${GITHUB_BASE_REF}"
#         env:
#           MUTANTS_THRESHOLD: "70"
#
# Base ref defaults to origin/main. MUTANTS_THRESHOLD sets the minimum score in
# percent (default 70); the value comes from the project's test suite page on
# the wiki.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
base="${1:-origin/main}"
threshold="${MUTANTS_THRESHOLD:-70}"
git diff "$base"...HEAD -- '*.rs' ':(exclude)tests/**' ':(exclude)**/tests/**' > mutants-pr.diff
if [ ! -s mutants-pr.diff ]; then
  echo "No changed Rust source files; mutation tests skipped."
  exit 0
fi
# Results of an earlier run must not count for this one.
rm -rf mutants.out mutants.out.old
# cargo-mutants exits 0 when every mutant is caught, 2 when some are missed and 3 on
# timeouts; the threshold below decides those cases. Any other code (1: usage error,
# 4: the tests fail even without a mutation) means the tool did not measure anything.
set +e
cargo mutants --in-diff mutants-pr.diff --no-shuffle 2>&1 | tee mutants-pr.log
rc=${PIPESTATUS[0]}
set -e
case "$rc" in
  0|2|3) ;;
  *) echo "cargo-mutants failed with exit code $rc; see mutants-pr.log." >&2; exit 1 ;;
esac
python3 - "$threshold" <<'PY'
import json, os, sys
threshold = float(sys.argv[1])
if not os.path.exists("mutants.out/outcomes.json"):
    # A diff that touches only test code gives cargo-mutants nothing to mutate.
    if "No mutants to filter" in open("mutants-pr.log", encoding="utf-8", errors="replace").read():
        print("No mutants in the changed code.")
        sys.exit(0)
    print("cargo-mutants wrote no outcomes.json; see mutants-pr.log.", file=sys.stderr)
    sys.exit(1)
with open("mutants.out/outcomes.json", encoding="utf-8") as f:
    outcomes = json.load(f)
caught = outcomes.get("caught", 0)
missed = outcomes.get("missed", 0)
timeout = outcomes.get("timeout", 0)
total = caught + missed + timeout
if total == 0:
    print("No viable mutants in the changed code.")
    sys.exit(0)
score = 100.0 * (caught + timeout) / total
print(f"Mutation score {score:.1f} % ({caught} caught, {timeout} timed out, {missed} missed); threshold {threshold:.0f} %.")
if missed:
    print("Missed mutants are listed in mutants.out/missed.txt.")
sys.exit(0 if score >= threshold else 1)
PY
