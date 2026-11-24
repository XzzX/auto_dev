---
name: gh-plan
description: Turn an approved brief (from gh-bug, gh-feature or gh-architect) into an implementation plan that parallel agents can execute, posted as GitHub stage issues under a tracking issue with the gh CLI, with explicit dependencies, parallelism, stabilization stages and phased breaking changes. Use whenever the user wants to plan, break down or split work into GitHub issues, create a tracking issue, or prepare work for implementation agents, including when they hand over a brief number.
---

# gh-plan

Produce a plan that an implementation agent with **zero prior context** can execute,
and post it to GitHub. Each issue you create will be read by an agent that has never
seen this conversation, so everything it needs must be in the issue itself.

## Shared files

This skill is one of the gh-* workflow skills. They share one set of files, in a
`gh-workflow` directory next to the `skills` directory: `../../gh-workflow/` relative to
this skill's own directory. If you weren't told where this skill lives, use the first of
these that exists: `.claude/gh-workflow/` in the main checkout's root, then
`~/.claude/gh-workflow/`. Below, `<gh-workflow>` means that directory. If none exists,
stop and report that the workflow is incompletely installed.

Read `<gh-workflow>/conventions.md` first. It defines labels, briefs, breaking changes,
baseline health, the Dependencies section, comment markers, and how to ask questions.
Templates are in `<gh-workflow>/templates.md`.

## 1. Preflight

Run the Tooling checks from the conventions, then make sure the labels exist:

```bash
bash <gh-workflow>/ensure-labels.sh
```

## 2. Load the brief

The normal input is a brief number. Read it, with its comments, using the trust rules
from the conventions:

```bash
gh issue view 9 --json number,title,body,labels,state
gh api --paginate repos/{owner}/{repo}/issues/9/comments \
  --jq '.[] | {author: .user.login, assoc: .author_association, at: .created_at, body}'
```

It must be labeled `brief:approved` and have no open questions. If it's
`brief:proposed`, stop: in interactive mode, offer to go through it with the user so
they can approve it; in autonomous mode, report that it awaits approval.

**The brief's decisions are settled.** Plan within them: the decision, the scope, the
target interfaces, the breaking-change register, and the sequencing constraints. If
investigation shows a decision is unworkable, ask; don't quietly plan something else.
Don't add breaking changes the register doesn't list.

**Without a brief**: if the user describes the work directly, decide whether it needs
one. Trivial, unambiguous work (a dependency bump, a small, clearly specified change)
can be planned directly; gather the goal, scope, and acceptance criteria yourself and
treat them as the brief. Anything else should go through an entry skill first. Suggest
the right one (gh-bug, gh-feature, or gh-architect) and why, and plan without a brief
only if the user insists.

Check whether the brief was already planned (a `gh-workflow:planned` comment). If so,
stop and ask whether to extend the existing plan instead.

## 3. Investigate the codebase

The entry skill investigated what to build; you need to know where the seams are, to
split it. Read the code the change will touch before writing anything. The plan must name real
files, modules, functions, and tests. "Update the API layer" is not actionable;
"add a `RateLimiter` middleware in `src/http/middleware/` and register it in
`src/http/app.ts`" is. Note existing patterns the implementation should follow, and
how the project runs its tests and checks.

For a large or unfamiliar codebase, delegate broad searches to the Explore subagent
(several in parallel for separate areas), so file dumps don't crowd your context. Read
the key files yourself before deciding the stage boundaries; the plan depends on them.

## 4. Decide the shape

### Mandatory first stages

Some stages come first whatever the work, because later stages can't be verified
without them:

1. **Get to green**, if the brief's baseline health is red. One stage that makes the
   build, tests, hooks, and CI pass on the default branch: fix what's quick, quarantine
   the rest. Every quarantined check gets its own follow-up issue and a line in the
   tracking issue's Quarantined checks section. This is the only stage allowed to
   disable tests or checks, and its acceptance criteria list exactly which ones.
2. **ADRs**, if the brief has drafts in its Decision records section: add the files
   with status Accepted. Fold this into the first stage rather than making a stage of
   its own.
3. **Characterization tests**, if the brief's sequencing constraints call for them:
   tests that pin current behavior in each area about to be restructured. One stage per
   area, so they can run in parallel. They must land before any stage that changes
   that area. They follow the Test policy too: at the public API, parametrized over the
   inputs that matter, extending existing tests where possible. Their rule is "this
   behavior stays as it is", so known-wrong behavior they pin gets a comment saying so.

Then the brief's own sequencing constraints, then everything else.

### Breaking changes

Plan each register entry according to its strategy. With expand–contract, that's
typically three phases: an **expand** stage that adds the new form alongside the old,
**migrate** stages that move callers (often parallel, one per area), and a **contract**
stage, blocked by all migrations, that removes the old form. Each stage's
`## Breaking changes` section names the register entry and phase, so implementers know
exactly what they may break. Label those stages `type:breaking`.

### Single issue or multi-stage

**Single issue** when the work fits in one reviewable PR, touches one area, and has no
part worth landing separately.

**Multi-stage** when any of these hold:

