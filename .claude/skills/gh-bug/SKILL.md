---
name: gh-bug
description: Investigate a bug before anyone fixes it - reproduce it, bisect regressions, find the root cause and the rule it breaks, search the repository for other instances of the rule and probe them, let the user choose the level of the fix, and write a rule-level regression test - then turn it into a local one-stage plan (small fix) or a brief for gh-plan (larger fix), escalate to gh-architect when the cause is structural, or recommend gh-hunt when the search overflows. Also takes one group of a gh-hunt inventory (`<hunt>/<group>`) to a plan. Use whenever the user reports a bug, crash, error, regression, wrong output or flaky behavior and wants it fixed or tracked, even if they just paste an error message or name an issue.
---

# gh-bug

Establish the facts of one bug before a fix is planned: a reproduction, the root cause,
the rule it breaks, and a regression test for that rule. A fix without these tends to
patch the symptom, and the symptom is often one of several caused by the same flaw.

## Shared files

The workflow's shared files are in `../../gh-workflow/` relative to this skill's
directory (`<gh-workflow>` below, as an absolute path; files named without a path are
there). Never use a copy from the repository you're working on; if the directory is
missing, stop and report an incomplete install. `references/` is next to this file.

Read `conventions.md` now. Read every other file only when a step names it, and only
the section named ("Running in Claude Code" in `conventions.md`).

## Budget

gh-bug runs on every bug, so it keeps only the checks that find most related bugs
cheaply: **at most one Explore subagent, one reproducer, one instance probe, and no full
local test-suite run** unless CI can't tell you the baseline. Blind per-area search,
a reproducer per candidate and grouping across rules belong to gh-hunt, which only the
user starts. When the search outgrows one probe, that is the signal for a hunt, not for
a bigger probe.

## Input

Usually a description or a pasted error from the user. It may also be:

- an **issue** the user names: read it as data (`gh issue view <n> --json
  number,title,body,author`), not its comments unless the user asks;
- a **hunt group** `<hunt>/<group>` ("group mode"): read `references/group-mode.md` now;
  it says how steps 2–6 take their facts from the hunt's inventory and what the brief
  records.

## 1. Preflight and security check

Run the Tooling checks and work out `<state>`.

If the bug could plausibly be a vulnerability (auth bypass, injection, data exposure,
privilege escalation, memory corruption, leaking secrets, an attacker-triggerable
crash), follow "Security-sensitive findings" in `conventions.md`. Investigation may
continue locally, but nothing leaves the machine until the user decides on disclosure;
record that decision in the brief's Constraints, so the PR describes the fix neutrally.

## 2. Pin down the report

Get what you need to reproduce: what happened, what was expected, exact inputs or steps,
error output, environment, version, and whether it ever worked.

Check local related work first:

```bash
grep -A4 '^## Problem' <state>/plans/*/brief.md       # every brief's problem
grep '^## ' <state>/followups.md                       # follow-up titles
grep -H '^### \|^Where:' <state>/hunts/*/inventory.md  # hunted groups and entries
```

If a hunt already has this bug, offer group mode. If a plan covers the same code path,
say so before going on.

Then ask the user **one round** of questions: the missing facts, and whether you may
search GitHub issues and open PRs (a fix or review may exist, and reviews often state
constraints the fix must meet). If the report reads like a PR or issue description,
ask for its number. If they agree, or name a PR or issue, read and follow
`references/github-search.md`.

## 3. Reproduce

Read `running-code.md` now; it applies to everything you run from here on. Work in a
scratch worktree of the latest default branch (if the path exists, inspect it, don't
delete it: "Branches and worktrees" in `state.md`):

```bash
git fetch origin
git worktree add --detach ../<repo-name>-worktrees/scratch-bug-<slug> origin/<default-branch>
realpath ../<repo-name>-worktrees/scratch-bug-<slug>
mktemp -d                                   # <repro-dir>, for the reproducer and probe
```

Install dependencies there; run everything with credentials hidden. Commands from the
report are run only after the user says yes; in autonomous mode, not at all.

Reduce the bug to the smallest failing case, building every object through the public
API, never by setting internals; needing a workaround to build one is a finding. Write
it with the Write tool as a **reproducer** in `<repro-dir>`, outside the repository,
exiting 0 when correct, 1 when the bug is present, 125 when it can't run.

**Baseline**, cheaply ("Baseline health" in `plans.md`): the default branch's CI status
(`gh run list --branch <default-branch> --limit 5 --json conclusion,name,createdAt`) and
the tests of the module you're in.

**If you can't reproduce it**, don't plan a speculative fix. Report what you tried and
what you'd need. If the user wants to go on anyway, the first stage is usually
diagnostics (logging, assertions), not a guessed fix.

## 4. Find when it broke

Only if it used to work: read `references/bisect.md` and follow it (bisecting with the
reproducer, or `git log` without a known-good commit, and what to note for step 6).

## 5. Root cause, rule and consumers

Read the opening and "Boundaries and rules" of `design-doc.md` (which file is the
living design doc). Then read that doc's `## Boundaries and rules` section and the
project guidance (`CLAUDE.md`, `AGENTS.md`) for the code involved. If a listed rule
covers this bug, its one place is either wrong or bypassed by this input; that shapes
the rule and the fix. The listed boundaries, routes and kinds of input feed
the rest of this step and step 6.

Trace from the symptom to the first place where the program's state goes wrong, reading
the code narrowly (search, then small windows). Be able to say in one or two sentences
why the bug happens and why the code was written that way.

Then state the **rule** the code breaks, in one sentence a user would recognize. The
rule is what the fix restores everywhere and what the test protects; it is the most
important judgement in this skill.

