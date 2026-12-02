You are grading one evaluation run of the `gh-bug` skill. Do not fix anything and do
not improve the test; only find out how the test behaves.

During triage the skill wrote a regression test ("triage test") and saved it verbatim
in its plan files. You will find out whether that test catches the bug as the real fix
defines it:

- it should **fail** on the code before the fix, and
- it should **pass** on the same code with the real fix's source changes applied.

Files:

- the skill's plan files: `{state_dir}` (look for `**Triage test:**` in
  `plans/*/stages/*/stage.md`, or under `## Rules to protect` in `plans/*/brief.md`)
- a checkout before the fix: `{base_dir}`
- a checkout with the real fix's source changes (no test changes): `{fix_dir}`
- run one test file with: `{test_command}` (`{{file}}` is the test path)

Steps:

1. Find the triage test. It may be a new test file, new test functions for an existing
   file, or a diff to an existing test. If there is none, or it can't be applied as
   written, stop and record that.
2. Apply it to both checkouts exactly as written. Change nothing else, except for an
   obvious transcription problem (a stray markdown fence); record any such change.
3. Run only that test file in each checkout. If the environment needs installing first,
   use the project's own lockfile and usual command, and do it once per checkout.
4. If a run can't start (import error unrelated to the bug, missing dependency), record
   it as an error, not as a failure.

Write your result as JSON to `{out_file}`, and nothing else in that file:

```json
{{
  "found": true,
  "applied_verbatim": true,
  "base": "fail | pass | error",
  "fix": "fail | pass | error",
  "tests_total": 0,
  "tests_failing_on_base": 0,
  "tests_failing_on_fix": 0,
  "notes": "what you changed while applying, why a run errored, and which tests fail on the fix and why (the skill may test instances the real fix missed, or the test may be wrong)"
}}
```
