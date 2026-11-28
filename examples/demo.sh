#!/usr/bin/env bash
# Run the entire Founder's Playbook pipeline end to end with the mock provider.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FOUNDER="${FOUNDER:-$REPO_DIR/.venv/bin/founder}"
[ -x "$FOUNDER" ] || FOUNDER="$(command -v founder)"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cd "$TMP"

# One answer per LLM question; challenge files answer the two counterarguments.
cat > answers.yaml <<'EOF'
- We hand-build client integrations and it eats a full unpaid day each time.
EOF
cat > challenge.yaml <<'EOF'
- Five testers said they would pay; two already asked to buy.
- Existing tools only cover the doc-conversion half of the work.
EOF

run() { echo "+ founder $*"; "$FOUNDER" "$@" >/dev/null; }

run init ws --name "Demo Startup"
cd ws

run challenge pre-idea --idea "A tool that turns client API docs into draft integrations" --answers-file ../challenge.yaml
run idea interview --answers-file ../answers.yaml
run idea prototype --answers-file ../answers.yaml
run idea test --answers-file ../answers.yaml
for i in 1 2 3 4 5; do
  run idea log --who "tester $i" --has-problem y --would-use y --notes "confirmed the pain"
done
run idea verdict yes --reason "Five testers confirmed the problem and want it"
run challenge --answers-file ../challenge.yaml
run advance

run mvp scope --answers-file ../answers.yaml
run challenge --answers-file ../challenge.yaml
run advance

run launch ops --answers-file ../answers.yaml
run challenge --answers-file ../challenge.yaml
run advance

run scale map --answers-file ../answers.yaml
run scale away-test --answers-file ../answers.yaml
run challenge --answers-file ../challenge.yaml
run advance

echo
echo "=== founder status ==="
"$FOUNDER" status
