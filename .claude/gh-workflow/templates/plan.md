# Templates: plan and stage

Replace every `<...>`. Delete optional sections that don't apply rather than leaving
them empty. Keep headings and field names exactly as shown: agents parse them.

Paths are relative to `<state>/plans/<plan>/`. These files are local.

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
Follow the Test policy in `testing.md`.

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
also catch, e.g. "the fix applied to every input but one">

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

Amendments are appended at the end of the file, as described in "Amendments" in
`plans.md`.