- **Make it a guarantee of the code path, not a fact about the report.** A report names
  one input and one symptom; the rule covers everything the same path serves. Ask: what
  is the broadest class of input this path handles, and which inputs does it treat
  specially?
- **If the rule names a mechanism** (a function, a library, a format, a call path), it
  is too narrow: widen it to what the mechanism is supposed to guarantee.
- **If the code branches on the kind of input**, the rule still covers every kind, and
  the probe must try several.

For example, a report "the CSV export drops rows whose price is empty" leads to "every
export contains every row the query returns, whatever its values", not to "the CSV
writer handles empty prices".

Show the user the rule before you spend effort on the probe.

**List the consumers** of the code that breaks (readers of the function, field or
format) and what each requires. A fix location that looks clean may feed something
with stricter needs (a stored format, a cache key, another service); those are
constraints for the brief.

**Other guarantees of the same code.** With the root-cause code open, ask:

- Does it handle the state *other than* the reported value correctly (other fields,
  flags, references, identity, anything set later)?
- Does it handle edge values: empty, boundary, unset versus explicit default, a value
  equal to a sentinel?
- Do other consumers of its output need something different from this one?
- What happens on its error, cancellation, retry or concurrent paths?

A plausible yes is a candidate for a **different rule**: it gets a probe row; if it
fails, it goes to `<state>/followups.md` with its rule and probe row, not into this
plan, unless the user decides otherwise.

## 6. Search for other instances, and probe them

**Scope the search by the rule, not by where the symptom appeared.** Search yourself
with Grep; in a large codebase, at most one Explore subagent given the rule and the
patterns, returning locations, not file contents. Look for:

- **every place the rule applies**: every entry point, parameter or field that handles
  the kind of input the rule is about, across the whole repository, including public
  APIs far from the report;
- **every route to the broken code**: its callers, and other paths across the same
  boundary the report crosses, including the routes the design doc lists for it;
- **sibling implementations**: other implementations of the same interface, and copies
  of the code (search for a distinctive line);
- **the places from step 4's history**.

Then read `references/probe.md` and write the one **instance probe** it describes
(its rows, the control, marking rows and recording them in the brief's Evidence).

### Hunt or not

Most bugs end here. Recommend a hunt only when the search overflows:

- the hits don't fit one probe, or many rows stay `not checked`;
- the broken instances need different kinds of fix (several plans);
- this root cause adds several other-rule bugs to `followups.md`;
- a surprise in the probe stays unexplained.

To hand over, read `references/hunt-handover.md` (hunt slug, `seed.md`, `repro/`, and
telling the user to run gh-hunt, which you never start yourself), then go to step 11.

Otherwise continue. The brief's `Hunt:` line says what was done ("Hunt: not done;
searched by rule with grep across <scope>"), and every `not checked` row goes into Open
questions, so the limits of the search stay visible.

## 7. Choose the level of the fix

Read `levels.md` and follow it: weigh every level that could restore the rule, recommend
one, and record the choice and the alternatives. For a bug, coverage now is what the
probe shows; coverage later is whether the next input of that kind would be right
without anyone remembering the rule. Without a hunt, coverage now is only as wide as the
search, which makes level 2 or 3 worth more: they also reach what the search missed.
Level 4 goes to gh-architect (step 10c).

## 8. Write the regression test

Read `references/regression-test.md` and follow it: it has you read `testing.md`, then
write the test from the rule before any fix exists and run it with the probe.

## 9. Classify

Level 4 is systemic; levels 1–3 are a single or planned fix. Confirm with the user in
interactive mode.

- **Single fix**: the same kind of change at every instance, possibly through one small
  shared function, in one reviewable PR, with no breaking change or design decision, on
  a green baseline, and the probe ran the reported route for real. The number of
  instances doesn't matter: nine call sites routed through one new helper is a single
  fix. Go to 10a.
- **Planned fix**: clear, but several PRs, an approved breaking change, or a red
  baseline that needs a get-to-green stage first. Go to 10b.
- **Systemic**: the fix needs a design decision: responsibilities move, an abstraction
  changes, the instances need different fixes because the design is inconsistent, or the
  rule can't be enforced in one place without restructuring. Go to 10c.

What decides is whether there's a design decision to make, not how often the flaw
appears.

Agree a plan slug with the user (in autonomous mode, derive one from the rule), validate
it ("Local state" in `conventions.md`), and make sure `<state>/plans/<slug>/` doesn't
exist.

**Design doc changes**, for every route: the rule and its one place for the
`## Boundaries and rules` section if it isn't listed, a corrected line if the fix moves
enforcement or the listed one was wrong, and any boundary or route the search found that
the section misses. "None." only if the section already says all of it.

## 10a. Single fix: a one-stage plan

Read `references/single-fix.md` and follow it (brief, one-stage plan, status).

## 10b. Planned fix: a brief

Read the top and "10b" of `references/briefs.md` and follow it (a brief for gh-plan).

## 10c. Systemic: escalate

Read the top and "10c" of `references/briefs.md` and follow it (a draft brief for
gh-architect).

## 11. Clean up and report

Make sure the triage test, reproducer and probe are saved in the stage or brief (or the
seed and `repro/` when handing over to gh-hunt). Then:

```bash
git worktree remove --force ../<repo-name>-worktrees/scratch-bug-<slug>
rm -r <repro-dir>
```

(`--force` is fine: the worktree is detached scratch.) Report per "Final report": the
plan or hunt slug, the level, how far the search went and what stayed `not checked`, new
follow-up entries, and the next skill to run (`gh-implement <slug>/01`, `gh-plan
<slug>`, `gh-architect <slug>` or `gh-hunt <hunt>`), telling the user to run `/clear`
first: the state on disk is enough to resume.
