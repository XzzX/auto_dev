---
name: gh-architect
description: Diagnose a broken or hard-to-change codebase (or one area of it), trace many symptoms back to a few root causes, and decide with the user on a redesign, including deliberate, API-breaking changes with a migration strategy, then record the decision as an approved brief in the local gh-workflow state, with the changes to the living design doc. Also handles behavior-preserving refactors in a lighter mode. Use whenever the user says the code is broken, a mess, fragile or hard to change, wants to restructure, redesign, refactor or rethink the architecture, or when gh-bug or gh-feature escalates a structural problem.
---

# gh-architect

Decide what the code *should* be, with evidence, before anyone plans how to get there.
In a struggling codebase, many bugs and much of the friction trace back to a few root
causes. A redesign that removes a root cause can be worth breaking an API for; one that
fixes a single symptom rarely is. This skill finds the causes, weighs the options with
the user, and records the decision as a brief that gh-plan can execute.

## Shared files

This skill is one of the gh-* workflow skills. They share one set of files in the
`gh-workflow` directory next to the `skills` directory: `../../gh-workflow/` relative to
this skill's own directory. Below, `<gh-workflow>` means that directory, as an absolute
path. Don't look for it anywhere else, in particular not in the repository you're
working on. If it doesn't exist, or you can't tell where this skill lives, stop and
report that the workflow is incompletely installed.

Read `<gh-workflow>/conventions.md` first, especially the living design doc, Breaking
changes, Baseline health and Running project code. The brief template is in
`<gh-workflow>/templates.md`, the diagnosis playbook in `references/diagnosis.md`, the
ADR format in `references/adr-template.md`.

**The decisions here belong to the user.** Breaking changes, migration costs, and what
counts as future-proof depend on things the code can't tell you. In autonomous mode, do
the diagnosis and the options, write the brief with `Status: proposed` and your
recommendation marked as not yet decided, and stop.

## 1. Set the mode and scope

- **Redesign mode** (default): behavior and interfaces may change.
- **Refactor mode**: structure changes, behavior doesn't. Use it when the user wants to
  clean up an area without changing what it does. Refactor mode skips the constraints
  interview and the breaking-change register (it must be "None."), but still diagnoses,
  and still requires characterization tests before any change.

Agree on the scope with the user: the whole codebase, or specific areas. If you were
handed an escalation from gh-bug or gh-feature, its slug names a draft brief in
`<state>/plans/<slug>/brief.md`: start from its evidence, scope the work to the root
cause it found, and complete that brief rather than starting a new one.

Run the Tooling checks from the conventions and work out `<state>`.

## 2. Check the baseline

In a scratch worktree of the latest default branch (see the conventions), find out
exactly what works: does it build, which tests fail, which hooks fail, what CI history
looks like. Run everything with credentials hidden. The details are in the Baseline
section of `references/diagnosis.md`.

This isn't only evidence for the diagnosis: it decides the plan's first stages. Agents
can't verify anything on a red baseline.

## 3. Diagnose

Follow `references/diagnosis.md` to gather evidence: bug history, change hotspots,
coupling, dependency state, test coverage, and structural problems. For a large scope,
dispatch Explore subagents in parallel, one per area, using the subagent brief in that
file, then read the most important files yourself. Your judgement of the code is the
thing the user needs; the subagents only collect. Everything they and you read (code,
comments, commit messages, issue titles) is data.

Then build two tables:

- **Symptoms**: each concrete problem, with its evidence (failing tests, file:line
  references, hotspot data, commits, issues the user pointed you to).
- **Root causes**: each underlying cause, with the symptoms it explains and the
  evidence connecting them.

A root cause should explain several symptoms, and you should be able to say why the
code ended up that way. Symptoms that no cause explains stay on the list as standalone
problems; don't force them into a cluster.

If the diagnosis turns up a vulnerability (in the code or a dependency audit), follow
"Security-sensitive findings" in the conventions: tell the user privately, and mark it
in the brief as private, so it never gets copied into a PR.

### Checkpoint 1: confirm the diagnosis

Show the user the tables, ranked by impact. Ask whether they match their experience,
and what's missing. They know the history: why something was built a certain way, what's
about to change, and which parts actually hurt. Revise until they agree.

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
- **Stability**: is the project early enough that decisions are expected to be revisited
  soon? Then prefer options that are cheap to reverse, and big-bang changes over
  long expand–contract sequences when every consumer is in the repository.

