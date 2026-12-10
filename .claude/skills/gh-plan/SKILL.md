---
name: gh-plan
description: Turn an approved brief (from gh-bug, gh-feature or gh-architect) into an implementation plan that parallel agents can execute, written as local plan and stage files in the gh-workflow state directory, with explicit dependencies, parallelism, stabilization stages and phased breaking changes. Use whenever the user wants to plan or break down work into stages, prepare work for implementation agents, or hands over a plan or brief name.
---

# gh-plan

Produce a plan an implementation agent with **zero prior context** can execute: each
stage file must hold everything its agent needs.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`references/` is next to this file. Read `conventions.md` now; other files only when a
step names them.

## 1. Preflight

Run the Tooling checks and work out `<state>`.

## 2. Load the brief

Input is a plan slug: validate it, read "Brief" in `plans.md`, then the brief.

- `approved` with an `Approved:` date: plan it.
- `proposed`: stop. Interactively, offer to go through it for approval; autonomously,
  report that it awaits approval.
- `approved` with `plan.md` and stages but no `status` files: a drafted plan (gh-bug's
  single fix). Check it against steps 3–5, fix what's off, go to step 8.
- `planned` or `done`, or stages have status files: ask whether to extend; if so, read
  `references/extend.md` instead of steps 3–8.
- Open questions, or a Decision without `Level:` ("The scale" in `levels.md`): ask; don't
  choose a level yourself.

**The brief's decisions are settled**: decision, scope, target interfaces, breaking-change
register, design doc changes, sequencing. If one is unworkable, ask; never quietly plan
something else or add unlisted breaking changes.

**No brief** (the user describes the work): read `references/without-brief.md`.

## 3. Investigate the codebase

Find the seams to split along. The plan names real files, modules, functions and tests:
not "update the API layer" but "add a `RateLimiter` middleware in `src/http/middleware/`
and register it in `src/http/app.ts`". Note patterns to follow, how tests and checks
run, and which file is the design doc (opening of `design-doc.md`). Use Explore
subagents for breadth, but read the key places yourself before fixing stage boundaries.

## 4. Decide the shape

### Mandatory first stages

Read "Baseline health" in `plans.md`. In order, before everything else:

1. **Get to green**, if the baseline is red: one stage that makes build, tests, hooks and
   CI pass, fixing what's quick and quarantining the rest (each with a reason in the
   code, a follow-up, and a line in the plan's Quarantined checks). Only this stage may
   disable checks, and its criteria list exactly which.
2. **ADRs**, only if the brief's Design doc changes contain ADR text: added in the first
   stage, not a stage of their own.
3. **Characterization tests**, if the sequencing constraints call for them: one stage per
   area to be restructured, in parallel, landing before any stage that changes it. They
   follow `testing.md`; known-wrong behavior they pin gets a comment saying so.

Then the brief's sequencing constraints, then the rest.

### Breaking changes

If the register lists any, read "Breaking changes" in `plans.md` and plan each entry by
its strategy. Expand–contract: an **expand** stage, **migrate** stages (often parallel,
per area), a **contract** stage blocked by all migrations. Big-bang: one stage changes
the interface and every consumer. Each stage's `## Breaking changes` names the entry and
phase.

### Design doc changes

Read the opening of `design-doc.md`. Assign each item of the brief's Design doc changes
to the stage that makes it true, in its `## Design doc` section; a design built up over
several stages is documented stage by stage.

### Single stage or several

One stage when it fits one reviewable PR in one area. Several when it exceeds what a
reviewer absorbs in one sitting (roughly 400 changed lines of non-generated code),
spans independently buildable subsystems, has parallelizable parts, or has a risky step
(migration, public API change) that should land alone. One stage is exactly one PR.

### Dependencies and parallelism

Read "Plan and stages" in `plans.md`. Stages branch from the default branch once their
blockers merged (no stacking), so keep the graph acyclic and shallow.

Parallel stages must touch **disjoint files**, checked against the code, or interact only
through an interface fixed before either starts; for a shared interface, add a small
first stage that defines it with stubs. The design doc is a shared file too: give
parallel stages different sections and say so.

## 5. Write the stage files

Fill the plan and stage templates in `templates/plan.md`. Each stage carries what it
needs from the brief (target interfaces; from a bug brief, the triage test, reproducer
and instance probe verbatim) so its agent needn't read the whole brief. Acceptance
criteria are observable outcomes ("`GET /items` returns 429 after 100 requests per minute
from one IP"), not activities.

Read `testing.md` and "The scale" in `levels.md`, then fill each Test plan from the
brief's "Rules to protect": every rule assigned to a stage, with its inputs, the tests to
extend, and a variant check. When different stages fix a rule's inputs, the first writes
the parametrized test over all of them, marking the unfixed ones expected-failure with a
reason naming the rule; later stages remove their marks, and the last has "no
expected-failure marks remain for rule R" as a criterion. That first stage also
introduces the rule's one place and any completeness test, so later stages route through
it.

Code comments and marks never mention plan slugs or stage numbers.

## 6. Confirm before writing

- **Interactive**: show stage titles, one-line summaries, the dependency graph, what runs
  in parallel and which stage updates which part of the design doc; wait for approval.
- **Autonomous**: write it; the user can still amend it before implementation.

## 7. Write the files

Status files last, so nobody claims a half-written plan:

1. `<state>/plans/<plan>/plan.md`.
2. Per stage: `stages/<NN>/stage.md` and an empty `stages/<NN>/inbox/`.
3. After step 8: each stage's `status`, `ready` if `Blocked by` is `none`, else
   `blocked`, written atomically ("Status" in `stages.md`).

## 8. Verify and report

Check what you wrote:

- every `Blocked by` has a matching `Blocks`; no cycles;
- `plan.md`'s table matches the stages' dependencies;
- every register entry is covered, phases in order;
- every rule to protect and every design doc change is assigned to a stage;
- parallel stages don't share files, or say how they do.

Fix anything off, write the status files (7.3), and set the brief to `Status: planned`.
Report the `ready` stages and how to start them: `/gh-implement <plan>/<NN>` after
`/clear`, or headless, one build session and then its review session per stage:

```bash
claude -p "/gh-implement <plan>"
```

```bash
claude -p "/gh-implement <plan>/<NN> --resume-at review"
```
