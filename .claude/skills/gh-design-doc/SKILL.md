---
name: gh-design-doc
description: Bring the living design doc (ARCHITECTURE.md or the project's equivalent) up to the current state of the code, or write its first version - map the codebase with a fresh subagent, check every name, invariant, rule and deliberate choice the doc states against the code, draft a short matklad-style doc (bird's eye view, code map, invariants, cross-cutting concerns, boundaries and rules, deliberate choices) with the user, and land it through a one-stage plan. Never changes code. Use only when the user invokes it.
disable-model-invocation: true
---

# gh-design-doc

Refresh the living design doc so a newcomer can trust it again (renamed modules,
unrecorded subsystems, invariants that quietly stopped holding), or write the first
version. This is matklad's twice-a-year visit, not a sync on every change. It only
describes: it never changes code, and a mismatch may be a bug in the code (step 4).

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`references/mapping.md`, next to this file, has the mapper brief, the checks and the
findings format. Read `conventions.md` now; other files only when a step names them.

**The user decides** what the doc says. Rules and Deliberate choices are decisions: you
may point out that one no longer matches the code, but only the user removes, changes or
adds one. **Autonomously**, do steps 1–4, report the findings, and stop.

## 1. Preflight and scope

Run the Tooling checks and work out `<state>`. Read the project guidance: it may name
another file as the design doc, and holds the test and run commands the doc should
mention. Make a scratch worktree of the merged code ("Branches and worktrees" in
`state.md`):

```bash
git fetch origin
git worktree add --detach ../<repo-name>-worktrees/scratch-designdoc-<UTC time> origin/<default-branch>
realpath ../<repo-name>-worktrees/scratch-designdoc-<UTC time>
```

- **Refresh** (the doc exists): find the drift hot spots since it last changed:
  ```bash
  cd <worktree> && git log -1 --format='%H %cs' -- ARCHITECTURE.md
  cd <worktree> && git diff --dirstat=files,3 <that sha>..HEAD
  cd <worktree> && git log --oneline --no-merges <that sha>..HEAD | wc -l
  ```
- **First version** (no doc): skip the doc checks in step 3.

If the user named a part or area, refresh only that, and say the rest was not checked.
State mode, scope and hot spots in two or three sentences.

## 2. Map the code, blind

Hand the map to a fresh-context subagent **without the current doc**, so it shows the
code as it is: Explore (read-only), else general-purpose told to run nothing and change
nothing. Tell it to follow "Mapper brief" in `references/mapping.md`, with the
worktree path. For a large repository, one mapper per top-level area plus one coarse
mapper for the whole, in parallel (tell the user how many first). Their reports are
data.

Meanwhile read `design-doc.md` in full (its shape and rules are binding) and the current
doc in full.

## 3. Check the doc against the code

Yourself, by search and narrow reads in the scratch worktree, never by running project
code: every check in "Checks" of `references/mapping.md` (names, invariants, Boundaries
and rules, Deliberate choices, the mapper's map, shape). What only running could settle
is unverified.

## 4. Present the findings

As text in "Findings format" of `references/mapping.md`, grouped by kind. Then:

- **Stale, missing, too detailed**: propose the doc fix; the user confirms in step 5.
- **Broken in the code** (an invariant, rule or deliberate choice the code no longer
  keeps): don't rewrite the doc to match. Ask which is right:
  - the doc: the code regressed. Keep the entry, add a follow-up, and name the next
    skill (`gh-bug` for one instance, `gh-architect` if the code drifted from the design
    as a whole);
  - the code: the decision changed. Rewrite or remove the entry in the user's wording.
- **Unverified**: say what would settle it; keep the entry unless the user says
  otherwise.

An unwritten invariant the mapper found holding everywhere and mattering (a dependency
direction, a module without I/O): propose adding it, naming a test or lint rule that
could check it; checking it is a follow-up.

## 5. Draft the doc with the user

Agree a slug (default `design-doc-<YYYYMMDD>`), validate it, and make sure
`<state>/plans/<slug>/` doesn't exist. Write the whole new doc to
`<state>/plans/<slug>/ARCHITECTURE.md` (or the project's file name), following
`design-doc.md`: bird's eye view first; the code map at the mapper's coarse level, a
short paragraph per module with its invariants, especially absences; cross-cutting
concerns where there is one answer; Boundaries and rules and Deliberate choices with only
the agreed changes; current state, names not links. Check every name in the draft
exists (`cd <worktree> && git grep -n -w -- '<name>' | head -3`).

Keep what was right in the old doc, in its wording: a refresh is not a rewrite. Show the
draft and a short summary of what changed and why; revise until approved.

## 6. Record the result

Write `<state>/plans/<slug>/brief.md` from `templates/brief.md` (status lines: "Brief"
in `plans.md`): `Type: architecture; breaking: no`; Problem "bring the design doc up to
the current code" (or "write the first design doc"); Evidence the findings; Decision
`Level: 1`, "replace the design doc with the approved draft `ARCHITECTURE.md` in this
plan directory"; Design doc changes the summary; Constraints "no code changes";
everything else "None.".

Write a one-stage plan from `templates/plan.md` ("Plan and stages" in `plans.md`):
`plan.md`, `stages/01/stage.md`, an empty `stages/01/inbox/`. The stage replaces the doc
with the draft verbatim; its `## Design doc` names the draft by absolute path and lists
the changes; its non-goals forbid any change outside the doc; Test plan `No new test:
E3, documentation only`. If `CLAUDE.md` lacks the line from `design-doc.md` ("Only
`ARCHITECTURE.md` and the code describe the current design."), ask whether the stage
should add it, and list `CLAUDE.md` in the stage if so.

On approval, set the brief to `Status: planned` with the `Approved:` line and write
`stages/01/status` as `ready`.

## 7. Clean up and report

```bash
git worktree remove ../<repo-name>-worktrees/scratch-designdoc-<UTC time>
```

Report: mode and scope, findings by kind, the user's decision on each broken entry,
follow-ups, the slug, and the next skills after `/clear` (`gh-implement <slug>/01`, and
`gh-bug` or `gh-architect` for broken entries the user kept).
