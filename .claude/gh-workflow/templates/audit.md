# Templates: audit report, reproducers and issue bodies

Replace every `<...>`. Delete optional sections that don't apply rather than leaving
them empty. Keep headings and field names exactly as shown: agents parse them.

Local, in `<state>/audits/<audit>/`: `report.md`, `repro/` (one reproducer per entry,
named after the candidate's id (`A1-12.py`, `A3-2.py`), or one per batch of entries
that share a setup) and `issues/` (the issue bodies, one file per issue, kept after filing). An audit produces
a report and, with the user's approval, GitHub issues; never a plan. Each issue goes on
to gh-bug (`gh-bug <issue number>`), a rule with many instances to gh-hunt.

## Reproducers

A reproducer is the evidence a human reads first, so it is written for a reader who
knows the project's public API and nothing about the bug.

- **Public API only.** Import from the package's top-level public modules (its
  `__all__`, or what its docs and README use), and build the scenario the way a user
  would. No private attributes, no internals, no monkeypatching, except at an outside
  boundary to force a failure that can't be produced otherwise (a write that raises, a
  timeout); then say so in the header. If you need a workaround to build the scenario,
  that is a finding too.
- **Short.** About 30 lines; one scenario, or one table of cases sharing a setup.
  Stand-ins at an outside boundary may add 20 or 30 lines; keep them in one block
  under a comment.
- **A control.** The same scenario with an input the rule must hold for and that works
  (a `Path` instead of a `str`, the original instead of the copy, the first save
  instead of the reload). A failing control, or a failure that doesn't depend on the
  input, means the reproducer is wrong, not the code.
- **Says what it checks.** It prints one line per case, `expected <x>, got <y>`, with
  `ok` or `BUG`, and exits `0` when the rule holds, `1` when it is broken, `125` when it
  can't run (missing dependency or service). An uncaught exception also exits `1`, so
  the exit code alone is never the evidence: the printed lines must show `ok` for the
  control and `BUG` for the case. When the bug *is* an exception, catch it inside its
  case and print it as that case's `got`; an exception in the setup or the control
  means the reproducer is broken.
- **Runs anywhere.** From a clean checkout, with one command given in its header,
  inside a temporary directory it creates itself, with `HOME` left alone unless the
  scenario is about `HOME`. No network, no credentials, no fixed paths.
- **Header.** A docstring naming the entry, the rule, and the command:

```python
"""A2-7: a stored result is restored on the next run, whatever type the path has.

Run: python A2-7.py      (exit 0 = rule holds, 1 = bug, 125 = cannot run)
"""
```

## `report.md`

Written by gh-audit. Updated when issues are filed.

~~~markdown
# Audit: <scope, in plain words>

Audit: <audit slug>
Mode: <code | tests>
Commit: <default-branch SHA the audit ran on>
Scope: <paths in; paths out, with the reason for each>
Budget: <quick | standard | deep>, <n> subagents
Baseline health: <green | exactly what fails>
Environment: <`<run>`; optional extras installed or missing>
Lenses: <L1, L2, …; each skipped lens with its reason>
Repository rules checked: <invariants from the project guidance and design doc; rules
from the bug history, each with its source issue>
Issue history read: <yes, with the user's consent on <UTC date> | no>

## Groups
| Group | Rule | Entries | Severity | Route | Size | Issue |
|---|---|---|---|---|---|---|
| g1 | <rule> | E1, E4 | high | gh-bug | S | none yet |
| g2 | <rule> | E2, E3, E7 | med | gh-hunt | M | none yet |

### g1: <title>
**Rule:** <one sentence, as a guarantee>.
**Lens:** <L1, …>.
**Test that should have caught it:** <`test_name` in `path`, and why it didn't (missing
input, wrong level, weak assertion) | none: no test of this rule>.
**Consumers constraining the fix:** <save format, hash, database, public API, each with
`file:line` and what it requires | none>.
**Design doc:** <rule, boundary or route lines to add or correct | none>.
**Notes:** <ordering against other groups, overlap with an open issue or plan>.

## Entries
### <id>: <short title>
Status: <confirmed | refuted | suspected | not covered | dismissed | duplicate>
Confidence: <confirmed (repro) | confirmed (by search) | suspected>
Group: <g1 | none>
Lens: <L1, …>
Where: <`file:line`, public entry point>
Rule: <which rule it breaks>
What happens: <observed vs. expected, one or two sentences>
Severity: <high | med | low> · Fix risk: <low | med | high, and why> · Size: <S | M | L>
Reproducer: <`repro/<id>.py`, exit code, control's exit code | missing, and what it needs>
Found by: <lister of area X | verifier | bug-history rule from #<n> | read by the auditor>
Note: <the reason, for any status but confirmed; the issue number for a duplicate>

