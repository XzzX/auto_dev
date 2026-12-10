# Templates: plan and stage

Local files under `<state>/plans/<plan>/`. Replace every `<...>`; delete optional
sections that don't apply; keep headings and field names exactly (agents parse them).

## Plan: `plan.md`

Written by gh-plan. No status here: it lives in each stage's `status` file.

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
<Which stages run at the same time and why that's safe, e.g. "02 and 03 build on 01's
interface and touch disjoint directories (`src/api/`, `src/worker/`).">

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

The stage files' Dependencies sections win over the table; whoever notices a
disagreement reports it.

## Stage: `stages/<NN>/stage.md`

Written by gh-plan (or gh-bug for a one-stage plan). Read-only for the implementer;
changed only by amendments made with the user.

~~~markdown
# [Stage <NN>/<total>] <imperative summary>

## Context
<Why this work exists, in 2-5 sentences, summarizing what this stage needs from the
brief, for a reader who never saw the discussion.>

## Goal
<What is true when this stage is done.>

## Non-goals
- <What a reasonable implementer might do but must not, e.g. "Don't change the config
  format; stage 03 does.">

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
- Provides: <what other stages rely on, with exact signatures where they matter>
- Consumes: <what this stage relies on from other stages>

## Breaking changes
<"None." or the register entries this stage implements, e.g. "B1, expand phase: add
`Client.fetchResult()` alongside `Client.fetch()`; don't remove anything yet.">

## Design doc
<The design doc changes this stage makes, as current state, or "None.">

## Test plan
Follow the Test policy in `testing.md`.

**Rules to protect:**
- <Rule, in one sentence>: protected by <the contract of `place()`, cases A, B, C |
  (no single place) inputs A, B, C observed through <public API entry point and the
  effect checked>>

**Enforcement:** <the one place (function, type, schema, lint rule) | can't be one
place, because …>; completeness test: <yes, because <criterion> | no, because …>

**Existing tests:** <`tests/test_x.py::test_y` should have caught this / covers this,
and misses <what>; extend it | none found, add to `<file>`, section `<section>`>

**Triage test:** <bugs: the triage regression test verbatim, new or as a diff; use it
as given | none>

**Reproducer:** <bugs: the script verbatim, and how to run it | none>

**Instance probe:** <bugs: the script verbatim, with its default-branch result; run it
after the fix, don't commit it | none>

**Variant check:** <another plausible way to break the rule the tests must catch, e.g.
"the fix applied to every input but one">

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

Amendments are appended at the end ("Amendments" in `plans.md`).
