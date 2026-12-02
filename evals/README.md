# Evals

Replays bugs that were fixed for real against a version of the skills, and scores what
the skill produced against what the fix actually did.

```bash
python3 evals/run_eval.py run evals/cases/t200-tilde-paths            # working tree, 3 runs
python3 evals/run_eval.py run evals/cases/t200-tilde-paths --skills-ref main --label main
python3 evals/run_eval.py report evals/results/t200-tilde-paths       # compare labels
```

## What one run does

For a case with merge commit `M` in a local clone of the project:

1. Writes the reference fix `git diff M^1 M`, split into source and test changes.
2. Creates a fresh bare `origin.git` with `M^1` as `main` and clones it, which is your
   manual setup. The skills are copied into the clone's `.claude/` from this
   repository's working tree or from `--skills-ref`, so the versions can be compared.
3. Runs `claude -p "<prompt.md>"` in the clone, with `answers.md` appended to the
   system prompt so the skill doesn't stop at its round of questions. GitHub tokens are
   removed from the environment. The transcript, cost and turns are kept.
4. Keeps `.gh-workflow/`, the clone's `git status`, its worktrees and origin's branches.

## How it's graded

| Grader | What it checks |
|---|---|
| Deterministic (`checks.json`) | exactly one plan; a brief with `Type: bug` and `Status: proposed`; no stage `status` file; a triage test; checkout clean; scratch worktree removed; nothing pushed. **File recall**: share of the reference fix's code files the plan files mention |
| Fail-to-pass (`fail-to-pass.json`) | A `claude` session puts the triage test, as written, into a checkout of `M^1` and one with the reference source changes, and runs only that file with `test_command`. It should fail before and pass after. Failing after the fix can mean the skill found instances the real fix missed; the notes say which |
| Judge (`judge.json`) | Scores root cause, rule, instances, level, test, actionable and process from 0 to 4 against the reference fix, and proposes up to five changes to `SKILL.md` that this run gives evidence for |

`report.md` puts each label in one row, with means and ranges across runs. Under the
table it lists the judges' proposed skill changes. Changes that several runs propose are
the ones to make.

## Adding a case

Copy `cases/t200-tilde-paths/` and change `merge`, `prompt.md` and `test_command`. Good
cases:

- a merged bug-fix PR whose diff includes a test, so fail-to-pass works;
- a prompt that states the symptom as a user saw it, not the fix;
- for gh-bug's search, fixes that touched several places for the same rule;
- a few where the right answer is "systemic" or "hunt", so the classification is tested.

Optionally add `expected.md` with what a correct triage concludes (rule, instances,
level). The judge reads it next to the reference fix.

## Caveats

- **Permissions.** The skill run and the fail-to-pass grader run project code with
  `--permission-mode bypassPermissions` by default. Change it with `--permission-mode`.
  Only use projects you trust.
- **Skills in `~/.claude/skills`.** User-level copies of the gh-* skills are also loaded
  and can shadow the version under test. Move them aside while evaluating.
- **Cost.** Each run is a full triage session plus two grader sessions (Opus by
  default; `--judge-model sonnet` is cheaper, `--no-llm` skips them). Cap the skill run
  with `--max-budget`.
- **Variance.** One run says little. Compare versions on at least three runs per case.
