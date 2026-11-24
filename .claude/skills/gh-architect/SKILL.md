---
name: gh-architect
description: Diagnose a broken or hard-to-change codebase (or one area of it), trace many symptoms back to a few root causes, and decide with the user on a redesign, including deliberate, API-breaking changes with a migration strategy, then record the decision as an approved GitHub brief with ADRs via the gh CLI. Also handles behavior-preserving refactors in a lighter mode. Use whenever the user says the code is broken, a mess, fragile or hard to change, wants to restructure, redesign, refactor or rethink the architecture, or when gh-bug or gh-feature escalates a structural problem.
---

# gh-architect

Decide what the code *should* be, with evidence, before anyone plans how to get there.
In a struggling codebase, many bugs and much of the friction trace back to a few root
causes. A redesign that removes a root cause can be worth breaking an API for; one that
fixes a single symptom rarely is. This skill finds the causes, weighs the options with
the user, and records the decision as a brief that gh-plan can execute.

## Shared files

This skill is one of the gh-* workflow skills. They share one set of files, in a
`gh-workflow` directory next to the `skills` directory: `../../gh-workflow/` relative to
this skill's own directory. If you weren't told where this skill lives, use the first of
these that exists: `.claude/gh-workflow/` in the main checkout's root, then
`~/.claude/gh-workflow/`. Below, `<gh-workflow>` means that directory. If none exists,
stop and report that the workflow is incompletely installed.

Read `<gh-workflow>/conventions.md` first, especially Breaking changes and Baseline health.
The brief template is in `<gh-workflow>/templates.md`, the diagnosis playbook in
`references/diagnosis.md`, the ADR format in `references/adr-template.md`.

**The decisions here belong to the user.** Breaking changes, migration costs, and what
counts as future-proof depend on things the code can't tell you. In autonomous mode,
do the diagnosis and the options, post the brief as `brief:proposed` with your
recommendation marked as not yet decided, and stop.

## 1. Set the mode and scope

- **Redesign mode** (default): behavior and interfaces may change.
- **Refactor mode**: structure changes, behavior doesn't. Use it when the user wants
  to clean up an area without changing what it does. Refactor mode skips the
  constraints interview and the breaking-change register (it must be "None."), but
  still diagnoses, and still requires characterization tests before any change.

Agree on the scope with the user: the whole codebase, or specific areas. If you were
handed an escalation from gh-bug or gh-feature, start from its evidence and scope it to
the root cause it found.

Run the Tooling checks and `bash <gh-workflow>/ensure-labels.sh`.

## 2. Check the baseline

In a scratch worktree of the latest default branch (see the conventions), find out
exactly what works: does it build, which tests fail, which hooks fail, what CI history
looks like. The details are in the Baseline section of `references/diagnosis.md`.

This isn't only evidence for the diagnosis: it decides the plan's first stages. Agents
can't verify anything on a red baseline.

## 3. Diagnose

Follow `references/diagnosis.md` to gather evidence: bug history, change hotspots,
coupling, dependency state, test coverage, and structural problems. For a large scope,
dispatch Explore subagents in parallel, one per area, using the subagent brief in that
file, then read the most important files yourself. Your judgement of the code is the
thing the user needs; the subagents only collect.

Then build two tables:

- **Symptoms**: each concrete problem, with its evidence (issue links, failing tests,
  file:line references, hotspot data).
- **Root causes**: each underlying cause, with the symptoms it explains and the
  evidence connecting them.

A root cause should explain several symptoms, and you should be able to say why the
code ended up that way. Symptoms that no cause explains stay on the list as standalone
problems; don't force them into a cluster.

### Checkpoint 1: confirm the diagnosis

Show the user the tables, ranked by impact. Ask whether they match their experience,
and what's missing. They know the history: why something was built a certain way,
what's about to change, and which parts actually hurt. Revise until they agree.

## 4. Establish constraints (redesign mode)

Ask about what the code can't tell you. For each interface a likely redesign would touch:

- **Consumers**: only code in this repository, other internal teams or services, or
  external users and clients?
