---
name: gh-architect
description: Diagnose a broken or hard-to-change codebase (or one area of it), trace many symptoms back to a few root causes, and decide with the user on a redesign, including deliberate, API-breaking changes with a migration strategy, then record the decision as an approved brief in the local gh-workflow state, with the changes to the living design doc. Also handles behavior-preserving refactors in a lighter mode. Use whenever the user says the code is broken, a mess, fragile or hard to change, wants to restructure, redesign, refactor or rethink the architecture, or when gh-bug or gh-feature escalates a structural problem.
---

# gh-architect

Decide what the code *should* be, with evidence, before anyone plans how to get there.
Many bugs and much friction trace back to a few root causes; a redesign that removes one
can be worth breaking an API for, one that fixes a single symptom rarely is.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`references/` is next to this file. Read `conventions.md` now; other files only when a
step names them.

**The decisions belong to the user**: breaking changes, migration costs and what counts
as future-proof depend on things the code can't tell you. Autonomously, do the diagnosis
and the options, write the brief as `Status: proposed` with your recommendation marked
undecided, and stop.

## 1. Set the mode and scope

- **Redesign mode** (default): behavior and interfaces may change.
- **Refactor mode**: structure changes, behavior doesn't. It skips the constraints
  interview, the register must be "None.", and it still diagnoses and still requires
  characterization tests.

Agree the scope (whole codebase or named areas). An escalation from gh-bug or gh-feature
names a draft brief `<state>/plans/<slug>/brief.md`: start from its evidence, scope to
its root cause, and complete that brief. Run the Tooling checks; work out `<state>`.

## 2. Check the baseline

In a scratch worktree of the latest default branch ("Branches and worktrees" in
`state.md`), credentials hidden, establish exactly what builds, which tests and hooks
fail, and the CI history: section 1 of `references/diagnosis.md`. A red baseline decides
the plan's first stages ("Baseline health" in `plans.md`): agents can't verify anything
on it.

## 3. Diagnose

Gather evidence per sections 2–7 of `references/diagnosis.md`. Unless the scope is
small, send Explore subagents in parallel, one per area, with the brief in its section
8, then read the most important places yourself. Your judgement is what the user needs;
subagents only collect.

Build the two tables of its section 9:

- **Symptoms**: each concrete problem with its evidence.
- **Root causes**: each cause, the symptoms it explains, the evidence linking them, and
  why the code ended up that way.

A root cause should explain several symptoms. Symptoms no cause explains stay
standalone; don't force them into a cluster. A vulnerability: "Security-sensitive
findings", and mark it private in the brief.

### Checkpoint 1: confirm the diagnosis

Show the tables, ranked by impact. Ask whether they match the user's experience and
what's missing (history, what's about to change, what actually hurts). Revise until they
agree.

## 4. Establish constraints (redesign mode)

Ask what the code can't tell you, for each interface a likely redesign touches:

- **Consumers**: only this repository, other internal teams or services, or external
  users?
- **Data**: stored data, schemas or serialized formats that must survive or migrate?
- **Commitments**: versioning and deprecation promises, SLAs, published docs?
- **Coexistence**: can old and new forms run side by side for a while?
- **Capacity**: how much change can the team and its agents absorb, by when?
- **Known future requirements**: specific things actually coming; only these count for
  future-proofing.
- **Stability**: if decisions are expected to be revisited soon, prefer cheap-to-reverse
  options, and big-bang over long expand–contract when every consumer is in the repo.

The answers go into the brief's Constraints.

## 5. Develop options

Read "The scale" and "Weighing the options" in `levels.md`. Per root-cause cluster,
develop two or three options, always including the **minimal fix** (the lowest level
that could work), each labelled with its level. Prefer options that remove several
causes at once. Weigh each on the criteria in `levels.md` and:

| Criterion | Question |
|---|---|
| Symptoms resolved | Which are fixed, which remain? |
| Breaking surface | What breaks, for which consumers? |
| Migration cost | Code to change, data to migrate, consumers to coordinate |
| Reversibility | How expensive is backing out? |
| Future-proofing | Which *named* future requirements does it make easier? |
| Risk | What could go wrong during the migration? |

**Deliberate choices**: read "Deliberate choices" in `design-doc.md` and that section of
the design doc. Don't propose an option one rules out unless its reason no longer holds;
then name the entry and include its removal in the design doc changes. A rejected option
whose reason a future reviewer needs becomes a new entry.

**No speculative design**: every abstraction, plugin point or generalization must point
at a requirement from step 4.

## 6. Choose a migration path

For each breaking change (redesign mode), pick a strategy from "Breaking changes" in
`plans.md` (expand–contract, strangler, versioned, big-bang) that fits the consumers and
coexistence. Then the sequencing constraints for gh-plan, usually:

1. **Get to green** if the baseline is red: fix what's quick, quarantine the rest with
   follow-ups.
2. **Characterization tests** around every restructured area, pinning what the code does
   today, right or wrong (read `testing.md`). Known-wrong behavior gets a comment and is
   changed deliberately by the stage that fixes it.
3. **New interfaces first**, in their own stage.
4. **Old forms removed last**, after every consumer migrated.

### Checkpoint 2: decide

Recommend per cluster, with trade-offs ("Recommending" and "Asking and recording" in
`levels.md`); the minimal fix is a real choice, not a strawman. Record what the user
chose and why, including rejected options. A deferred cluster is recorded as out of
scope, not dropped.

## 7. Write the brief

Agree a slug (or use the escalation's), validate it, and write
`<state>/plans/<slug>/brief.md` from `templates/brief.md` (status lines: "Brief" in
`plans.md`), `Type: architecture`, `breaking: yes` if the register isn't empty:

- **Problem**: the root causes and their cost. **Evidence**: the condensed tables.
- **Baseline health**: exactly what fails.
- **Decision**: per cluster `Level: <1–4>` and a target design specific enough to plan
  from (modules, responsibilities moving, interfaces changing).
- **Alternatives considered**, including the minimal fixes and why they lost.
- **Constraints** (step 4).
- **Breaking-change register**: every approved break, consumers and strategy; nothing
  outside it may break.
- **Target interfaces**: exact signatures, schemas, endpoint shapes.
- **Rules to protect**: per root cause, the rule its fix establishes, every input it
  spans, and the existing tests that should have caught its symptoms.
- **Sequencing constraints** (step 6). **Design doc changes** (step 8).

## 8. Design doc and ADRs

Read the intro and "Sections" of `design-doc.md`. In Design doc changes, write what the
living design doc must say once the redesign is done, **as current state** (target
structure and responsibilities, not the story of the change); if it doesn't exist, the
sections it should start with. Reasons and alternatives stay in the brief and PR bodies.

**ADRs** only if the user wants them, for decisions expensive to reverse; then read
`references/adr-template.md`.

## 9. Approve

- **Interactive**: revise until the user approves; set `Status: approved` with the
  `Approved:` date.
- **Autonomous**: leave `Status: proposed`, mark the Decision as undecided, list the
  needed decisions under Open questions, stop.

Remove the scratch worktree and report. Next: `/clear`, then `gh-plan <slug>`.
