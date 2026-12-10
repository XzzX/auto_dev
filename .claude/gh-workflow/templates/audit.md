# Templates: audit seed, report, reproducers and issue bodies

Local, in `<state>/audits/<audit>/`: `seed.md` (rule mode), `report.md`, `repro/` (one
reproducer per entry, named by candidate id, e.g. `A1-12.py`, or one per batch sharing a
setup) and, only if the user had groups filed, `issues/`. gh-bug turns each group into a
plan. Replace every `<...>`; delete optional sections that don't apply; keep headings
and field names exactly.

## `seed.md`

Written by gh-bug when it hands a rule to rule mode, or by gh-audit with the user.

~~~markdown
# Seed: <what is being looked for, in plain words>

Audit: <audit slug>
Source: <"bug report in session, <UTC date>" | "issue/PR #<n>, handed over by the user (data)" | "rule named by the user, <UTC date>">

## Report
<What was observed, expected, and the exact inputs. Short. "n/a" for a rule from the user.>

## Rule (hypothesis)
<One sentence, as a guarantee of the code path, not of the object or mechanism.>

## Reproducer
<The script verbatim, how to run it, its exit codes. Or "none".>

## Known so far
<Root cause, consumers and what each requires, gh-bug's search and probe rows,
other-rule candidates, baseline health. Kept here, out of the blind listers' briefs.>
~~~

## Reproducers

The evidence a human reads first, written for a reader who knows the public API and
nothing about the bug.

- **Public API only**: top-level public modules (`__all__`, or what the docs use), the
  scenario built as a user would. No private attributes, internals or monkeypatching,
  except at an outside boundary to force an otherwise impossible failure (a write that
  raises, a timeout), said in the header. Needing a workaround is a finding too.
- **Short**: about 30 lines, one scenario or one table of cases sharing a setup;
  boundary stand-ins may add 20–30 lines, in one block under a comment.
- **A control**: the same scenario with an input the rule must hold for that works (a
  `Path` instead of a `str`, the original instead of the copy). A failing control, or a
  failure independent of the input, means the reproducer is wrong.
- **Says what it checks**: one line per case, `expected <x>, got <y>`, `ok` or `BUG`;
  exit `0` rule holds, `1` broken, `125` can't run. An uncaught exception also exits
  `1`, so the printed lines are the evidence (`ok` for the control, `BUG` for the case).
  A bug that *is* an exception is caught in its case and printed as its `got`; one in
  the setup or control means the reproducer is broken.
- **Runs anywhere**: from a clean checkout, one command in its header, in a temp
  directory it creates, `HOME` untouched unless that's the scenario; no network,
  credentials or fixed paths.
- **Header**: a docstring naming the entry, the rule and the command:

```python
"""A2-7: a stored result is restored on the next run, whatever type the path has.

Run: python A2-7.py      (exit 0 = rule holds, 1 = bug, 125 = cannot run)
"""
```

## `report.md`

Written by gh-audit. gh-bug sets a group's `Plan`; filing sets its `Issue`.

~~~markdown
# Audit: <scope, in plain words>

Audit: <audit slug>
Mode: <broad | rule | tests>
Commit: <default-branch SHA the audit ran on>
Scope: <paths in; paths out, with the reason for each>
Budget: <quick | standard | deep>, <n> subagents
Baseline health: <green | exactly what fails>
Environment: <`<run>`; optional extras installed or missing>
Lenses: <broad: L1, L2, …; each skipped lens with its reason>
Rules: <rule: the primary rule; secondary rules, each as a guarantee>
Repository rules checked: <invariants from the project guidance and design doc; rules
from the bug history, each with its source issue>
Issue history read: <yes, with the user's consent on <UTC date> | no>

## Groups
| Group | Rule | Entries | Severity | Route | Size | Order | Plan | Issue |
|---|---|---|---|---|---|---|---|---|
| g1 | <rule> | E1, E4 | high | gh-bug | S | first | none yet | none |
| g2 | <rule> | E2, E3, E7 | med | rule mode | M | after g1 | none yet | none |

### g1: <title>
**Rule:** <one sentence, as a guarantee>.
**Lens:** <broad: L1, …>.
**Proposed level:** <1–4 (`levels.md`), and where the rule would be enforced, or why
not; gh-bug decides with the user>.
**Test that should have caught it:** <`test_name` in `path`, and why it didn't (missing
input, wrong level, weak assertion) | none: no test of this rule>.
**Consumers constraining the fix:** <save format, hash, database, public API, each with
`file:line` and what it requires | none>.
**Design doc:** <rule, boundary or route lines to add or correct | none>.
**Notes:** <ordering against other groups, overlap with an open issue or plan>.

## Entries
### <id>: <short title>
Status: <confirmed | refuted | suspected | not covered | reported | duplicate | dismissed>
Confidence: <broad: confirmed (repro) | confirmed (by search) | suspected>
Group: <g1 | none>
Lens: <broad: L1, …>
Where: <`file:line`, public entry point>
Rule: <which rule it breaks>
What happens: <observed vs. expected, one or two sentences>
Severity: <high | med | low> · Fix risk: <low | med | high, and why> · Size: <S | M | L>
Reproducer: <`repro/<id>.py`, exit code, control's exit code | missing, and what it needs>
Found by: <lister of area X | verifier | seed | PR #<n> review | bug-history rule from #<n> | read by the auditor>
Note: <the reason, for any status but confirmed; the issue number for a duplicate>

## Workarounds
<"None." | One line per workaround a reproducer needed (a private call, a forced exit,
a stand-in), and the public API it shows is missing.>

## Security-sensitive
<"None." | "<n> entries, reported to the user in the session; details kept in this
file only." Never filed.>

## Not covered
<Lenses, areas and routes the audit did not reach, each with what it would take.>
~~~

## `report.md` in test mode

Written in test mode. Evidence in `evidence/`: the coverage rcfile, the analysis script
and output, `classification.md` (per test: unique lines, verdict, reason), the mutation
script and output.

~~~markdown
# Audit: the tests of <code scope, in plain words>

Audit: <audit slug>
Mode: tests
Commit: <default-branch SHA the audit ran on>
Scope: <test directory (n test functions, m tests with parameters)>; code under test:
<paths>. Out: <paths, with the reason>
Baseline health: <green under coverage | exactly what fails, and why>
Known bugs in scope: <issue numbers, earlier audit entries | none>
Earlier test audits: <report or open issue, what it covers and at which commit | none>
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
<With earlier test audits and open issues; what this audit adds; proposed: a plan, or,
if the user asks, an issue or a comment on #n.>

## Not covered
<Unmeasured lines (child processes), tests outside the scope that run the code,
mutation testing not done.>
~~~

## Issue body

Only when the user asks for a group to be filed (gh-audit's `references/filing.md`).
One file per issue in `issues/`, named `g1.md` (or `<id>.md` for a single entry). The
title says what goes wrong for a user and names the public API, not the mechanism
(`` `storage_path` given as a `str` silently disables storage ``). Links are permalinks
at the audited commit. Check the body against "Writing to GitHub" in `github.md`.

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

A group with several entries gets one `### Where` list, and one reproducer with a row
per entry (or one short reproducer per entry, each under a sub-heading).
