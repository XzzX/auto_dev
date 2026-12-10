#!/usr/bin/env bash
# Tests for .claude/gh-workflow/scripts/guard-reads.sh. Run: bash tests/test-guard-reads.sh
set -uo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
hook="$here/../.claude/gh-workflow/scripts/guard-reads.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

mkdir -p "$work/src" "$work/.gh-workflow/plans/p/stages/01" "$work/.claude/skills/x" "$work/sub"
seq 1 400 > "$work/src/big.py"
seq 1 400 > "$work/src/Big.tsx"
seq 1 200 > "$work/src/mid.ts"
seq 1 120 > "$work/src/small.py"
seq 1 400 > "$work/README.md"
seq 1 400 > "$work/data.csv"
seq 1 400 > "$work/tests.log"
seq 1 400 > "$work/.gh-workflow/plans/p/stages/01/notes.md"
seq 1 400 > "$work/.claude/skills/x/SKILL.md"

pass=0 fail=0

# run <expected exit> <command> [cwd]
run() {
  local want="$1" cmd="$2" cwd="${3:-$work}" input got err
  input="$(python3 -c 'import json,sys; print(json.dumps({"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":sys.argv[1]},"cwd":sys.argv[2]}))' "$cmd" "$cwd")"
  err="$(printf '%s' "$input" | bash "$hook" 2>&1 >/dev/null)"
  got=$?
  if [[ "$got" == "$want" ]]; then
    pass=$((pass + 1))
  else
    fail=$((fail + 1))
    printf 'FAIL: want %s got %s: %s\n  %s\n' "$want" "$got" "$cmd" "$err"
  fi
  if [[ "$want" == 2 && "$got" == 2 && "$err" != *"grep -n"* ]]; then
    fail=$((fail + 1))
    printf 'FAIL: rejection does not say how to narrow the read: %s\n' "$err"
  fi
}

# raw <expected exit> <stdin>: malformed input
raw() {
  local want="$1" got
  printf '%s' "$2" | bash "$hook" >/dev/null 2>&1
  got=$?
  if [[ "$got" == "$want" ]]; then pass=$((pass + 1)); else
    fail=$((fail + 1)); printf 'FAIL: raw input want %s got %s: %s\n' "$want" "$got" "$2"; fi
}

# --- cat of large source files is rejected
run 2 'cat src/big.py'
run 2 'cat -n src/Big.tsx'
run 2 "cat $work/src/big.py"
run 2 'cat README.md'
run 2 'cat src/mid.ts src/mid.ts'            # 400 lines in total
run 2 'cd src && cat big.py'
run 2 'cd /nonexistent; cd src && cat big.py'
run 2 'cat big.py' "$work/src"
run 2 'cat < src/big.py'
run 2 'cat src/big.py 2>/dev/null'
run 2 'cat src/big.py | cat'
run 2 'cat src/big.py | tee /dev/null'
run 2 'git status; cat src/big.py'
run 2 'FOO=1 cat src/big.py'
run 2 'env -u GH_TOKEN cat src/big.py'
run 2 '/bin/cat src/big.py'
run 2 'echo hi
cat src/big.py'

# --- cat that stays small, goes elsewhere, or is filtered is allowed
run 0 'cat src/small.py'
run 0 'cat src/mid.ts'
run 0 'cat data.csv'                         # not a source file
run 0 'cat tests.log'
run 0 'cat .gh-workflow/plans/p/stages/01/notes.md'   # workflow state
run 0 'cat .claude/skills/x/SKILL.md'                 # skills and shared files
run 0 'cat src/big.py | grep -n foo'
run 0 'cat src/big.py | wc -l'
run 0 'cat src/big.py > /dev/null'
run 0 'cat src/big.py >> sub/copy.py'
run 0 'cat src/missing.py'
run 0 'cd sub && cat big.py'                 # resolves to sub/big.py, which doesn't exist
run 0 "cat >> .gh-workflow/plans/p/stages/01/notes.md <<'EOF'
## review, now, run
cat src/big.py
EOF"
run 0 'git commit -m "cat src/big.py"'
run 0 'echo cat src/big.py'

