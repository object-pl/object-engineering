#!/usr/bin/env bash
# Checks that every commit of a pull request that touches the acceptance tests is
# signed with the test agent's SSH key. The implementing agent does not have that key,
# so a change it makes to the acceptance tests fails this job.
#
# Copy this script into the repository, for example scripts/acceptance-signatures.sh.
# The public key of the test agent goes into the allowed signers file named below,
# one line: test-agent@example.com ssh-ed25519 AAAA...  The private key exists only in
# the test agent's environment, and the test agent commits with:
#   git -c gpg.format=ssh -c user.signingkey=<path to its key> commit -S ...
#
# CI job (GitHub Actions):
#
#   acceptance-signatures:
#     if: github.event_name == 'pull_request'
#     runs-on: ubuntu-latest
#     steps:
#       - uses: actions/checkout@v4
#         with:
#           fetch-depth: 0
#       - run: bash scripts/acceptance-signatures.sh "origin/${GITHUB_BASE_REF}"
#
# Base ref defaults to origin/main. ACCEPTANCE_PATHS lists the guarded folders
# (default: tests/acceptance testkit), ALLOWED_SIGNERS the signers file
# (default: .github/test-agent.allowed_signers).
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
base="${1:-origin/main}"
read -r -a paths <<< "${ACCEPTANCE_PATHS:-tests/acceptance testkit}"
signers="${ALLOWED_SIGNERS:-.github/test-agent.allowed_signers}"

[ -s "$signers" ] || { echo "Allowed signers file $signers is missing or empty." >&2; exit 1; }
failed=0
for commit in $(git rev-list "$base"..HEAD -- "${paths[@]}"); do
  # -c instead of git config, so that a local run leaves the developer's .git/config alone.
  if git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile="$signers" verify-commit "$commit" > /dev/null 2>&1; then
    echo "ok      $commit $(git log -1 --format=%s "$commit")"
  else
    echo "UNSIGNED $commit $(git log -1 --format=%s "$commit")" >&2
    failed=1
  fi
done
if [ "$failed" -ne 0 ]; then
  echo "Commits above change ${paths[*]} without the test agent's signature." >&2
  exit 1
fi
echo "Every change to ${paths[*]} is signed by the test agent."