- **Data**: stored data, schemas, or serialized formats that must survive or migrate?
- **Commitments**: versioning and deprecation promises, SLAs, published docs?
- **Coexistence**: can the old and new forms run side by side for a while?
- **Capacity**: how much change can the team (and its agents) absorb, and by when?
- **Known future requirements**: specific things that are actually coming
  ("multi-tenancy next year", "a second storage backend"). Only these count when
  judging future-proofing.

## 5. Develop options

For each root-cause cluster, develop two or three options, always including the
**minimal fix**: the smallest change that addresses the symptoms without redesign.
Prefer options that remove several root causes at once. Evaluate each:

| Criterion | Question |
|---|---|
| Symptoms resolved | Which of the diagnosed symptoms does it fix, and which remain? |
| Breaking surface | What breaks, for which consumers? |
| Migration cost | Code to change, data to migrate, consumers to coordinate |
| Reversibility | If it turns out wrong, how expensive is backing out? |
| Future-proofing | Which *named* future requirements does it make easier? |
| Risk | What could go wrong during the migration? |

**Guard against speculative design.** "More flexible" and "more future-proof" are only
arguments when tied to a requirement from step 4. Every abstraction layer, plugin point,
or generalization must point at a concrete need. Otherwise it's cost now for a benefit
that may never come, and it's still the code agents will have to work in.

## 6. Choose a migration path

For each breaking change in the leading options, pick a strategy from the conventions
(expand–contract, strangler, versioned, big-bang) that fits the consumers and the
coexistence answer. Then work out the sequencing constraints gh-plan must respect.
These almost always include:

1. **Get to green** if the baseline is red: fix what's quick, quarantine the rest with
   tracking issues.
2. **Characterization tests** around every area being restructured: tests that pin down
   what the code does today, right or wrong, written to the Test policy in the
   conventions. They're how an intended change is told
   apart from an accidental regression. Tests that capture known-wrong behavior get a
   comment saying so, and are updated deliberately by the stage that fixes it.
3. **New interfaces first**, defined in their own stage, so parallel stages build against
   something fixed.
4. **Old forms removed last**, after every consumer has migrated.

### Checkpoint 2: decide

Present your recommendation per cluster, with the trade-offs and what you'd give up.
Make the minimal fix a real choice, not a strawman. The user decides; record what they
chose and why, including options they rejected. If they defer a cluster, record it as
out of scope rather than dropping it.

## 7. Write the brief

Fill in the brief template with `type:architecture` (plus `type:breaking` if the
register isn't empty):

- **Problem**: the root causes, and what they cost.
- **Evidence**: the condensed tables from step 3, with links.
- **Baseline health**: from step 2, exactly what fails.
- **Decision**: the target design per cluster, specific enough to plan from: which
  modules, which responsibilities move where, which interfaces change.
- **Alternatives considered**: including the minimal fixes, and why they were rejected.
- **Constraints**: from step 4.
- **Breaking-change register**: every approved breaking change, with affected consumers
  and strategy. Nothing outside the register may break.
- **Target interfaces**: exact signatures, schemas, endpoint shapes.
- **Rules to protect**: for each root cause, the rule its fix establishes, with every
  input it spans, and the existing tests that should have caught its symptoms (from the
  test-suite part of the diagnosis).
- **Sequencing constraints**: from step 6.
- **Decision records**: see step 8.

## 8. Draft the ADRs

Record each significant decision as an Architecture Decision Record, one per decision,
using `references/adr-template.md`. Check whether the repo already has ADRs
(`docs/adr/`, `docs/decisions/`, `doc/architecture/decisions/`) and follow its numbering
and format. If it has none, ask the user whether to start `docs/adr/`; if they decline,
the brief alone is the record.

Don't commit the ADRs yourself. A red baseline can block any push, and the decision
should land together with the work. Put each ADR's full text in the brief's Decision
records section, inside `<details>` blocks, and add a sequencing constraint: "the first
stage adds these ADRs as files, with status Accepted."

## 9. Approve and post

- **Interactive**: show the brief. Revise until the user approves, then post it with
  `brief:approved`.
- **Autonomous**: post it with `brief:proposed`. Mark the Decision section as a
  recommendation that hasn't been decided, and list the decisions needed under Open
  questions. Stop.

If this came from an escalation, comment on the originating issue with a link to the
brief. Report per the conventions. The next step is `gh-plan <brief-number>`.
