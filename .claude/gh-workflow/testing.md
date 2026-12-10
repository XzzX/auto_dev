# Test policy

Every skill that writes, plans or reviews tests follows this. The cheapest failing test
mirrors the patch: the count rises, the suite catches no more bugs. Tests are also the
durable record of the project's rules: a doc goes stale silently, a test fails.

## Reproducer vs. regression test

- A **reproducer** proves a bug exists: minimal, throwaway evidence. Never promote one
  into the suite just because it fails.
- An **instance probe** finds how far it reaches: a throwaway script over every entry
  point the rule applies to, run in triage and after the fix, kept in the stage file.
- A **regression test** protects a **rule**, so the class of bug can't come back. It is
  written from the rule, not from the reproducer or the patch.

## What a good test does

1. **Protects a rule stated in one sentence** a user would recognize: "every export
   contains every row the query returns", not "`write_csv()` handles `None`".
2. **Tests through the public API**, observing what users see (return values, files,
   errors). An internal helper only when the rule can't be observed from outside, with
   the reason in the test.
3. **Targets the one place the rule is enforced** ("Test the one place"); otherwise
   **covers every input the rule spans**, parametrized, as the instance search found.
4. **Fails for plausible variants of the bug**, not only the pre-fix code: break the
   rule another way, confirm it fails, revert. With mutation testing configured, a new
   test kills a mutant no existing test kills.
5. **Tests the project's code, not its libraries.**
6. **Prefers invariants and corpora** where a rule holds over a space of inputs (round
   trips, parsers, serialization): a property-based test or a new corpus case.
7. **Lives where the rule lives**: in that behavior's test file and section.
8. **Exercises the real thing** where serious bugs hide: concurrency, processes,
   filesystem, environment, network boundaries, data from older versions. Use temp
   directories, fake environments, local services or a slow marker, not mocks that
   assume the answer.

## Extend before you add

Find the existing test that should have caught the bug (or covers the behavior) and
say why it didn't: missing input, wrong level, wrong assertion, or none. If it exists,
extend it. **"No new test; extended `test_x`" is often the best outcome.** Report the
answer either way.

## Test the one place

When a rule is enforced in one place (level 2 or 3, `levels.md`), test that place's
**contract** through its own API, parametrized over its cases: what goes in and comes
out, equivalent input forms giving the same result, uncovered inputs passing through
unchanged, the input not mutated. Not tautological even for a thin wrapper: later
changes to the rule land there.

No per-caller tests ("each entry point calls the helper"): they only show a call, miss a
new input that never calls it, and change with the contract. Run the instance probe
before and after instead; keep a per-caller test only for an entry point with logic of
its own; rely on review (and a type or lint rule) for new inputs.

If the rule can't be enforced in one place, say why in the Test plan; per-input tests
are then the only protection.

## Completeness tests: only when they pay

A **completeness test** discovers a rule's inputs from the code (parameters, config
keys, registered backends), compares them with the tested inputs plus exemptions, and
fails on anything new. It costs a second list, couples to how inputs are exposed, and
misleads when discovery relies on naming. Add one only if:

- inputs of that kind are **added often**;
- a miss is **serious**: a security hole, data loss, or silently wrong results;
- discovery is **reliable and cheap**: typed fields, a schema, or a registry.

Record the decision on the Enforcement line either way, e.g. "completeness test: no;
rarely added, a miss is visible, review checks they go through `normalize()`".

## When not to add a test

Only when one of these holds, named:

- **E1. Already protected**: an existing test covers this rule and these inputs and
  fails for the bug (if it misses inputs, extend it).
- **E2. Enforced by construction**: type checker, compiler, schema or lint rule fails
  the build.
- **E3. No behavior to protect**: docs, comment or log typos, pure renames, formatting,
  a config value with no rule.
- **E4. Any test would be tautological**: it could only restate the implementation or a
  library's documented behavior (a one-place contract test doesn't count).
- **E5. Cost exceeds risk**: the only meaningful test would be slow, flaky or need
  answer-assuming mocks, and the rule isn't critical. Strongest justification, plus a
  follow-up for the missing test layer.

"One-line fix", "obviously correct", "nobody will revert this" are about the patch, not
the rule: not reasons. **Bug fixes** qualify only for E1, E2 and E4.

Write it down: `No new test: E<n>, <reason>` in the Test plan and PR body, naming the
test (E1) or the type, schema or lint rule (E2). The test review checks it; mutation
testing, where configured, settles E1.

## Independence

A test by the fix's author shares its blind spots, so:

- gh-bug writes the regression test in triage, from the rule, before any fix. The
  implementer may not narrow it (fewer inputs, internal API) without asking.
- Every implementation gets a **patch-blind test review**: the stage's rules and the
  test changes, not the source diff.

## In stage files

Test requirements are rules ("R is protected by the contract of `place()`", "at the
public API for inputs A, B, C"), not "tests covering X exist". The `## Test plan`
(`templates/plan.md`) names the rules, where each is enforced (or why not), the tests,
the instance probe and results, tests to extend, and any exemption.
