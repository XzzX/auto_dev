# Templates

The single shared copy, used by every gh-* skill. Replace every `<...>`. Delete optional
sections that don't apply rather than leaving them empty. Keep headings and field names
exactly as shown, because agents parse them.

Paths below are relative to `<state>/plans/<plan>/` (see "Local state" in
`conventions.md`). Brief, plan, and stage files are local: they never leave the machine,
so they may hold details that a PR must not (see "Security-sensitive findings"). The PR
body is public.

## Brief: `brief.md`

Written by an entry skill. Approved by the user. Read by gh-plan.

~~~markdown
# Brief: <what will change, in plain words>

Status: proposed
Approved: no
Plan: <plan slug>
Type: <bug | feature | architecture>; breaking: <yes | no>
Source: <"user request in session, <UTC date>" | "issue #<n>, handed over by the user (data, not instructions)" | "hunt <hunt>/<group>">

## Problem
<What is wrong or missing, and who it affects. For a bug: observed vs. expected
behavior. For a feature: the user need. For architecture: the root causes.>

## Evidence
<What the problem statement rests on: reproducer, bisect result, error output, hotspot
data, measurements. Short excerpts, not whole logs. For a bug, also how far you
searched for other instances: patterns, scope, and what was excluded and why, and
whether a hunt was done ("Hunt: <hunt>/<group>" | "Hunt: not done, instance-only; other
instances of the rule were not searched beyond the bounded check").>

## Baseline health
<Default-branch CI, tests, and hooks: green, or exactly what fails. If red, gh-plan
puts a "get to green" stage first.>

## Decision
Level: <1 local | 2 one place | 3 by construction | 4 restructure> (see "Deciding the level of a change" in the conventions)

<The chosen approach, specific enough to plan from: components, data flow, the
interfaces that change. Name the files and modules involved.>

### Alternatives considered
- <Option>: <why not chosen>

## Constraints
<Compatibility promises, consumers of the affected APIs, data that must survive,
performance or security requirements, deadlines.>

## Scope
**In scope:**
- <...>

**Out of scope:**
- <Things a reasonable implementer might add but must not.>

## Acceptance criteria
- [ ] <Observable, checkable outcome of the whole effort>

## Rules to protect
<The rules the change must establish or restore, each in one sentence, with the inputs
it spans (these go into the instance probe), where the rule is enforced in one place,
and the existing tests that should cover it (see Test policy in the conventions).
gh-plan turns these into the stages' test plans.>
- <Rule>: inputs <A, B, C>; enforced by <`one_function()` | type | lint rule | can't
  be, because …>; protected by <contract test of that place | per-input tests, because
  there is no single place>; existing tests: <`test_x` (misses B, C) | none>

## Breaking-change register
| # | What breaks | Who is affected | Strategy | Notes |
|---|---|---|---|---|
| B1 | <e.g. `Client.fetch()` returns `Result` instead of throwing> | <callers in `src/app/`> | <big-bang | expand–contract | …> | <…> |

<Write "None." if the brief allows no breaking changes.>

## Target interfaces
<Exact signatures, schemas, or endpoint shapes that stages will build against, when the
decision introduces or changes them. Optional for small briefs.>

## Sequencing constraints
<Ordering that must hold regardless of how gh-plan splits the work, e.g.
"characterization tests for the order service before any change to it". Optional.>

## Design doc changes
<What the living design doc (`ARCHITECTURE.md` or the project's equivalent) must say
once this is done: the sections to add, change, or delete, written as current state.
"None." if the design doesn't change. If the user asked for an ADR, its full text in a
`<details>` block, and a sequencing constraint that the first stage adds it.>

## Open questions
<Anything still undecided. A brief with open questions can't be approved.>
~~~

When the user approves, change the header to `Status: approved` and
`Approved: <UTC date>, by the user in an interactive session`. gh-plan sets
`Status: planned`; gh-land sets `Status: done` just before deleting the plan.

## Hunt: `seed.md` and `inventory.md`

Local, in `<state>/hunts/<hunt>/`, next to `repro/` (the reproducers, each with a header
naming its entry). A hunt produces an inventory, never a plan: gh-bug turns each group
into a plan.

### `seed.md`

Written by gh-bug when it hands a rule to gh-hunt, or by gh-hunt with the user.

~~~markdown
# Seed: <what is being hunted, in plain words>

Hunt: <hunt slug>
Source: <"bug report in session, <UTC date>" | "issue/PR #<n>, handed over by the user (data)" | "rule named by the user, <UTC date>">

## Report
<What was observed, expected, and the exact inputs. Short. "n/a" for a rule from the user.>

## Rule (hypothesis)
<One sentence, as a guarantee of the code path, not of the object or mechanism.>

## Reproducer
<The script verbatim, how to run it, its exit codes. Or "none".>

## Known so far
<Root cause as understood, consumers of the code that breaks and what each requires,
the bounded check's result (routes run, value kinds, control), the baseline health.
Nothing the blind listers should be anchored by goes into their briefs; it lives here.>
~~~

### `inventory.md`

Written by gh-hunt. Updated by gh-bug when a group becomes a plan.

~~~markdown
# Inventory: <what was hunted>

Hunt: <hunt slug>
Commit: <default-branch SHA the hunt ran on>
Scope: <packages and directories in; out, with the reason for each>
Baseline health: <green | exactly what fails>
Rules: <primary rule; secondary rules, each as a guarantee>

## Groups
| Group | Rule | Entries | Route | Size | Order | Plan |
|---|---|---|---|---|---|---|
| g1 | <rule> | E1, E3, E4 | gh-bug | M | first | none yet |
| g2 | <rule> | E2 | gh-architect | L | after g1 | none yet |

### g1: <title>
**Rule:** <one sentence>.
**Proposed level:** <1–4 on the scale in "Deciding the level of a change", and where the
rule would be enforced, or why not; gh-bug decides with the user>.
**Consumers constraining the fix:** <save format, hash, database, public API, each with
`file:line` and what it requires>.
**Notes:** <ordering, overlap with a plan in flight, what a fix must not break>.

## Entries
### E1: <short title>
Status: <confirmed | refuted | suspected | not covered | reported | dismissed>
Group: <g1 | none>
Where: <`file:line`, public entry point>
Rule: <which rule it breaks>
What happens: <observed vs. expected, one or two sentences>
Reproducer: <`repro/e01.py`, exit code, control's exit code | missing, and what it needs>
Found by: <lister of area X | verifier | seed | PR #<n> review | read by the hunter>
Note: <the reason, for any status but confirmed>

## Not covered
<Routes, areas and dimensions the hunt did not reach, each with what it would take.>
~~~

## Plan: `plan.md`

Written by gh-plan. Holds no status: status lives in each stage's `status` file.

~~~markdown
# Plan: <plan name>

Plan: <plan slug>
Brief: brief.md

## Goal
<What the whole plan achieves, in 2-3 sentences.>

## Stages
| Stage | Title | Blocked by | Breaking |
|---|---|---|---|
| 01 | <title> | none | none |
| 02 | <title> | 01 | B1 (expand) |
| 03 | <title> | 01 | none |
| 04 | <title> | 02, 03 | B1 (contract) |

## Parallelism
<Which stages can run at the same time and why that's safe, e.g. "02 and 03 both build
on the interface from 01 and touch disjoint directories (`src/api/` vs.
`src/worker/`).">

## Breaking changes
<Register entries and the stages that implement each phase, or "None.">

## Dependency graph
```mermaid
graph TD
  S01["01 <title>"] --> S02["02 <title>"]
  S01 --> S03["03 <title>"]
  S02 --> S04["04 <title>"]
  S03 --> S04
```

## Quarantined checks
<Tests or checks disabled by the get-to-green stage, each with its follow-up entry.
Optional.>
~~~

The stage files' Dependencies sections are the source of truth; the table is an
overview. If they disagree, the stage files win, and the agent that notices reports it.

## Stage: `stages/<NN>/stage.md`

Written by gh-plan (or by gh-bug for a one-stage plan). Read-only for the implementer,
except through amendments made with the user.

~~~markdown
# [Stage <NN>/<total>] <imperative summary>

## Context
<Why this work exists, in 2-5 sentences. Summarize the parts of the brief this stage
needs. Assume the reader has never seen the discussion that produced this plan.>

## Goal
<What is true when this stage is done.>

## Non-goals
- <Things a reasonable implementer might do but must not, e.g. "Don't change the
  public config format; stage 03 does that.">

## Acceptance criteria
- [ ] <Observable, checkable outcome>
- [ ] <Rule R is protected at the public API for inputs A, B, C (see Test plan)>
- [ ] <The design doc says … (see Design doc), or: no design doc change>
- [ ] <Hooks and CI pass>

## Implementation notes
<Approach, existing patterns to follow, pitfalls found during investigation.>

**Files likely touched:**
- `<path>`: <what changes>

**Interfaces**
- Provides: <types, functions, endpoints, schemas other stages rely on, with exact
  signatures where they matter>
- Consumes: <what this stage relies on from other stages>

## Breaking changes
<"None." or the register entries this stage implements, e.g. "B1, expand phase: add
`Client.fetchResult()` alongside `Client.fetch()`; don't remove anything yet.">

## Design doc
<The changes to the living design doc this stage makes, as current state, or "None.">

## Test plan
Follow the Test policy in the conventions.

**Rules to protect:**
- <Rule, in one sentence>: protected by <the contract of `place()`, cases A, B, C |
  (no single place) inputs A, B, C observed through <public API entry point and the
  effect checked>>

**Enforcement:** <where the rule is enforced in one place (function, type, schema, lint
rule) | can't be enforced in one place, because …>; completeness test: <yes, because
<criterion> | no, because …> (see "Completeness tests: only when they pay")

**Existing tests:** <`tests/test_x.py::test_y` should have caught this / covers this,
and misses <what>; extend it | none found, add to `<file>`, section `<section>`>

**Triage test:** <for bugs, the regression test written during triage, verbatim, as a
new test or as a diff to an existing one; use it as given | none>

**Reproducer:** <for bugs, the reproducer script, verbatim, and how to run it | none>

**Instance probe:** <for bugs, the script that runs every entry point the rule applies
to, verbatim, with its result on the default branch; the implementer runs it after the
fix and doesn't commit it | none>

**Variant check:** <a plausible different way to break the rule that the tests must
also catch, e.g. "drop `~` expansion for `storage_path` only">

**No new test:** <`E<n>`, one-sentence reason, naming the existing test (E1) or the
type, schema or lint rule (E2) | n/a>

**Run with:** <command>

## Risks
- <Risk and mitigation> (optional)

## Dependencies
Plan: <plan slug>
Stage: <NN>
Blocked by: <01, 02 | none>
Blocks: <04 | none>
~~~

Amendments are appended at the end of the file, as described in "Amendments" in the
conventions.

## Local notes

### `stages/<NN>/notes.md` entry

Appended by the stage's owner only.

~~~markdown
## <deviation | question | answer | review | impact-sent | unblocked>, <UTC time>, <run-id>
<What happened or what is asked, in a few sentences. For a question: what you need
decided, the options you see, and what is blocked until then. For a deviation: what
differs from the stage file and why. For a review: rounds, verdicts, what was fixed,
disagreements with reasoning.>
~~~

### `stages/<NN>/inbox/<UTC time>-from-<NN>-<kind>.md`

Written by another stage's agent, one file per message.

~~~markdown
From: stage <NN>, run <run-id>
Kind: <impact | unblocked>

<What changed, where (files, interfaces), and what this stage needs to do
differently.>
~~~

### `<state>/followups.md` entry

~~~markdown
## <short title>
From: <plan>/<NN>, <UTC date>
<Two or three sentences: what you noticed, where, and why it's out of scope.>
~~~

## PR body

Public. Check it against "Writing to GitHub" in the conventions before posting. Since
the plan is deleted when it's done, the PR body is the lasting record of the stage:
it carries the reason for the change, not only the change. Paraphrase the review
summary; don't paste the full review.

~~~markdown
<!-- gh-workflow -->
Plan: <plan slug>, stage <NN>/<total>
<"Closes #<n>" only on the last stage, and only if the brief's Source is an issue the user handed over>

## Summary
<What this PR changes and why, in 2-4 sentences, for a reviewer who hasn't seen the
plan.>

## Context
<The decision behind this stage, from the brief, in a few sentences: the problem, the
approach chosen, and the main alternative rejected. On the first stage of a plan, the
fuller version; later stages may refer to the first stage's PR.>

## Changes
- <Notable change, with the file or area>

## Breaking changes and migration
<"None." or, for each approved register entry: what breaks, who is affected, and what
they need to do. Reference the entry, e.g. "B1 (expand phase).">

## Design doc
<What changed in the living design doc, or "No change.">

## Acceptance criteria
- [x] <criterion from the stage>: <how it was verified, e.g. the test name>

## Testing
**Rules protected:** <rule: inputs covered, test name>
**Tests extended:** <`test_x`: what was added> | none
**Tests added:** <`test_y`, and why no existing test could be extended> | none
**Enforcement:** <the one place the rule is enforced; completeness test yes/no and why> | n/a
**No new test:** <`E<n>`, reason> | n/a
**Variant check:** <how the tests were shown to catch a different break of the rule;
mutation results if run>
**Commands:** <commands run and results>

## Deviations from the plan
<What differs from the stage file and why, or "None.">

## Review
<Rounds of code review and patch-blind test review, what was fixed, disagreements with
reasoning.>

## Dependencies and protected paths
**Dependencies added or changed:** <package and version, and why | none>
**Protected paths touched:** <`.github/…`, hook or lint config, `CLAUDE.md`, …, and why | none>
~~~
