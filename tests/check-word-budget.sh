#!/usr/bin/env bash
# Word budget for the instructions agents read. Run: bash tests/check-word-budget.sh
# Limits only go down: a change that needs more words removes some elsewhere.
set -uo pipefail
cd "$(dirname "$0")/.."

TOTAL_LIMIT=44400     # every .md file under .claude/
SKILL_LIMIT=2000      # each SKILL.md
CONVENTIONS_LIMIT=1000
declare -A EXCEPTIONS=( [.claude/skills/gh-audit/SKILL.md]=2340 )

fail=0
words() { wc -w < "$1" | tr -d ' '; }

total=$(find .claude -name '*.md' -print0 | xargs -0 cat | wc -w | tr -d ' ')
echo "total: $total / $TOTAL_LIMIT"
(( total > TOTAL_LIMIT )) && { echo "FAIL: total over budget"; fail=1; }

for f in .claude/skills/*/SKILL.md; do
  n=$(words "$f"); limit=${EXCEPTIONS[$f]:-$SKILL_LIMIT}
  (( n > limit )) && { echo "FAIL: $f has $n words (limit $limit)"; fail=1; }
done

n=$(words .claude/gh-workflow/conventions.md)
(( n > CONVENTIONS_LIMIT )) && { echo "FAIL: conventions.md has $n words (limit $CONVENTIONS_LIMIT)"; fail=1; }

exit $fail
