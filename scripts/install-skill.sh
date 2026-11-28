#!/usr/bin/env bash
# Symlink the founder-pipeline skill into the agent skill dirs that exist.
# Never touches a dir that does not exist or a path that is not a symlink.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_SRC="$REPO_DIR/skills/founder-pipeline"

for dir in "$HOME/.claude/skills" "$HOME/.hermes/skills"; do
  [ -d "$dir" ] || continue
  link="$dir/founder-pipeline"
  if [ -L "$link" ]; then
    if [ "$(readlink "$link")" = "$SKILL_SRC" ]; then
      echo "already linked: $link"
    else
      echo "skip (symlink points elsewhere): $link"
    fi
    continue
  fi
  if [ -e "$link" ]; then
    echo "skip (not a symlink): $link"
    continue
  fi
  ln -s "$SKILL_SRC" "$link"
  echo "linked: $link -> $SKILL_SRC"
done
