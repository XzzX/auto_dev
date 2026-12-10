# gh-implement step 9: the two reviews

Also used by gh-land to rerun the test review after a substantial test change. Work from
these files and the checkpoint entry, not from memory.

You share the blind spots of the code you wrote, so two separate subagents review it, in
parallel. Prepare their inputs in **two separate** `mktemp -d` directories, so neither
sees the other's files, and regenerate them before every round:

```bash
# code review
git -C <worktree> diff origin/<default-branch>...HEAD > <code-review-dir>/change.diff
git -C <worktree> log --oneline origin/<default-branch>..HEAD > <code-review-dir>/commits.txt
# test review: changed test files only
git -C <worktree> diff --name-only origin/<default-branch>...HEAD     # pick the test paths
git -C <worktree> diff origin/<default-branch>...HEAD -- <test files> > <test-review-dir>/tests.diff
```

Give each reviewer absolute paths only; never paste a brief, stage file or diff into its
prompt, and never explain your intent.

| Review | Agent (else general-purpose, told the same) | Paths |
|---|---|---|
| Code | `gh-code-reviewer` | `<gh-workflow>/review-brief.md`, stage file, brief, `change.diff`, `commits.txt`, worktree |
| Patch-blind test | `gh-test-reviewer` | `<gh-workflow>/test-review-brief.md`, stage file, brief, `tests.diff`, worktree |

A general-purpose stand-in is told to read the brief and follow it, run no commands and
change nothing; the test reviewer also not to look at git history or the source diff.
Never describe the fix to the test reviewer: not knowing the patch is its point. If no
subagent can start, review yourself strictly by the brief, and say the test review
wasn't independent.

## Handling findings

| Finding | Action |
|---|---|
| Security vulnerability | Stop; "Security-sensitive findings". Never in the PR |
| Bug, unmet criterion, plan violation, missing test | Fix |
| Test doesn't protect the rule (wrong level, missing inputs, mirrors the patch) | Fix |
| Valid improvement within scope | Fix |
| Valid but out of scope | `followups.md` |
| You disagree | Keep the code; record why |

Read only the code each finding points at. After fixing, rerun tests and push-stage
checks (step 8, without the checkpoint), then rerun the reviews that had findings. After
**three rounds** with must-fix findings left, the problem is likely in the design: ask.

Append a `review` entry to `notes.md`: rounds per review, fixes, the test reviewer's
verdict on which rules are protected, follow-ups, disagreements and why.
