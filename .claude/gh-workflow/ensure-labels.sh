#!/usr/bin/env bash
# Create or update the gh-workflow labels in the current repo. Safe to rerun.
set -euo pipefail
create() { gh label create "$1" --color "$2" --description "$3" --force >/dev/null && echo "label ok: $1"; }
create "plan:brief"                 "c5def5" "Brief: what to build and why"
create "brief:proposed"             "fef2c0" "Brief awaiting approval"
create "brief:approved"             "0e8a16" "Brief approved; may be planned"
create "plan:tracking"              "5319e7" "Tracking issue of a multi-stage plan"
create "plan:stage"                 "1d76db" "One implementable stage (one PR)"
create "status:ready"               "0e8a16" "Dependencies satisfied; may be claimed"
create "status:blocked"             "b60205" "Waiting on dependencies"
create "status:in-progress"         "fbca04" "Claimed by an agent"
create "status:needs-clarification" "d93f0b" "Stopped pending a human answer"
create "status:in-review"           "0052cc" "PR open"
create "type:bug"                   "d73a4a" "Originated as a bug"
create "type:feature"               "a2eeef" "Originated as a feature"
create "type:architecture"          "7057ff" "Originated as an architecture change"
create "type:breaking"              "e99695" "Contains an approved breaking change"