## Workarounds
<"None." | One line per workaround a reproducer needed to reach the code through
the public API (a private call, a forced exit, a stand-in), and the public API it
shows is missing.>

## Security-sensitive
<"None." | "<n> entries, reported to the user in the session; details kept in this
file only." Never filed as issues.>

## Not covered
<Lenses, areas and routes the audit did not reach, each with what it would take.>
~~~

## `report.md` in test mode

Written by gh-audit in test mode (`skills/gh-audit/references/test-audit.md`). The
evidence lives beside it in `evidence/`: the coverage rcfile, the analysis script and
its output, `classification.md` (one row per test: test, unique lines, verdict, reason),
the mutation script and its output.

~~~markdown
# Audit: the tests of <code scope, in plain words>

Audit: <audit slug>
Mode: tests
Commit: <default-branch SHA the audit ran on>
Scope: <test directory (n test functions, m tests with parameters)>; code under test:
<paths>. Out: <paths, with the reason>
Baseline health: <green under coverage | exactly what fails, and why>
Known bugs in scope: <issue numbers, earlier audit entries | none>
Open test-audit issues: <#n, what it covers and at which commit | none>
Issue history read: <yes, with the user's consent on <UTC date> | no>

## Method
1. Per-test coverage: <rcfile and command, what is not measured>
2. Unique-line analysis: <script and command>
3. Classification: <the policy read against>
4. Mutations: <tool and command | n hand mutations, script>

## Coverage
| File | Statements | Run by a test | By one test only | By none |
|---|---|---|---|---|

<The functions no test runs, and which known bugs sit there. How many tests cover no
unique line, and why that alone decides nothing.>

## Verdicts
| keep | merge | strengthen | rewrite | delete | move |
|---|---|---|---|---|---|

| File | Tests | k | m | s | r | d | mv |
|---|---|---|---|---|---|---|---|

## The test that should have caught each known bug
| Issue | Test | Why it didn't |
|---|---|---|
| #<n> <short> | <test, or "none"> | <missing input / wrong level / weak assertion / no test> |

## Mutations
| Mutation | Tests failing (of <n>) | Reading |
|---|---|---|
| <M1 what was changed> | <n, and which> | <what it shows> |
| <Mk (control) …> | | |

## Findings
### t1: <title>
**Tests:** <test names>.
**What's wrong:** <what the tests miss or do, with the evidence (coverage, mutation,
reading)>.
**Verdict:** <rewrite / merge keeping routes … / strengthen over …>.

## Overlap
<With open issues and earlier test audits; what this audit adds; proposed: a new issue
or a comment on #n.>

## Not covered
<Unmeasured lines (child processes), tests outside the scope that run the code,
mutation testing not done.>
~~~

## Issue body

One file per issue in `<state>/audits/<audit>/issues/`, named after its group or entry
(`g1.md`, or `<id>.md` for a single entry). The title is short, says what goes wrong
for a user, and names the public API (`` `storage_path` given as a `str` silently disables storage ``), not the
mechanism. Links are permalinks at the audited commit. Check the body against "Writing
to GitHub" in `github.md` before filing.

~~~markdown
Found by an audit of `<scope>` at <short SHA>.

### Where
- <permalink `https://github.com/<owner>/<repo>/blob/<sha>/<path>#L<a>-L<b>`> (<what is there>)
- <one line per place; the public entry point first>

### Evidence
<One sentence on what the reproducer shows.>

```python
<the reproducer, verbatim>
```

Output at <short SHA>:

```
<the reproducer's output, verbatim, trimmed to the lines that matter>
```

### What's wrong, and why it matters
<What a user sees, and what it costs them: wrong result, lost work, wasted compute,
false success. Which other entry points or inputs share the cause, if known.>

### Rule
<One sentence, as a guarantee of the code path, the way a regression test would state
it.>

### Suggested direction
<Where the rule should be enforced (the one place, if there is one), in two or three
sentences. A direction, not a patch. If a decision is needed first, say which, under a
"Decision needed" heading instead.>

### Tests to add
- <the rule-level test: what it parametrizes over, at which public entry point>
- <the existing test that should have caught it, and why it didn't, if there is one>

---
Category: <category> · Severity: <high | med | low> · Fix risk: <low | med | high> · Size: <S | M | L> · Confidence: <confirmed (repro) | confirmed (by search)>
~~~

For a group with several entries, keep one `### Where` list for all of them, and give
one reproducer with one row per entry under `### Evidence`, or one short reproducer per
entry under a sub-heading each.
