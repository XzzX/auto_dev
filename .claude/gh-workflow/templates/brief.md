# Template: brief

Replace every `<...>`. Delete optional sections that don't apply rather than leaving
them empty. Keep headings and field names exactly as shown: agents parse them.

Path: `<state>/plans/<plan>/brief.md`. Local, never leaves the machine, so it may hold
details a PR must not (see "Security-sensitive findings" in `conventions.md`).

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
whether a hunt was done ("Hunt: <hunt>/<group>" | "Hunt: not done; searched by rule with
grep across <scope>").>

## Baseline health
<Default-branch CI, tests, and hooks: green, or exactly what fails. If red, gh-plan
puts a "get to green" stage first.>

## Decision
Level: <1 local | 2 one place | 3 by construction | 4 restructure> (see `levels.md`)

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
and the existing tests that should cover it (see `testing.md`).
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
For a bug, the lines for `## Boundaries and rules` (see `design-doc.md`). "None." if
the design and that section already say it all. If the user asked for an ADR, its full
text in a `<details>` block, and a sequencing constraint that the first stage adds it.>

## Open questions
<Anything still undecided. A brief with open questions can't be approved.>
~~~

When the user approves, change the header to `Status: approved` and
`Approved: <UTC date>, by the user in an interactive session`. gh-plan sets
`Status: planned`; gh-land sets `Status: done` just before deleting the plan.
