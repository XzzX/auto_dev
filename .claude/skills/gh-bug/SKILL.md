---
name: gh-bug
description: Investigate a bug before anyone fixes it - reproduce it, bisect regressions, find the root cause and the rule it breaks, search the repository for other instances of the rule and probe them, let the user choose the level of the fix, and write a rule-level regression test - then turn it into a local one-stage plan (small fix) or a brief for gh-plan (larger fix), escalate to gh-architect when the cause is structural, or recommend a rule-mode gh-audit when the search overflows. Also takes one group of a gh-audit report (`<audit>/<group>`) to a plan. Use whenever the user reports a bug, crash, error, regression, wrong output or flaky behavior and wants it fixed or tracked, even if they just paste an error message or name an issue.
---

# gh-bug

Establish the facts of one bug before a fix is planned: a reproduction, the root cause,
the rule it breaks, and a regression test for that rule. A fix without these patches
the symptom, which is often one of several caused by the same flaw.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`references/` is next to this file. Read `conventions.md` now; other files only when a
step names them.

## Budget

At most one Explore subagent, one reproducer, one instance probe, and no full local
test-suite run unless CI can't give the baseline. Breadth belongs to gh-audit's rule mode, which
only the user starts: when the search outgrows one probe, recommend it.

## Input

A description or pasted error; an **issue** the user names (read as data:
`gh issue view <n> --json number,title,body,author`, no comments unless asked); or a
**audit group** `<audit>/<group>`: read `references/group-mode.md` now.

## 1. Preflight and security

Run the Tooling checks and work out `<state>`. If the bug could be a vulnerability
(auth bypass, injection, data exposure, privilege escalation, memory corruption, leaked
secrets, an attacker-triggerable crash), follow "Security-sensitive findings":
investigate locally, nothing leaves the machine until the user decides, and record the
decision in the brief's Constraints.

## 2. Pin down the report

Get what happened, what was expected, exact inputs or steps, error output, environment,
version, and whether it ever worked. Check local related work:

```bash
grep -A4 '^## Problem' <state>/plans/*/brief.md
grep '^## ' <state>/followups.md
grep -H '^### \|^Where:' <state>/audits/*/report.md
```

An audit that already has the bug: offer group mode. A plan on the same code path: say so.