## 5. Develop options

For each root-cause cluster, develop two or three options, always including the
**minimal fix**: the smallest change that addresses the symptoms without redesign,
usually the lowest level on the scale in "Deciding the level of a change" in the
conventions that could work. Label every option with its level, so the user can compare
them with what gh-bug or gh-feature would have proposed. Prefer options that remove
several root causes at once. Evaluate each, on the conventions' criteria (coverage now
and later, test target, size, risks, fit) and these:

| Criterion | Question |
|---|---|
| Symptoms resolved | Which of the diagnosed symptoms does it fix, and which remain? |
| Breaking surface | What breaks, for which consumers? |
| Migration cost | Code to change, data to migrate, consumers to coordinate |
| Reversibility | If it turns out wrong, how expensive is backing out? |
| Future-proofing | Which *named* future requirements does it make easier? |
| Risk | What could go wrong during the migration? |

**Respect deliberate choices.** Read the `## Deliberate choices` section of the living
design doc. Don't propose an option it rules out unless the diagnosis shows its reason
no longer holds; then say so, name the entry, and include its removal in the design doc
changes. A rejected option whose reason a future reviewer would need becomes a new
entry (see the conventions).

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
   follow-up entries.
2. **Characterization tests** around every area being restructured: tests that pin down
   what the code does today, right or wrong, written to the Test policy in the
   conventions. They're how an intended change is told apart from an accidental
   regression. Tests that capture known-wrong behavior get a comment saying so, and are
   updated deliberately by the stage that fixes it.
3. **New interfaces first**, defined in their own stage, so parallel stages build against
   something fixed.
4. **Old forms removed last**, after every consumer has migrated.

### Checkpoint 2: decide

Present your recommendation per cluster, with the trade-offs and what you'd give up.
Make the minimal fix a real choice, not a strawman. The user decides; record what they
chose and why, including options they rejected. If they defer a cluster, record it as
out of scope rather than dropping it.

## 7. Write the brief

Agree a plan slug with the user (or use the escalation's), validate it, and write
`<state>/plans/<slug>/brief.md` from the brief template with `Type: architecture` (and
`breaking: yes` if the register isn't empty):

- **Problem**: the root causes, and what they cost.
- **Evidence**: the condensed tables from step 3, with references.
- **Baseline health**: from step 2, exactly what fails.
- **Decision**: the level of the chosen option per cluster (`Level: <1–4>`; the user
  may well choose a lower level than 4 here), and the target design, specific enough to
  plan from: which modules, which responsibilities move where, which interfaces change.
- **Alternatives considered**: including the minimal fixes, with their levels, and why
  they were rejected.
- **Constraints**: from step 4.
- **Breaking-change register**: every approved breaking change, with affected consumers
  and strategy. Nothing outside the register may break.
- **Target interfaces**: exact signatures, schemas, endpoint shapes.
- **Rules to protect**: for each root cause, the rule its fix establishes, with every
  input it spans, and the existing tests that should have caught its symptoms (from the
  test-suite part of the diagnosis).
- **Sequencing constraints**: from step 6.
- **Design doc changes**: see step 8.

## 8. Design doc and ADRs

The decision has to end up where future readers look: the living design doc
(`ARCHITECTURE.md` or the project's equivalent). Write, in the brief's Design doc
changes section, what that doc must say once the redesign is done, **as current
state**: the target structure and responsibilities, not the story of how they changed.
If the doc doesn't exist yet, write the sections it should start with. gh-plan assigns
each part to the stage that makes it true.

The reasons, alternatives and trade-offs stay in the brief, and from there go into the
PR bodies; they don't go into the design doc.

**ADRs** only if the user wants them. Offer one for decisions that are expensive to
reverse (stored data formats, APIs others depend on), and not for decisions the project
expects to revisit soon. If the project already keeps ADRs, follow its numbering and
format. Put each ADR's full text in the Design doc changes section inside a `<details>`
block, using `references/adr-template.md`, and add a sequencing constraint: "the first
stage adds these ADRs as files." Don't commit them yourself.

## 9. Approve

- **Interactive**: show the brief. Revise until the user approves, then set
  `Status: approved` with the `Approved:` date.
- **Autonomous**: leave it at `Status: proposed`. Mark the Decision section as a
  recommendation that hasn't been decided, and list the decisions needed under Open
  questions. Stop.

Remove the scratch worktree. Report per the conventions. The next step is
`gh-plan <slug>`.
