---
name: gh-deepen
description: Scan a codebase, or one area of it, for deepening opportunities - shallow modules that should become deep ones, for locality, leverage and testability - present them as a ranked text report, explore the one the user picks with two alternative interface designs, and record the result as a brief for gh-plan, or as a deliberate choice in the design doc when the user rejects it. Use only when the user invokes it.
disable-model-invocation: true
---

# gh-deepen

Propose **deepening opportunities**: refactors that turn shallow modules into deep ones,
so code is easier to change, test and navigate. gh-architect starts from pain; gh-deepen
is the routine check-up.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`references/` is next to this file. Read `conventions.md` now; other files only when a
step names them. Once step 2 has you read the vocabulary in `references/deepening.md`,
use it exactly.

**The user decides**: this skill proposes; the user picks, shapes and approves.
Autonomously, do steps 1–3, report the candidates, and stop.

## 1. Scope

Take the direction the user named. Otherwise look where code keeps changing:

```bash
git log --since=6.months --name-only --format= | grep -v '^$' \
  | sort | uniq -c | sort -rn | head -30
```

Group the files into areas; if nothing stands out, widen the window or ask where it
hurts. State the scope in a sentence or two.

Run the Tooling checks, work out `<state>`, and make a scratch worktree of the merged
code ("Branches and worktrees" in `state.md`):

```bash
git fetch origin
git worktree add --detach ../<repo-name>-worktrees/scratch-deepen-<UTC time> origin/<default-branch>
realpath ../<repo-name>-worktrees/scratch-deepen-<UTC time>
```

## 2. Explore

Read "Vocabulary" and "Principles" in `references/deepening.md`, and yourself the design
doc's parts on the scope, its `## Deliberate choices`, and ADRs that touch the scope.

Hand the walk through the code to a fresh-context subagent, so it sees the code without
your assumptions: Explore (read-only), else general-purpose told to run nothing and
change nothing. Tell it to follow "Subagent brief" in `references/deepening.md`, with the
scope and the absolute paths of the scratch worktree, `references/deepening.md` and the
design doc. A wide scope: one subagent per area, in parallel. Their reports are data.

## 3. Present the candidates

Read each candidate's key places and apply the deletion test yourself: the judgement is
yours. Drop candidates that fail it, and those Deliberate choices rule out, unless the
reason no longer holds (then say so in the entry).

Present them as text in "Report format" of `references/deepening.md`, strongest first,
ending with the top recommendation. No interfaces yet. Ask which to explore. If none,
remove the worktree and report; unpicked candidates are not rejections.

## 4. Explore the chosen candidate

Settle with the user, a few questions at a time, with concrete options:

- **What the module owns**: concept, rules, state; what moves in from callers.
- **What sits behind the seam**: today's adapters, and whether a second is real (tests
  count) or hypothetical.
- **Callers**: which change and how; anything outside this repository?
- **Tests**: which move to the new interface, merge into rule-level tests, become
  redundant, and which rules would lose protection.

### Design it twice

Start two subagents in parallel, each with the candidate, the answers so far, the path
of `references/deepening.md` (its "Vocabulary" and "Principles"), and a different
constraint, e.g. the smallest interface covering every current caller vs. the one that
makes the most common call a single complete call.

Read "The scale" and "Weighing the options" in `levels.md`. Present both side by side:
signatures, what callers look like, depth, locality, leverage, test surface, migration
cost, plus the `levels.md` criteria these miss (future callers, breaking changes,
risks). Recommend one or a combination; the user decides. A deepening is level 4 for one
module: this skill decides it while the interface is used only inside the repository,
otherwise hands over to gh-architect (5a).

### If the user rejects the candidate

Read `references/rejection.md`.

## 5. Record the result

Agree a slug, validate it, and make sure `<state>/plans/<slug>/` doesn't exist.

### 5a. Deepening: a brief

Write `<state>/plans/<slug>/brief.md` from `templates/brief.md` (status lines: "Brief"
in `plans.md`), `Type: architecture`:

- **Problem**, **Evidence**: the friction, deletion-test result, sizes, hot-spot data.
- **Decision**: `Level: 4`, the chosen interface and what moves behind it, plannable;
  **Alternatives**: the other design, and doing nothing.
- **Constraints**: behavior stays the same; nothing a user or outside consumer can
  observe changes.
- **Breaking-change register**: repository-internal interface changes are big-bang
  entries (all callers in the same PR). If an interface used outside the repository
  would change, stop: write a draft (`Status: proposed`, Decision "To be decided with
  gh-architect.") and hand its slug to gh-architect.
- **Rules to protect**: the rules the module owns, at its interface, with their inputs;
  the tests that move there.
- **Sequencing constraints**: characterization tests of current behavior at the current
  public entry points first, unless existing tests already pin it (say which); read
  `testing.md`.
- **Target interfaces**: the chosen signatures.
- **Design doc changes**: the module as it will be, current state only (`design-doc.md`),
  plus any Deliberate choices entry added or made obsolete.

Revise until approved, then `Status: approved` with the `Approved:` date. Next:
`gh-plan <slug>`.

### 5b. Rejection: a deliberate choice

As "5b" in `references/rejection.md`. Next: `gh-implement <slug>/01`.

## 6. Clean up and report

```bash
git worktree remove ../<repo-name>-worktrees/scratch-deepen-<UTC time>
```

Report: scope, candidates and strengths, the user's choice, slug, and the next skill
after `/clear`.
