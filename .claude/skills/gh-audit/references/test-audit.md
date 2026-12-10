# Test mode: auditing a test suite

Test mode asks of every test in a scope: **which rule does it protect, and would it fail
if that rule broke?** It produces a verdict per test with a reason, the list of known
bugs the suite let through with the test that should have caught each, and a report the
maintainers can turn into one rework issue. It changes no test.

The criteria are the project's test policy and `<gh-workflow>/testing.md`: "What a good
test does", "Extend before you add", "Test the one place", "When not to add a test"
(E1–E5). Read them before classifying anything.

Coverage and mutation results are signals; the verdicts come from reading the tests.
In the pilot, 43 of 73 tests covered no line another test didn't, and 49 tests were
kept, most of them among those 43.

## 1. Preflight

As in code mode (SKILL.md step 1): `<state>`, an audit slug (`tests-<area>-<YYYYMMDD>`),
a scratch worktree of the latest default branch, a probe directory, `<run>`. In
addition:

- **Scope pair.** The test directory to audit and the code it is meant to protect
  (e.g. `tests/unit/core/stdlib` ↔ `src/<pkg>/core/stdlib`, plus a module its tests
  mostly exercise). Say which other tests also run that code; they are not classified,
  but they explain coverage.
- **Known bugs in scope.** From the issue history (asked as in step 2 of SKILL.md),
  from an earlier code audit of the scope, and from `<state>`: the bugs whose code lies
  in the scope. They are the strongest evidence a test audit has.
- **Earlier test audits.** Search the open issues for one that covers the scope. If
  there is one, the output is an update to it (a comment), not a new issue.
- **Tools.** Check which of coverage, pytest-cov and a mutation tool (mutmut, Stryker,
  cargo-mutants) the project environment has. Never install one without asking; none of
  them is required (see 2 and 5).

## 2. Per-test coverage

What it gives: which lines each test runs. Run the scope's tests under coverage with
one context per test, in the same environment the reproducers use, with credentials
hidden. The baseline must be green under coverage before anything is read from it.

For Python, coverage's own option needs no plugin. Put an rcfile outside the repository:

```ini
[run]
dynamic_context = test_function
source = <package or subpackage>
data_file = <probe-dir>/.coverage
```

```bash
env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR=$(mktemp -d) COVERAGE_CORE=ctrace \
  <run> -m coverage run --rcfile=<probe-dir>/covrc -m pytest -q -p no:cacheprovider <test-dir>
```

- `COVERAGE_CORE=ctrace`: required from Python 3.14, where the default core records
  each line once and per-test contexts are lost; harmless before.
- `dynamic_context = test_function` gives one context per test *function*:
  parametrized cases share it (129 tests became 73 contexts). pytest-cov's
  `--cov-context=test` separates them, if installed.
- Child processes inherit the interpreter's environment, not pytest's `pythonpath`:
  if the package isn't installed into the environment, `<run>` must set the path (e.g.
  `PYTHONPATH=src`), or tests that start workers fail only under coverage.