# --- sed -n ranges over 120 lines are rejected
run 2 "sed -n '1,200p' src/big.py"
run 2 'sed -n 1,121p src/small.py'
run 2 "sed -n '10,+150p' src/big.py"
run 2 "sed -n '250,\$p' src/Big.tsx"         # 151 lines
run 2 "sed -n '1,80p;200,260p' src/big.py"   # 80 + 61
run 2 "sed -n -e '1,100p' -e '150,180p' src/big.py"
run 2 "sed -n '1,200p' tests.log"            # logs too
run 2 "cd src && sed -n '1,500p' big.py | cat"

# --- narrow or non-printing sed is allowed
run 0 "sed -n '1,120p' src/big.py"
run 0 "sed -n '100,160p' src/big.py"
run 0 "sed -n '350,\$p' src/big.py"          # 51 lines
run 0 "sed -n '1,500p' src/big.py | grep -n foo"
run 0 "sed -n '1,500p' src/big.py > out.txt"
run 0 "sed -n '/^def /,/^\$/p' src/big.py"    # pattern addresses: not judged
run 0 "sed -n '1,\$p'"                        # no file to measure
run 0 "sed -i 's/a/b/' src/big.py"
run 0 "sed 's/a/b/' src/small.py"
run 0 "sed -n '1,400p' .gh-workflow/plans/p/stages/01/notes.md"
run 0 "git worktree list --porcelain | sed -n '1s/^worktree //p'"

# --- head and tail of source files
run 2 'head -n 200 src/big.py'
run 2 'head -200 src/big.py'
run 2 'tail -n 150 src/Big.tsx'
run 2 'tail -n +10 src/big.py'
run 0 'head -n 60 src/big.py'
run 0 'head src/big.py'
run 0 'tail -n +350 src/big.py'
run 0 'tail -n 200 tests.log'
run 0 'head -n 500 src/big.py | grep foo'

# --- everything else, and unparseable input, is allowed
run 0 'grep -n foo src/big.py'
run 0 'rg -n foo src'
run 0 'pytest -q --tb=short > /tmp/x.log 2>&1; tail -n 5 /tmp/x.log'
run 0 'echo "unbalanced'
run 0 ''
raw 0 'not json'
raw 0 '{}'
raw 0 '{"tool_input": {"command": 42}}'

# --- the Read tool
# readtool <expected exit> <file_path> [offset] [limit]
readtool() {
  local want="$1" path="$2" offset="${3:-}" limit="${4:-}" input got err
  input="$(python3 -c '
import json,sys
ti={"file_path":sys.argv[1]}
if sys.argv[2]: ti["offset"]=int(sys.argv[2])
if sys.argv[3]: ti["limit"]=int(sys.argv[3])
print(json.dumps({"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":ti,"cwd":sys.argv[4]}))' "$path" "$offset" "$limit" "$work")"
  err="$(printf '%s' "$input" | bash "$hook" 2>&1 >/dev/null)"
  got=$?
  if [[ "$got" == "$want" ]]; then pass=$((pass + 1)); else
    fail=$((fail + 1)); printf 'FAIL: Read want %s got %s: %s %s %s\n  %s\n' "$want" "$got" "$path" "$offset" "$limit" "$err"; fi
  if [[ "$want" == 2 && "$got" == 2 && "$err" != *"grep -n"* ]]; then
    fail=$((fail + 1)); printf 'FAIL: Read rejection does not say how to narrow: %s\n' "$err"; fi
}
readtool 2 "$work/src/big.py"                 # 400 lines, no limit
readtool 2 src/big.py                         # relative to cwd
readtool 0 "$work/src/mid.ts"                 # 200 lines, no limit: under 300
readtool 2 "$work/src/big.py" 1 200           # limit over 120
readtool 0 "$work/src/big.py" 100 60          # a narrow window
readtool 0 "$work/src/big.py" 150             # no limit, 251 lines from the offset
readtool 0 "$work/data.csv"                   # not a source file
readtool 0 "$work/tests.log"
readtool 0 "$work/.claude/skills/x/SKILL.md"  # exempt
readtool 0 "$work/.gh-workflow/plans/p/stages/01/notes.md"
readtool 0 "$work/src/missing.py"
raw 0 '{"tool_name": "Read", "tool_input": {"file_path": 42}}'

# --- the off switch
if GW_GUARD_READS=off bash "$hook" <<<'{"tool_input":{"command":"cat src/big.py"},"cwd":"'"$work"'"}'; then
  pass=$((pass + 1)); else fail=$((fail + 1)); echo 'FAIL: GW_GUARD_READS=off'; fi

echo "guard-reads: $pass passed, $fail failed"
[[ "$fail" == 0 ]]
