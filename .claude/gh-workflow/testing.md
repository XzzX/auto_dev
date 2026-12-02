# Test policy

Part of the gh-workflow conventions (`conventions.md`, same directory).

Every skill that writes, plans or reviews tests follows this policy. "Write a failing
test, then make it pass" is easy to follow literally: the cheapest failing test mirrors
the patch, so the test count rises while the suite catches no more bugs. Tests are also
the durable record of the project's rules: a design doc goes stale silently, a test for
a rule that stopped being true fails.

## Reproducer vs. regression test

Three artifacts, each with its own job:

- A **reproducer** proves a bug exists: minimal, throwaway, evidence. Never promote one
  into the suite just because it fails.
- An **instance probe** finds how far the bug reaches: a throwaway script that runs
  every entry point the rule applies to and reports which break it. It runs during
  triage and again after the fix. It is evidence too, kept in the stage file, not the
  suite.
- A **regression test** protects a **rule**, so the whole class of bug can't come back.
  It is written from the rule, not from the reproducer or the patch.

## What a good test does

1. **Protects a rule, stated in one sentence** in terms a user would recognize: "every
   export contains every row the query returns", not "`write_csv()` handles `None`". If
   you can't state the rule, you don't know what the test is for.
2. **Tests through the public API**, observing effects users would see (return values,
   files written, errors raised). Test an internal helper only when the rule can't be
   observed from outside, and say why in the test.
3. **Targets the one place the rule is enforced**, if there is one (see "Test the one
   place"); otherwise **covers every input the rule spans**, parametrized, as found by
   the instance search (gh-bug's search by the rule, or a hunt's inventory).
4. **Fails for plausible variants of the bug**, not only for the pre-fix code. Check it:
   break the rule a different way (drop the fix for another input, a different
   off-by-one), confirm the test fails, revert. Where mutation testing is configured
   (e.g. mutmut, Stryker, cargo-mutants), a new test should kill a mutant that no
   existing test kills.
5. **Tests the project's code, not its libraries.**
6. **Prefers invariants and corpora over single examples** where a rule holds over a
   space of inputs (round trips, parsers, serialization): a property-based test (e.g.
   hypothesis, fast-check) or a new case in an existing corpus.
7. **Lives where the rule lives**: in the test file and section for that behavior, not
   in a new section created for one test.
8. **Exercises the real thing** where serious bugs live and unit tests don't look:
   concurrency, processes, the filesystem, the environment, network boundaries, saved
   data from older versions. Use temporary directories, a fake environment, a local
   service or a slow/nightly marker, not mocks that assume the answer.

## Extend before you add

Before writing a new test, find the existing test that should have caught the bug (or
covers the behavior being changed) and say why it didn't: missing input, wrong level,
wrong assertion, or no test at all. If it exists, extend it. **"No new test; extended
`test_x`" is an acceptable outcome, and often the best one.** Report the answer either
way; for bugs it shows where the suite has gaps.

## Test the one place

When a rule is enforced in one place (level 2 or 3 in "Deciding the level of a
change"), the regression test targets that place's **contract** through its own API,
parametrized over the contract's cases: what goes in, what comes out, and the behaviors
that are the project's own (equivalent input forms give the same result, inputs the
rule doesn't cover pass through unchanged, the input isn't mutated). This isn't
tautological even for a thin wrapper: any later change to the rule lands there, and the
test pins it.

Don't commit per-caller tests ("each entry point calls the helper"). They only show a
call was made, miss a new input that never calls it, and must change whenever the
contract does. Instead, run the instance probe before and after the fix; keep a
per-caller test only for an entry point with logic of its own that the contract test
can't see; and rely on review (and a type or lint rule where one exists) for new inputs.

If the rule can't be enforced in one place, say why in the Test plan; per-input tests
are then the only protection.

## Completeness tests: only when they pay

A **completeness test** discovers the inputs a rule applies to from the code
(parameters by name or annotation, config keys, registered backends), compares them with
the inputs the tests cover plus listed exemptions, and fails on anything new. It costs a
second list to keep in sync and coupling to how inputs are exposed, and it gives false
confidence when discovery relies on naming. Add one only if at least one holds:

- inputs of that kind are **added often**;
- a miss is **serious**: a security hole, data loss, or silently wrong results;
- discovery is **reliable and cheap**: typed fields, a schema, or a registry.

Record the decision on the Test plan's Enforcement line either way, e.g. "completeness
test: no; inputs of this kind are rarely added, a miss is visible, and review checks
that new ones go through `normalize()`".

## When not to add a test

Don't add a test when one of these holds, and say which:

- **E1. The rule is already protected**: an existing test covers this rule and these
  inputs, and fails for the bug. (If it misses inputs, extend it.)
- **E2. The rule is enforced by construction**: the type checker, compiler, a schema or
  a lint rule already makes the violation fail the build.
- **E3. No behavior to protect**: typos in docs, comments or log text, pure renames,
  formatting, a config value with no rule attached.
- **E4. Any test would be tautological**: it could only restate the implementation or
  check that a library works as documented. (A contract test of the one place doesn't
  count as tautological.)
- **E5. The cost exceeds the risk**: the only meaningful test would be slow, flaky or
  need mocks that assume the answer, and the rule isn't critical. Needs the strongest
  justification, and a follow-up entry for the missing test layer.

"It's a one-line fix", "it's obviously correct" and "nobody will revert this" are not
reasons: they are about the patch, and rules are broken by new inputs and refactors.
**Bug fixes** qualify only for E1, E2 and E4: a bug that happened proves the rule can be
broken.

An exemption is written, never silent: `No new test: E<n>, <one-sentence reason>` in the
Test plan and the PR body, naming the existing test (E1) or the type, schema or lint
rule (E2). The patch-blind test review checks it; where mutation testing is configured,
it settles E1.

## Independence

A test written by the agent that wrote the fix shares the fix's blind spots. So:

- For bugs, gh-bug writes the regression test during triage, from the rule, before any
  fix exists. The implementer uses it as given and may not narrow it (fewer inputs, an
  internal API instead of a public one) without asking.
- Every implementation gets a **patch-blind test review**: a reviewer that sees the
  stage's rules and the test changes, not the source diff.

## In stage files

Stage files state test requirements as rules ("rule R is protected by the contract of
`place()`", or "at the public API for inputs A, B, C"), not as "tests covering X exist".
The `## Test plan` section (see `templates/plan.md`) names the rules, where each is
enforced (or why it can't be), the tests that protect it, the instance probe and its
results, the existing tests to extend, and any exemption.