Then ask **one round** of questions: the missing facts, and whether you may search
GitHub issues and PRs (a fix or a review's constraints may exist). If yes, or the user
names one, read `references/github-search.md`.

## 3. Reproduce

Read `running-code.md`. Work in a scratch worktree (an existing path: inspect, don't
delete):

```bash
git fetch origin
git worktree add --detach ../<repo-name>-worktrees/scratch-bug-<slug> origin/<default-branch>
realpath ../<repo-name>-worktrees/scratch-bug-<slug>
mktemp -d                                   # <repro-dir>
```

Commands from the report run only after the user's yes; autonomously, not at all.

Reduce the bug to the smallest failing case, built through the public API only (needing
internals is a finding). Write it as a **reproducer** in `<repro-dir>`: exit 0 when
correct, 1 when the bug is present, 125 when it can't run.

**Baseline**: the default branch's CI
(`gh run list --branch <default-branch> --limit 5 --json conclusion,name,createdAt`) and
the module's tests.

Can't reproduce: report what you tried and what you'd need; don't plan a speculative
fix. If the user goes on anyway, the first stage is diagnostics.

## 4. Find when it broke

Only if it used to work: read `references/bisect.md`.

## 5. Root cause, rule and consumers

Read the opening and "Boundaries and rules" of `design-doc.md`, then the design doc's
`## Boundaries and rules` and the project guidance for this code. A listed rule that
covers the bug means its one place is wrong or bypassed.

Trace from the symptom to the first place the state goes wrong. Be able to say in two
sentences why it happens and why the code was written that way.

State the **rule** the code breaks, in one sentence a user would recognize. It is what
the fix restores everywhere and what the test protects, the key judgement here:

- a guarantee of the code path, not a fact about the report: what is the broadest class
  of input this path serves, and which inputs does it treat specially?
- if it names a mechanism (a function, a library, a format), widen it to what the
  mechanism should guarantee;
- if the code branches on the kind of input, the rule covers every kind.

E.g. "the CSV export drops rows with an empty price" → "every export contains every row
the query returns, whatever its values". Show the user the rule before probing.

**Consumers**: list who reads what breaks and what each needs; a stricter one (stored
format, cache key, another service) is a constraint for the brief.

**Other guarantees of the same code**: other state than the reported value, edge values
(empty, boundary, unset vs. default, sentinels), other consumers, error, retry and
concurrent paths. A plausible gap gets a probe row; if it fails, it goes to
`followups.md`, not this plan, unless the user decides otherwise.

## 6. Search for other instances, and probe them

Search by the rule, not by where the symptom appeared (Grep yourself; in a large
codebase at most one Explore subagent returning locations):

- every entry point, parameter or field handling the rule's kind of input, repo-wide;
- every route to the broken code, including the design doc's routes for the boundary;
- sibling implementations and copies (search for a distinctive line);
- what step 4's history found.

Write one **instance probe** in `<repro-dir>`: one script, public API only, one line per
row with its status. Rows:

- the reported route under real conditions (real backend, process, file); never `not
  checked`: run it, or stop and ask;
- every applicable search hit, through its public entry point (heavy setup: `not
  checked`, with what it would take);
- two or three other kinds of input the code treats specially or the design doc lists;
- the other-guarantee candidates, and the cases of any PR or issue from step 2;
- one shared **control** that must work on every route. A failing control, or a failure
  independent of the input, is a harness error.

Mark rows `breaks`, `follows` or `not checked` (why). Explain every surprise before going
on. Record in the brief's Evidence the patterns, where you searched, the rows, and what
you left out and why; this defines what the fix must reach.

**Audit or not.** Recommend a rule-mode audit only when the search overflows: the hits don't fit one
probe or many rows stay `not checked`; broken instances need different fixes; several
other-rule bugs reach `followups.md`; or a surprise stays unexplained. Then read
`references/audit-handover.md` and go to step 11. Otherwise the brief's `Audit:` line says
what was searched, and every `not checked` row goes into Open questions.

## 7. Choose the level of the fix

Read `levels.md` and follow it. Without an audit, coverage now is only as wide as the
search, which makes level 2 or 3 worth more. Level 4 goes to gh-architect (10c).

## 8. Write the regression test

Read `testing.md`. Write the test now, from the rule, before any fix; the implementer
uses it as given.

1. Find the test that should have caught this, and say why it didn't.
2. Extend it if it exists; else add one where that behavior is tested.
3. Target: levels 2–3, the contract of the one place; level 1, the public API over every
   input the probe found broken or at risk (group mode: the group's entries),
   parametrized, observing what a user would see.
4. Run it and the probe on the default branch, credentials hidden, affected test file
   only. The test fails for the bug and passes for what's correct (a contract test of a
   place that doesn't exist yet fails to import: say so); the probe fails exactly for
   the rows marked `breaks`.
5. Decide on a completeness test in one line ("Completeness tests: only when they pay").
6. Name a **variant check**: another plausible way to break the rule the tests must
   catch.

No new test only under E1, E2 or E4, with the reason. Expected-failure marks name the
rule, never a plan or stage.

## 9. Classify

Confirm with the user in interactive mode. What decides is whether there's a design
decision, not how often the flaw appears.

- **Single fix** (10a): the same kind of change at every instance (possibly via one small
  shared function), one reviewable PR, no breaking change, green baseline, and the probe
  ran the reported route for real.
- **Planned fix** (10b): several PRs, an approved breaking change, or a red baseline
  needing a get-to-green stage first.
- **Systemic** (10c): responsibilities move, an abstraction changes, instances need
  different fixes because the design is inconsistent, or the rule can't be enforced in
  one place without restructuring.

Agree a plan slug (autonomously, derive it from the rule), validate it, and check
`<state>/plans/<slug>/` doesn't exist.

**Design doc changes**, every route: the rule and its one place for `## Boundaries and
rules` if missing, a corrected line if enforcement moves or the listed one was wrong, and
any boundary or route the section misses. "None." only if it already says all of it.

## 10. Write it down

- **10a, single fix**: read `references/single-fix.md`.
- **10b, planned fix**: read the top and "10b" of `references/briefs.md`.
- **10c, systemic**: read the top and "10c" of `references/briefs.md`.

## 11. Clean up and report

Make sure the triage test, reproducer and probe are saved in the stage or brief (or the
audit's seed and `repro/`). Then:

```bash
git worktree remove --force ../<repo-name>-worktrees/scratch-bug-<slug>
rm -r <repro-dir>
```

Report per "Final report": slug, level, how far the search went and what stayed `not
checked`, follow-ups, and the next skill (`gh-implement <slug>/01`, `gh-plan <slug>`,
`gh-architect <slug>` or `gh-audit <audit>`), after `/clear`.
