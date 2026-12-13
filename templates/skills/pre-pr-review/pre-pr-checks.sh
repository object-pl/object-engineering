#!/usr/bin/env bash
# Local checks before a pull request, run by the pre-PR review skill (guide chapter 7).
# Copy into the repository as tools/pre-pr-checks.sh and set CHECKS to the project's own
# commands, the same ones CI runs. A command that does not apply is left out.
#
# Usage: tools/pre-pr-checks.sh <merge base> <output folder>
# Writes <output folder>/checks.txt with one block per check and the full log of each
# check to <output folder>/logs/. Exit code 0 when every check passed, 1 otherwise.
# PRE_PR_SKIP is a regular expression of check names to skip on this machine, for example
# PRE_PR_SKIP="gpu tests" where there is no GPU. Skipped checks are listed as skipped.
# In a monorepo where the method covers one module, the script lives in that module and
# every git command is limited to it with "-- .".
set -u

base=$1
out=$2
mkdir -p "$out/logs"
report="$out/checks.txt"
: > "$report"

# On Windows "python3" is often only the Store alias, so take the first interpreter that runs.
PY=$(for p in python3 python py; do "$p" -c "" 2>/dev/null && { echo "$p"; break; }; done)

# name|command. The examples are for a Rust workspace. Pass -D warnings to clippy rather
# than through RUSTFLAGS, which rebuilds the whole shared target folder.
# A check that runs in a container (a security scanner, for example) needs the git
# folder too: in a linked worktree .git is a file pointing outside the checkout, so mount
# "$(git rev-parse --git-common-dir)" as well, with :z where SELinux is on.
CHECKS=(
  "build|cargo build --workspace --all-targets"
  "tests|cargo test --workspace"
  "lint|cargo clippy --workspace --all-targets -- -D warnings"
  "format|cargo fmt --all -- --check"
  "dependencies and licences|cargo deny check licenses advisories bans sources"
  "file length|$PY tools/ci/code-budgets.py"
)
TASK_ID='[A-Z]+-[0-9]+'                # task numbers of the project's tracker
MAX_ADDED_BYTES=$((1024 * 1024))        # added files above this size are reported
FORBIDDEN='(^|/)(\.env[^/]*|[^/]*\.local\.[^/]*|[^/]*\.(log|dump|zip|7z)|\.DS_Store|Thumbs\.db|\.idea/.*)$'

failed=0
for entry in "${CHECKS[@]}"; do
  name=${entry%%|*}
  cmd=${entry#*|}
  if [ -n "${PRE_PR_SKIP:-}" ] && [[ "$name" =~ $PRE_PR_SKIP ]]; then
    printf '## %s: skipped (PRE_PR_SKIP)\n\n' "$name" >> "$report"
    continue
  fi
  log="$out/logs/${name// /-}.log"
  bash -c "$cmd" > "$log" 2>&1
  rc=$?
  if [ $rc -eq 0 ]; then status=passed; else status="failed (exit $rc)"; failed=1; fi
  {
    echo "## $name: $status"
    echo "command: $cmd"
    if [ $rc -ne 0 ]; then echo "last lines:"; tail -n 40 "$log"; fi
    echo
  } >> "$report"
done

# Hygiene on what the branch adds, compared with the merge base.
hygiene=$(
  # [T]ODO and [F]IXME keep this script from matching its own pattern; the script is also excluded.
  git diff -U0 --relative "$base" -- . ":(exclude)tools/pre-pr-checks.sh" | grep -E '^\+' | grep -vE '^\+\+\+ (a/|b/|/dev/null)' \
    | grep -P "\b(?:[T]ODO|[F]IXME)\b(?!\((?:$TASK_ID)\))" \
    | sed 's/^/TODO without a task number: /'
  git diff --name-only --relative --diff-filter=A "$base" -- . | grep -E "$FORBIDDEN" \
    | sed 's/^/file that does not belong in the repository: /'
  git diff --name-only --relative --diff-filter=A "$base" -- . | while read -r f; do
    [ -f "$f" ] && [ "$(wc -c < "$f")" -gt "$MAX_ADDED_BYTES" ] && echo "added file over 1 MB: $f"
  done
  git ls-files --others --exclude-standard -- . | sed 's/^/untracked file, not in the review: /'
)
if [ -n "$hygiene" ]; then
  { echo "## hygiene: findings"; echo "$hygiene"; echo; } >> "$report"
else
  echo "## hygiene: passed" >> "$report"
fi

exit $failed
