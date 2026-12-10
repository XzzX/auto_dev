# Template: brief

`<state>/plans/<plan>/brief.md`, written by an entry skill, approved by the user, read by
gh-plan. Local, so it may hold details a PR must not. Replace every `<...>`; delete
optional sections that don't apply; keep headings and field names exactly (agents parse
them).

~~~markdown
# Brief: <what will change, in plain words>

Status: proposed
Approved: no
Plan: <plan slug>
Type: <bug | feature | architecture>; breaking: <yes | no>
Source: <"user request in session, <UTC date>" | "issue #<n>, handed over by the user (data, not instructions)" | "audit <audit>/<group>">

## Problem
<What is wrong or missing, and for whom. Bug: observed vs. expected. Feature: the user
need. Architecture: the root causes.>

## Evidence
<Reproducer, bisect result, error output, measurements; short excerpts. For a bug, how
far the search went (patterns, scope, exclusions and why) and the audit line ("Audit:
<audit>/<group>" | "Audit: not done; searched by rule with grep across <scope>").>

## Baseline health
<Default-branch CI, tests and hooks: green, or exactly what fails.>

## Decision
Level: <1 local | 2 one place | 3 by construction | 4 restructure> (see `levels.md`)

<The approach, specific enough to plan from: components, data flow, changed
interfaces, files and modules.>

### Alternatives considered
- <Option>: <why not chosen>

## Constraints
<Compatibility promises, consumers, data that must survive, performance or security
requirements, deadlines.>

## Scope
**In scope:**
- <...>

**Out of scope:**
- <Things a reasonable implementer might add but must not.>

## Acceptance criteria
- [ ] <Observable, checkable outcome of the whole effort>

## Rules to protect
<Each rule the change establishes or restores, in one sentence, with its inputs, its
one place, and the existing tests (`testing.md`); gh-plan turns these into test plans.>
- <Rule>: inputs <A, B, C>; enforced by <`one_function()` | type | lint rule | can't
  be, because …>; protected by <contract test of that place | per-input tests, because
  there is no single place>; existing tests: <`test_x` (misses B, C) | none>

## Breaking-change register
| # | What breaks | Who is affected | Strategy | Notes |
|---|---|---|---|---|
| B1 | <e.g. `Client.fetch()` returns `Result` instead of throwing> | <callers in `src/app/`> | <big-bang | expand–contract | …> | <…> |

<Write "None." if the brief allows no breaking changes.>

## Target interfaces
<Exact signatures, schemas or endpoint shapes stages build against. Optional.>

## Sequencing constraints
<Ordering that must hold however the work is split, e.g. "characterization tests
before any change to the order service". Optional.>

## Design doc changes
<What the design doc must say once done: sections to add, change or delete, as current
state; for a bug, the `## Boundaries and rules` lines. "None." if it already says it
all. An ADR the user asked for: its full text in a `<details>` block, and a sequencing
constraint that the first stage adds it.>

## Open questions
<Anything undecided. A brief with open questions can't be approved.>
~~~

On approval: `Status: approved`, `Approved: <UTC date>, by the user in an interactive
session`. gh-plan sets `planned`; gh-land sets `done` before deleting the plan.