- it would not fit in one PR a reviewer can absorb in one sitting (as a rough guide,
  more than ~400 changed lines of non-generated code);
- it touches several subsystems that could be built independently;
- parts can genuinely proceed in parallel;
- one step is risky (a migration, a public API change) and should land on its own.

Each stage is exactly one PR. If a stage would need two PRs, split it.

### Dependencies and parallelism

Two stages may run in parallel only if they touch **disjoint files** or interact solely
through an interface that is fixed before either starts. Check this against your
investigation, not intuition. Parallel stages that both edit the same file produce
merge conflicts that the agents then have to untangle.

When parallel stages share an interface (a type, a schema, an API contract), make a
small first stage that defines only that interface, with stubs. Both parallel stages
then depend on it and build against something that won't move.

Keep the dependency graph acyclic and as shallow as you can. A long chain serializes
the work and defeats the purpose of parallel agents.

### Base branch for dependent stages

For each stage that has blockers, choose its `Base`:

- **Default branch (wait for merge)**: the stage starts only after its blockers have
  merged. Simple and safe. Use this by default.
- **Stacked on #N**: the stage branches from the blocker's PR branch and can start
  before it merges. Faster, but the stacked branch must be rebased whenever the
  blocker changes, and `Closes #N` does not auto-close issues for PRs that don't target
  the default branch. Use only when the user wants throughput over simplicity, and
  only for one level of stacking.

## 5. Write the issues

Fill in the stage and tracking templates in `<gh-workflow>/templates.md`. Stage issues need, at minimum:
context, goal, non-goals, acceptance criteria that can be checked by running something
or reading the diff, files likely touched, interfaces provided and consumed, breaking
changes, test plan, risks, and the Dependencies section with `Brief:` filled in. Carry
over the parts of the brief each stage needs (target interfaces, the triage test from
a bug brief); don't make agents reconstruct them.

Write acceptance criteria as observable outcomes ("`GET /items` returns 429 after 100
requests per minute from one IP"), not activities ("implement rate limiting").

Fill each stage's Test plan from the brief's "Rules to protect", following the Test
policy in the conventions. Every rule is assigned to a stage, with its inputs, the
existing tests to extend, and a variant check. When a rule's inputs are fixed by
different stages, the first of them writes the parametrized test over all the inputs,
marking the ones not fixed yet as expected failures that link to the stage fixing them;
each later stage removes its marks. That way the test is designed once, from the rule,
not reinvented per stage. The same stage introduces the one place the rule is enforced
(see "Prevent by construction" in the conventions), and the completeness test if the
rule qualifies for one, so later
stages route their inputs through it instead of fixing each one their own way. Carry a triage test from a bug brief over verbatim.

## 6. Confirm before posting

Posting issues is visible to the whole team and notifies people.

- **Interactive**: show the user the plan (titles, one-line summaries, the dependency
  graph, which stages run in parallel) and wait for approval or edits.
- **Autonomous**: post directly; you were dispatched to do exactly this.

## 7. Post in dependency order

Issue numbers don't exist until issues are created, so create in this order:

1. **Tracking issue** (multi-stage only) with a placeholder body, label `plan:tracking`.
2. **Stage issues in topological order**, blockers first, so every `Blocked by:` line
   can name real numbers. Label `plan:stage`, the brief's `type:*` label, `type:breaking`
   where it applies, and `status:ready` if it has no blockers, otherwise
   `status:blocked`.
3. **Backfill**: edit each stage's `Blocks:` line and the tracking issue body now that
   all numbers are known.

```bash
url=$(gh issue create --title "..." --body-file stage.md --label plan:stage --label status:ready)
num=${url##*/}
gh issue edit "$num" --body-file stage-final.md        # backfill
```

Write bodies to files and use `--body-file`; long bodies passed inline break on quoting.

### Native links (best effort)

Add native relationships so the GitHub UI shows the structure. These endpoints take
the issue's numeric **id**, not its number:

```bash
id=$(gh api repos/{owner}/{repo}/issues/13 --jq .id)
gh api -X POST repos/{owner}/{repo}/issues/10/sub_issues -F sub_issue_id="$id"        # 13 is a sub-issue of tracking #10
blocker=$(gh api repos/{owner}/{repo}/issues/12 --jq .id)
gh api -X POST repos/{owner}/{repo}/issues/13/dependencies/blocked_by -F issue_id="$blocker"  # 13 blocked by 12
```

If either endpoint fails (feature not enabled for the repo), skip it and mention it in
the report. The Dependencies text is the source of truth and is already complete.

## 8. Verify and report

Re-read every created issue (`gh issue view N`) and check that each Dependencies
section is complete and consistent: every `Blocked by` has a matching `Blocks`, every
stage appears in the tracking issue, and every breaking-change register entry is
covered by stages, and every rule in "Rules to protect" is assigned to a stage's Test
plan. Fix anything off.

Then close the loop on the brief. Its job is done once the plan exists, and the stage
issues link back to it:

```bash
gh issue comment 9 --body-file planned.md     # starts with <!-- gh-workflow:planned -->, links the tracking issue
gh issue close 9 --reason completed
```

Report per the conventions, including which stages are `status:ready` to be picked up
now.
