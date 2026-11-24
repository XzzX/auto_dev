# Templates

The single shared copy, used by every gh-* skill. Replace every `<...>`. Delete optional sections that don't
apply rather than leaving them empty. Keep headings and field names exactly as shown,
because agents parse them.

Write bodies to a file and pass them with `--body-file`.

## Brief

Title: `[Brief] <what will change, in plain words>`
Labels: `plan:brief`, `brief:proposed`, and one of `type:bug` / `type:feature` /
`type:architecture`; add `type:breaking` if the register below is not empty.

~~~markdown
## Problem
<What is wrong or missing, and who it affects. For a bug: observed vs. expected
behavior. For a feature: the user need. For architecture: the root causes.>

## Evidence
<What the problem statement rests on: reproducer, bisect result, error output, issue
links, hotspot data, measurements. Link, don't paste huge logs.>

## Baseline health
<Default-branch CI, tests, and hooks: green, or exactly what fails. If red, gh-plan
puts a "get to green" stage first.>

## Decision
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
<The rules the change must establish or restore, each in one sentence, with every input
it spans, where the rule is enforced in one place, and the existing tests that should
cover it (see Test policy in the conventions). gh-plan turns these into the stages'
test plans.>
- <Rule>: inputs <A, B, C>; enforced by <`one_function()` | type | lint rule | can't
  be, because …>; existing tests: <`test_x` (misses B, C) | none>

## Breaking-change register
| # | What breaks | Who is affected | Strategy | Notes |
|---|---|---|---|---|
| B1 | <e.g. `Client.fetch()` returns `Result` instead of throwing> | <callers in `src/app/`> | <expand–contract> | <old form removed after B1 migration stages> |

<Write "None." if the brief allows no breaking changes.>

## Target interfaces
<Exact signatures, schemas, or endpoint shapes that stages will build against, when the
decision introduces or changes them. Optional for small briefs.>

## Sequencing constraints
<Ordering that must hold regardless of how gh-plan splits the work, e.g. "characterization
tests for the order service before any change to it". Optional.>

## Decision records
<Links to ADRs (in the repo or in an open PR), or "None.">

## Open questions
<Anything still undecided. A brief with open questions can't be approved.>
~~~

## Stage issue

Title: `<imperative summary>`; for multi-stage plans prefix with the stage,
e.g. `[Stage 2/4] Add rate-limit middleware`.
Labels: `plan:stage`, `status:ready` or `status:blocked`, the brief's `type:*` label,
and `type:breaking` if this stage makes a breaking change.

~~~markdown
## Context
<Why this work exists, in 2-5 sentences. Link the brief and tracking issue. Assume the
reader has never seen the discussion that produced this plan.>

## Goal
<What is true when this stage is done.>

## Non-goals
- <Things a reasonable implementer might do but must not, e.g. "Don't change the
  public config format; Stage 3 does that.">

## Acceptance criteria
- [ ] <Observable, checkable outcome>
- [ ] <Rule R is protected at the public API for inputs A, B, C (see Test plan)>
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

## Test plan
Follow the Test policy in the conventions.

**Rules to protect:**
- <Rule, in one sentence>: inputs <A, B, C>, observed through <public API entry point
  and the effect checked>

**Enforcement:** <where the rule is enforced in one place (function, type, schema, lint
rule) | can't be enforced in one place, because …>; completeness test: <yes, because
<criterion> | no, because …> (see "Completeness tests: only when they pay")

**Existing tests:** <`tests/test_x.py::test_y` should have caught this / covers this,
and misses <what>; extend it | none found, add to `<file>`, section `<section>`>

**Triage test:** <for bugs, the regression test written during triage, verbatim, as a
new test or as a diff to an existing one; use it as given | none>

**Variant check:** <a plausible different way to break the rule that the tests must
also catch, e.g. "drop `~` expansion for `storage_path` only">

**No new test:** <`E<n>`, one-sentence reason, naming the existing test (E1) or the
type, schema or lint rule (E2) | n/a>

**Run with:** <command>

## Risks
- <Risk and mitigation> (optional)

## Dependencies
Blocked by: <#12, #13 | none>
Blocks: <#15 | none>
Tracking: <#10 | none>
Brief: <#9 | none>
Base: <default branch name | stacked on #12>
~~~

## Tracking issue

Title: `[Plan] <feature name>`
Labels: `plan:tracking` and the brief's `type:*` labels.

~~~markdown
## Goal
<What the whole plan achieves. Brief: #9.>

## Stages
- [ ] #11 Stage 1: <title>, blocked by: none
- [ ] #12 Stage 2: <title>, blocked by: #11
- [ ] #13 Stage 3: <title>, blocked by: #11
- [ ] #14 Stage 4: <title>, blocked by: #12, #13

## Parallelism
<Which stages can run at the same time and why that's safe, e.g. "#12 and #13 both
build on the interface from #11 and touch disjoint directories (`src/api/` vs.
`src/worker/`).">

## Breaking changes
<Register entries and the stages that implement each phase, or "None.">

## Dependency graph
```mermaid
graph TD
  S11["#11 Stage 1"] --> S12["#12 Stage 2"]
  S11 --> S13["#13 Stage 3"]
  S12 --> S14["#14 Stage 4"]
  S13 --> S14
```

## Quarantined checks
<Tests or checks disabled by the get-to-green stage, each with its follow-up issue.
Optional.>

## Status
<Kept current by the agents: one line per merged stage, with the PR link.>
~~~

The checkboxes are a progress view only. The stage issues' Dependencies sections remain
the source of truth.

## PR body

Paraphrase the review summary; don't paste the full review.

~~~markdown
<Closes #42 | Part of #42>
Plan: <#10 | none>  Brief: <#9 | none>

## Summary
<What this PR changes and why, in 2-4 sentences, for a reviewer who hasn't read the issue.>

## Changes
- <Notable change, with the file or area>

## Breaking changes and migration
<"None." or, for each approved register entry: what breaks, who is affected, and what
they need to do. Reference the entry, e.g. "B1 (expand phase).">

## Acceptance criteria
- [x] <criterion from the issue>: <how it was verified, e.g. the test name>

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
<What differs from the issue and why, or "None.">

## Review
<Rounds run, what was fixed, disagreements with reasoning.>

## Follow-ups
- <#57 Title> (optional)

## Notes for dependent stages
<Interface changes or other things later stages must know, or "None.">
~~~
