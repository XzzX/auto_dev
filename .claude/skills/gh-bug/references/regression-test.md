# The regression test (gh-bug step 8)

Read `testing.md` (the Test policy, in `<gh-workflow>`) before writing the test. Write it
now, from the rule, before any fix exists, following the Test policy. The implementer
uses it as given.

1. **Find the test that should have caught this**, and say why it didn't.
2. **Extend it** if it exists; otherwise add one where that behavior is tested.
3. **Target**: at level 2 or 3, the contract of the one place ("Test the one place");
   at level 1, the public API over every input the probe found broken or at risk (in
   group mode, the group's entries), parametrized, observing what a user would see.
4. **Run it and the probe on the default branch**, credentials hidden, only the affected
   test file, showing only the failing part of the output. The test must fail for the
   bug and pass for what's already correct (a contract test of a place that doesn't
   exist yet fails to import; say so). The probe must fail exactly for the instances
   recorded as broken; otherwise the probe or the analysis is wrong.
5. **Completeness test**: decide in one line ("Completeness tests: only when they pay").
6. **Name a variant check**: a plausible different way to break the rule that the
   finished tests must also catch.

No new test only under E1, E2 or E4 ("When not to add a test"), recorded with the
reason. Expected-failure marks and comments name the rule, never a plan or stage.
