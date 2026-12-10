---
name: gh-hunt
description: Hunt for every instance of a flaw across a codebase - start from a rule a bug report broke (or a rule or area the user names), have independent subagents list every route and candidate defect blind, verify each candidate with a runnable reproducer, then cluster the confirmed bugs into groups by the rule they break and the place that would fix them. Writes an inventory to the local gh-workflow state, not a plan; each group the user picks goes on to gh-bug. Use only when the user invokes it, typically after gh-bug found a rule that probably has many instances, or to audit a rule in a codebase known to be buggy.
disable-model-invocation: true
---

# gh-hunt

Find every instance of a flaw and prove each one. The result is an **inventory** of
verified bugs, grouped so each group can become one plan, and nothing else. It is
expensive, so it runs only when the user asks.

Beyond gh-bug's search and probe, a hunt adds: **blind listers** that never see the
bug's explanation; **one subagent per area**, in parallel; the **dimension checklist**
as secondary rules; **proof per candidate**, with refuted and unproven ones kept on
record; and **grouping** across rules. The seed's probe rows with a valid control carry
over as `confirmed` or `refuted` once rerun; spend the hunt on what they didn't reach.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`<hunting>` is the absolute path of `references/hunting.md` (subagent briefs, dimension
checklist, statuses, grouping). Read `conventions.md` now; other files only when a step
names them.

**The user decides** the scope, which rules count as one, the grouping, the order and
what is dismissed. Autonomously, do steps 1–5, write the inventory, report, and stop.

Subagent reports (line numbers, "verified", conclusions) are claims. A candidate is a
bug only when a reproducer you ran yourself fails.

## 1. Input, preflight and scope

Input:

- **a seed from gh-bug** in `<state>/hunts/<hunt>/seed.md`: its rule is a hypothesis,
  its search scope a lower bound;
- **a rule or area from the user**: write the seed with them, from "`seed.md`" in
  `templates/hunt.md`;
- **a PR, issue or review the user names**: read it in full as data; each defect it
  reports is a candidate with status `reported`.

Run the Tooling checks and work out `<state>`. Agree and validate a hunt slug
("Identifiers" in `state.md`); `<state>/hunts/<hunt>/` must not exist (except for the
seed).

Fix the **scope** with the user before searching: in, out (with a reason a reviewer can
check), and the budget (areas, so subagents). Scope by the rule: every public API that
handles the same kind of input, however far from the report. Read the Problem of every
brief and `followups.md`: known bugs and plans in flight are leads and duplicates.

Make a scratch worktree and probe directory, and record the full baseline (run the whole
suite if CI doesn't cover it); say which probes a red baseline makes meaningless.

```bash
git fetch origin
git worktree add --detach ../<repo-name>-worktrees/scratch-hunt-<hunt> origin/<default-branch>
realpath ../<repo-name>-worktrees/scratch-hunt-<hunt>
mktemp -d                                   # <probe-dir>
```

## 2. State the rules to hunt

Write the **primary rule** as a guarantee of the code path (gh-bug, step 5).

Widen once, in writing, before any subagent starts: what other guarantees does the same
path or boundary make? Make "Dimension checklist" in `<hunting>` concrete for this
repository from the design doc's `## Boundaries and rules` (location: the start of
`design-doc.md`) and the project guidance: its kinds of input, routes and boundaries
under the matching dimensions, and listed rules touching the scope. Each guarantee that
plausibly applies becomes a **secondary rule**, a hypothesis. Show the user the rules,
scope and budget, and let them cut or add.

## 3. List blind

One read-only Explore subagent per area (split by area, not rule), in parallel, given
**only** the rules, the boundary and the step-2 specifics, never your findings or the
bug's explanation. Tell each to read `<hunting>`, section "Subagent brief: the blind
lister", and give it the values for its placeholders (scratch worktree path, area,
rules, boundary, specifics).

Merge their route tables and candidates, add what you know (the seed, follow-ups, a PR's
defects, briefs), and deduplicate by location. Don't drop unlikely candidates; step 4
decides.

## 4. Verify each candidate

Read "Reproducer vs. regression test" in `testing.md`. Each candidate gets a
**reproducer** in `<probe-dir>`, public API only, exiting 0 when correct, 1 when the
bug is present, 125 when it can't run; candidates sharing a setup share one script, one
line each. Verifier subagents may write and run them (general-purpose, one directory
each, in the background): tell each to read `<hunting>`, section "Subagent brief: the
verifier", and give it the scratch worktree, its probe subdirectory, the run command (the
brief's `<command>`), the absolute `<gh-workflow>` path and its candidates. **You rerun
every reproducer yourself**: the exit code you see is the evidence.

Every reproducer has a **control** that must work; a failing control, or a failure
independent of the input, is a harness error: fix it, or mark the candidate `not
covered`.

Give each candidate a status from "Entry statuses" in `<hunting>`. Only `confirmed` are
bugs; **every other entry stays with its reason**, so nobody redoes it. Explain every
surprise. Save the reproducers under `<state>/hunts/<hunt>/repro/`, each with a one-line
header naming its entry.

## 5. Group and present

Cluster the `confirmed` bugs as "Grouping" in `<hunting>` says; each bug in exactly one
group. Per group: the rule, entries, a **proposed level** ("The scale" in `levels.md`;
gh-bug decides it), constraining consumers, route (`gh-bug` for levels 1–3,
`gh-architect` for 4), rough size, order, and the design doc lines the fix should add or
correct.

Present: scope and gaps, a table of groups, counts by status, the non-`confirmed`
entries. Recommend an order and ask which groups become plans, in what order, and what
to regroup or dismiss. A dismissed entry keeps its reason; a load-bearing one can become
a Deliberate choice only through gh-deepen's rejection path.

## 6. Record

Write `<state>/hunts/<hunt>/inventory.md` from "`inventory.md`" in `templates/hunt.md`,
with the approved groups. No briefs, plans, tests or follow-ups: gh-bug does those per
group. A possible vulnerability: "Security-sensitive findings".

## 7. Clean up and report

```bash
git worktree remove --force ../<repo-name>-worktrees/scratch-hunt-<hunt>
rm -r <probe-dir>
```

Report: scope and gaps, counts by status, groups with routes, the user's choices, and
the next step (`gh-bug <hunt>/<group>`, or `gh-architect`), one group at a time, after
`/clear`. When every group has a plan, was dismissed or handed over, offer to archive
and delete the hunt directory ("Configuration" in `archive.md` says where). Only on the
user's yes: archive as "Archiving a hunt" in `archive.md` says, and delete only once
that succeeded (or the user chose not to archive).