- Lines run in child processes are not measured. Don't turn on `concurrency =
  multiprocessing` or subprocess patching to get them: in the pilot that moved test
  lines into the empty context and broke attribution. Say in the report that they are
  unmeasured.
- Read the result as SQLite, not as a JSON report (which can reach gigabytes): tables
  `file(id, path)`, `context(id, context)`, `line_bits(file_id, context_id, numbits)`;
  decode `numbits` with `coverage.numbits.numbits_to_nums`.
- Lines in the empty context `''` ran outside any test (imports, `def` and class
  lines). Exclude them from both the tests' lines and the statement counts, or every
  file looks under-tested. **Sanity check:** lines inside function bodies should almost
  never be in `''`; if many are, attribution is broken and the run must be redone.

## 3. Unique-line analysis

What it gives: where protection is thin, and where nothing protects anything. A short
script over the SQLite file (`analyze.py` in the pilot: about 60 lines) prints:

- per file of the code scope: statements, statements run by some test, by exactly one
  test, by none;
- per test: lines in scope, and lines no other test runs ("unique");
- the lines no test runs, grouped by the function they're in (via `ast`).

How to read it:

- **Lines no test runs** are the first place to look for bugs: in the pilot, four of the
  code audit's findings sat in exactly those functions. Each such function becomes a
  candidate for code mode (a reproducer) and a `strengthen` verdict for the test that
  should run it.
- **Lines run by one test only** are fragile: deleting or narrowing that test removes
  all protection. Note which tests hold many of them; they must not be merged away.
- **A test with no unique line is not a delete candidate on that account.** Tests that
  run the same path and assert different properties look identical to coverage. Only
  reading (4) and mutations (5) separate them.

## 4. Classify every test

Read each test function, with its unique-line count beside it, and give it one verdict
and one reason:

| Verdict | When |
|---|---|
| keep | protects a stated rule, through the public API, and fails for variants |
| strengthen | the right test, but it misses inputs the rule spans or asserts too little |
| merge | protects the same rule as another test; fold into one parametrized test |
| rewrite | the right rule at the wrong level: a private helper, a pinned type or constant, a mock that assumes the answer |
| move | the rule lives in another file or package |
| delete | another test protects the rule (E1), or it protects nothing (E4) |

Questions to ask of every test, in this order:

1. **Name against body.** Does the body check what the name says? (Pilot: a test named
   "the unselected side never executes" put the raising node on the selected side.)
2. **The rule.** Can it be stated in one sentence a user would recognize? If two tests
   state the same rule, list them together: **group tests by the rule they protect**
   before giving merge verdicts.
3. **Level.** Public API, or private names (`_helper`, `obj._attr`)? Is there a public
   way to observe the same thing (a setting instead of a private flag, the constructor
   instead of the translation function)?
4. **Inputs.** Does it cover every input the rule spans (every implementation, variant,
   blank and edge value), or one?
5. **Assertion.** Would a plausible wrong implementation pass? Watch for `try/except`
   that swallows outcomes, assertions about a library rather than the project, and
   assertions about the shape of a value (its type) instead of its effect.
6. **Side effects.** Does it touch the real machine: fixed paths outside a temporary
   directory, real schedulers, `HOME`, network? A test that can cancel a user's jobs is
   a finding of its own, whatever its verdict.

Then, **for each known bug in scope, name the test that should have caught it and why it
didn't**: missing input, wrong level, weak assertion, or no test. This table is usually
the most useful output: in the pilot, seven of eight bugs had a test that one more
parameter or one more assertion would have turned into a guard.

For a merge, say which routes the merged test must keep: tests that look like
duplicates can guard different code paths (see 5).

## 5. Mutations

What they give: whether a test notices when the code breaks. Coverage shows a line ran,
not that any assertion depends on it.

**With a mutation tool configured in the project** (and the user's yes to run it), run
it on the code scope with the scope's tests only, and read the surviving mutants by
function: each cluster is an unprotected rule.

**Without one, mutate by hand.** One mutation per suspected weak spot from 3 and 4, plus
one **positive control**: a mutation that breaks a rule you believe is guarded. For
each: apply one small change in the scratch worktree, run the scope's tests with `<run>`,
record which tests fail, revert (`git checkout -- <src>`), and check the worktree is
clean at the end. Script it (apply with an exact-match replace that asserts the old
text occurs once), so a mutation can't silently miss. Each costs one run of the scope's
tests; three to six are enough for a scope.

How to read them:

- **No test fails** where the reading said "weak": confirmed, cite it in the verdict.
- **Fewer tests fail than look relevant**: the tests guard different routes. In the
  pilot, six "the template is unchanged" tests looked like one rule; the control
  mutation failed two of them, because the other routes work on copies. The merged test
  must keep every route as a parameter.
- **The control fails no test**: the rule you thought guarded isn't; that is the
  finding.

## 6. Report and issues

Write `<state>/audits/<audit>/report.md` from the test-mode report in
`<gh-workflow>/templates/audit.md`, and keep the evidence beside it in `evidence/`: the
rcfile, the analysis script and its output, the full classification table, the
mutation script and its output.

What the maintainers get:

- the method, so anyone can rerun it;
- the verdict counts and the per-file table;
- the "should have caught" table;
- the mutation table;
- the findings that need a decision or are hazards, each with the tests and the
  proposed verdict (rewrite the hazard, merge with routes kept, extend over inputs).

The output is **one issue for the scope, or a comment on an open test-audit issue that
covers it**, not one issue per test. File or post only with the user's approval, in an
interactive session, with the same checks as SKILL.md step 8
(`references/filing.md`: claims checked, no local paths, title without a trailing
newline). Source bugs found on the way (code that no test runs and that looks wrong) go
through code mode: a reproducer each, before they are mentioned anywhere public.
