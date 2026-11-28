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
run run idea.competitors --answers-file ../answers.yaml
run skip idea.market --reason "no market data yet; revisit after synthesis"
run run idea.discovery --answers-file ../answers.yaml
for i in 1 2 3 4 5; do
  run idea log --who "interview $i" --persona "solo founder" --has-problem y --last-time "last client handoff" --workaround "copied glue code" --pain 4 --notes "confirmed the pain"
done
run run idea.synthesis --answers-file ../answers.yaml
run run idea.assumptions --answers-file ../answers.yaml
run idea prototype --answers-file ../answers.yaml
for i in 1 2 3 4 5; do
  run idea test --who "tester $i" --in-target-profile y --completed-core-task y --would-use y --quote "when can I use this?"
done
run idea verdict --problem-real yes --solution-fits yes --enough-signal yes --evidence "5 of 5 interviews confirmed the pain; 5 of 5 target-profile testers completed the core task"
run challenge --answers-file ../challenge.yaml
run advance

run mvp scope --answers-file ../answers.yaml
run run mvp.architecture --answers-file ../answers.yaml
run mvp build-brief
run mvp session-log --built "the doc-to-draft screen" --decisions "stateless requests, drafts never stored" --assumptions "docs arrive as plain text"
run run mvp.security --answers-file ../answers.yaml
run run mvp.metrics --answers-file ../answers.yaml
run skip mvp.feedback --reason "no users yet; set up intake after the first ten"
run mvp survey --who "user 1" --active y --answer very
run mvp signal --type retention --evidence "three of five early users came back the next week unprompted"
run skip mvp.pivot --reason "no stalled iteration cycles yet"
run challenge --answers-file ../challenge.yaml
run advance

run launch ops --answers-file ../answers.yaml
run run launch.founder_load --answers-file ../answers.yaml
run run launch.tech_debt --answers-file ../answers.yaml
run run launch.compliance --answers-file ../answers.yaml
run run launch.growth --answers-file ../answers.yaml
run challenge --answers-file ../challenge.yaml
run advance

run scale map --answers-file ../answers.yaml
run scale away-test --answers-file ../answers.yaml
run skip scale.enterprise --reason "no enterprise prospects in the pipeline yet"
run skip scale.moat --reason "revisit after ten more customers"
run skip scale.lockin --reason "fewer than ten customers to audit"
run skip scale.gtm --reason "pipeline is still founder-run"
run run scale.knowledge --answers-file ../answers.yaml
run challenge --answers-file ../challenge.yaml
run advance

echo
echo "=== founder status ==="
"$FOUNDER" status
