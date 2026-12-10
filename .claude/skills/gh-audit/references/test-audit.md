# Test mode: auditing a test suite

Test mode asks of every test in a scope: **which rule does it protect, and would it fail
if that rule broke?** It produces a verdict per test, the known bugs the suite let
through with the test that should have caught each, and a report the maintainers can
turn into one rework issue. It changes no test.

The criteria are the project's test policy and `<gh-workflow>/testing.md`: "What a good
test does", "Extend before you add", "Test the one place", "When not to add a test"
(E1–E5); read them before classifying. Coverage and mutations are signals; verdicts come
from reading the tests (most tests without a unique line still deserve to be kept).

## 1. Preflight

As code mode's step 1 (slug `tests-<area>-<YYYYMMDD>`), plus:

- **Scope pair**: the test directory and the code it protects (e.g.
  `tests/unit/core/stdlib` ↔ `src/<pkg>/core/stdlib`). Name other tests that run that
  code; they explain coverage but aren't classified.
- **Known bugs in scope**, from the issue history (asked as in code-mode step 2), an
  earlier code audit and `<state>`: the strongest evidence a test audit has.
- **Earlier test audits**: an open issue covering the scope means the output is a
  comment on it, not a new issue.
- **Tools**: which of coverage, pytest-cov and a mutation tool (mutmut, Stryker,
  cargo-mutants) the environment has. None is required; never install without asking.

## 2. Per-test coverage

Which lines each test runs. Run the scope's tests under coverage, one context per test,
in `<run>`'s environment, credentials hidden; the baseline must be green under coverage.
For Python, an rcfile outside the repository:

```ini
[run]
dynamic_context = test_function
source = <package or subpackage>
data_file = <probe-dir>/.coverage
```

```bash
COVERAGE_CORE=ctrace <gh-workflow>/scripts/nocreds \
  <run> -m coverage run --rcfile=<probe-dir>/covrc -m pytest -q -p no:cacheprovider <test-dir>
```

- `COVERAGE_CORE=ctrace` is required from Python 3.14 (the default core loses per-test
  contexts); harmless before.
- `test_function` contexts merge parametrized cases; pytest-cov's `--cov-context=test`
  separates them, if installed.
- Child processes inherit the interpreter's environment, not pytest's `pythonpath`: if
  the package isn't installed, `<run>` must set the path (e.g. `PYTHONPATH=src`), or
  worker-starting tests fail only under coverage.
- Lines run in child processes aren't measured. Don't enable `concurrency =
  multiprocessing` or subprocess patching: it breaks attribution. Report them as
  unmeasured.
- Read the SQLite file, not a JSON report (which can reach gigabytes): tables
  `file(id, path)`, `context(id, context)`, `line_bits(file_id, context_id, numbits)`;
  decode with `coverage.numbits.numbits_to_nums`.
- Lines in the empty context `''` ran outside any test (imports, `def` lines): exclude
  them from tests' lines and statement counts. **Sanity check**: function-body lines
  should almost never be in `''`; if many are, attribution is broken: redo the run.

## 3. Unique-line analysis

A short script over the SQLite file prints: per code file, statements run by some test,
by exactly one, by none; per test, lines in scope and lines no other test runs
("unique"); lines no test runs, grouped by function (via `ast`).

- **Lines no test runs** are the first place to look for bugs: each such function is a
  code-mode candidate (a reproducer) and a `strengthen` verdict for the test that should
  run it.
- **Lines run by one test only** are fragile: note the tests holding many; they must not
  be merged away.
- **No unique line is not a reason to delete**: tests on the same path can assert
  different properties. Only reading (4) and mutations (5) tell.

## 4. Classify every test

Read each test with its unique-line count; give one verdict and one reason:

| Verdict | When |
|---|---|
| keep | protects a stated rule, through the public API, and fails for variants |
| strengthen | the right test, but it misses inputs the rule spans or asserts too little |
| merge | protects the same rule as another test; fold into one parametrized test |
| rewrite | the right rule at the wrong level: a private helper, a pinned type or constant, a mock that assumes the answer |
| move | the rule lives in another file or package |
| delete | another test protects the rule (E1), or it protects nothing (E4) |

Ask of every test, in order:

1. **Name against body**: does the body check what the name says?
2. **The rule**, in one sentence a user would recognize. Group tests by rule before
   giving merge verdicts.
3. **Level**: public API or private names? Is there a public way to observe the same
   thing?
4. **Inputs**: every input the rule spans (implementations, variants, blank and edge
   values), or one?
5. **Assertion**: would a plausible wrong implementation pass? Watch for `try/except`
   swallowing outcomes, assertions about a library rather than the project, and the
   shape of a value instead of its effect.
6. **Side effects**: fixed paths outside a temp directory, real schedulers, `HOME`,
   network? A test that can, say, cancel a user's jobs is a finding of its own.

Then, **for each known bug in scope, name the test that should have caught it and why it
didn't** (missing input, wrong level, weak assertion, no test). This is usually the most
useful output: often one more parameter or assertion would have made it a guard.

For a merge, name the routes the merged test must keep: look-alike tests can guard
different paths (5).

## 5. Mutations

Whether a test notices when the code breaks; coverage only shows a line ran.

**With a configured mutation tool** (and the user's yes), run it on the code scope with
the scope's tests only, and read surviving mutants by function: each cluster is an
unprotected rule.

**Without one, mutate by hand**: one mutation per suspected weak spot from 3 and 4, plus
one **positive control** that breaks a rule you believe is guarded. For each: apply one
small change in the scratch worktree, run the scope's tests with `<run>`, record which
fail, revert (`git checkout -- <src>`); end with a clean worktree. Script it, applying
with an exact-match replace that asserts the old text occurs once. Three to six are
enough.

- **No test fails** where the reading said "weak": confirmed; cite it.
- **Fewer tests fail than look relevant**: they guard different routes; the merged test
  must keep each route as a parameter.
- **The control fails no test**: the rule isn't guarded; that is the finding.

## 6. Report and issues

Write `<state>/audits/<audit>/report.md` from the test-mode report in
`<gh-workflow>/templates/audit.md`, with the evidence in `evidence/`: the rcfile, the
analysis script and output, the full classification table, the mutation script and
output.

The report gives the method (so anyone can rerun it), verdict counts and the per-file
table, the "should have caught" table, the mutation table, and the findings needing a
decision or that are hazards, each with its tests and proposed verdict.

The output is **one issue for the scope, or a comment on an open test-audit issue**,
posted only with the user's approval, interactively, with the checks of
`references/filing.md`. Source bugs found on the way go through code mode (a reproducer
each) before they are mentioned anywhere public.
