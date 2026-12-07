#!/usr/bin/env bash
# This script runs Stryker on the .NET or TypeScript source files changed against a base ref.
# Copy this script into the repository, for example scripts/stryker-pr.sh,
# and call it from the project's task runner and from CI:
#
#   mutants:
#     runs-on: ubuntu-latest
#     steps:
#       - uses: actions/checkout@v4
#         with:
#           fetch-depth: 0
#       # .NET setups add actions/setup-dotnet@v4 and `dotnet tool restore`.
#       # TypeScript setups add actions/setup-node@v4 and `npm ci`.
#       - run: bash scripts/stryker-pr.sh "origin/${GITHUB_BASE_REF}"
#         env:
#           MUTANTS_THRESHOLD: "70"
#
# Base ref defaults to origin/main. MUTANTS_THRESHOLD sets the minimum score in
# percent (default 70); the value comes from the project's test suite page on
# the wiki. STRYKER_STACK may be set to "dotnet" or "ts"; when unset, the script
# detects the stack from the files in the repository root.
#
# Each stack uses the flag supported by the Stryker documentation:
# - .NET runs `dotnet stryker --since:<base>`, which diffs against the git ref
#   and marks mutants outside the changed code as Ignored in the JSON report.
# - TypeScript runs `stryker run --mutate` from node_modules/.bin with the comma-separated list of
#   changed source files. `--incremental` is avoided here because it compares
#   against a saved baseline file (reports/stryker-incremental.json) and mutates
#   the whole repository on a clean CI runner that has no baseline.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
base="${1:-origin/main}"
threshold="${MUTANTS_THRESHOLD:-70}"

stack="${STRYKER_STACK:-}"
if [ -z "$stack" ]; then
  if [ -f stryker-config.json ]; then
    stack="dotnet"
  elif compgen -G 'stryker.config.*' > /dev/null || compgen -G 'stryker.conf.*' > /dev/null; then
    stack="ts"
  elif compgen -G '*.sln*' > /dev/null || compgen -G '*.csproj' > /dev/null; then
    stack="dotnet"
  elif [ -f package.json ]; then
    stack="ts"
  else
    echo "Cannot detect stack; set STRYKER_STACK=dotnet or STRYKER_STACK=ts." >&2
    exit 1
  fi
fi

if [ "$stack" = "dotnet" ]; then
  changed="$(git diff --name-only --diff-filter=ACMR "$base"...HEAD -- \
    '*.cs' \
    ':(exclude)*Tests/**' ':(exclude)**/*Tests/**' \
    ':(exclude)*Test/**' ':(exclude)**/*Test/**' \
    ':(exclude)tests/**' ':(exclude)**/tests/**')"
  if [ -z "$changed" ]; then
    echo "No changed C# source files; mutation tests skipped."
    exit 0
  fi
  rm -rf StrykerOutput
  # Stryker exits non-zero when it fails to run; no break threshold is configured, so a
  # low score alone does not fail it. The threshold below decides the score.
  dotnet stryker --since:"$base" --reporter json --reporter cleartext --output StrykerOutput
  report_glob="StrykerOutput/**/mutation-report.json"
elif [ "$stack" = "ts" ]; then
  changed="$(git diff --name-only --diff-filter=ACMR "$base"...HEAD -- \
    '*.ts' '*.tsx' \
    ':(exclude)*.d.ts' ':(exclude)**/*.d.ts' \
    ':(exclude)*.test.*' ':(exclude)**/*.test.*' \
    ':(exclude)*.spec.*' ':(exclude)**/*.spec.*' \
    ':(exclude)tests/**' ':(exclude)**/tests/**' \
    ':(exclude)__tests__/**' ':(exclude)**/__tests__/**')"
  if [ -z "$changed" ]; then
    echo "No changed TypeScript source files; mutation tests skipped."
    exit 0
  fi
  mutate_list="$(printf '%s\n' "$changed" | tr '\n' ',')"
  mutate_list="${mutate_list%,}"
  # The json reporter writes reports/mutation/mutation.json by default.
  rm -f reports/mutation/mutation.json
  # The project's own Stryker binary, installed by npm ci, without npx.
  ./node_modules/.bin/stryker run --mutate "$mutate_list" --reporters json,clear-text
  report_glob="reports/mutation/mutation.json"
else
  echo "Unknown STRYKER_STACK '$stack'; expected dotnet or ts." >&2
  exit 1
fi

python3 - "$threshold" "$report_glob" <<'PY'
import glob, json, sys

threshold = float(sys.argv[1])
matches = sorted(glob.glob(sys.argv[2], recursive=True))
if not matches:
    # Stryker ran without an error, so the missing report means nothing was mutated.
    print("No mutants in the changed code.")
    sys.exit(0)
report_path = matches[-1]
with open(report_path, encoding="utf-8") as f:
    report = json.load(f)

caught = 0
missed = 0
timeout = 0
for file_result in report.get("files", {}).values():
    for mutant in file_result.get("mutants", []):
        status = mutant.get("status")
        if status == "Killed":
            caught += 1
        elif status == "Timeout":
            timeout += 1
        elif status in ("Survived", "NoCoverage"):
            missed += 1

total = caught + missed + timeout
if total == 0:
    print("No viable mutants in the changed code.")
    sys.exit(0)
score = 100.0 * (caught + timeout) / total
print(f"Mutation score {score:.1f} % ({caught} caught, {timeout} timed out, {missed} missed); threshold {threshold:.0f} %.")
if missed:
    print(f"Missed mutants are listed in {report_path}.")
sys.exit(0 if score >= threshold else 1)
PY
