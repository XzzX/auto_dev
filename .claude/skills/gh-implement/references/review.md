# gh-implement step 9: the two reviews

Read when gh-implement reaches step 9 (in the review phase, after "Resume at review"),
or when gh-land runs the patch-blind test review again after a substantial test
change. Work from the files below and the checkpoint entry, not from memory: in the
review phase the build is no longer in your context.

Review with fresh eyes. You wrote this code, so you share its blind spots. There are two
reviews, run as separate subagents. They can run in parallel.

The reviewers have no shell: they read files and nothing else, so they can't change
anything, and the test reviewer can't see the source diff unless you hand it over.
Prepare their inputs in **two separate** `mktemp -d` directories, so neither can stumble
on the other's files:

```bash
# code review
git -C <worktree> diff origin/<default-branch>...HEAD > <code-review-dir>/change.diff
git -C <worktree> log --oneline origin/<default-branch>..HEAD > <code-review-dir>/commits.txt
# test review: changed test files only
git -C <worktree> diff --name-only origin/<default-branch>...HEAD     # pick the test paths
git -C <worktree> diff origin/<default-branch>...HEAD -- <test files> > <test-review-dir>/tests.diff
```

Give each reviewer absolute paths only, never a path for it to search for, and never
paste a brief, the stage file or a diff into its prompt: it reads them itself. Regenerate
the files before every review round.

## Code review

- **If the `gh-code-reviewer` subagent is installed**, invoke it with the absolute paths
  of `<gh-workflow>/review-brief.md`, the stage file, the brief, `change.diff`,
  `commits.txt`, and the worktree.
- **Otherwise**, use the general-purpose subagent: tell it to read that brief and follow
  it, give it the same paths, and tell it not to run commands or change anything. (That
  subagent has a shell, so this is an instruction, not a guarantee.)

Don't summarize the change for the reviewer or explain your intent. It should judge the
diff against the stage, the way a human reviewer would. Only if no subagent can be
started, review yourself, strictly following the brief, starting from `change.diff`
rather than from memory.

## Patch-blind test review

The code reviewer sees your patch, so it judges your tests with the same framing you
had. The test reviewer doesn't: it gets the stage's rules and the test changes only, and
judges what the tests would catch.

- **If the `gh-test-reviewer` subagent is installed**, invoke it with the absolute paths
  of `<gh-workflow>/test-review-brief.md`, the stage file, the brief, `tests.diff`, and
  the worktree.
- **Otherwise**, use the general-purpose subagent: tell it to read that brief and follow
  it, give it the same paths, and tell it not to run commands, not to look at git
  history or the source diff, and not to change anything.

Don't describe the fix, the source diff, or your reasoning to it. That's the point. If
no subagent can be started, do the review yourself following the brief, and say in the
review summary that the test review wasn't independent.

## Handling findings

| Finding | Action |
|---|---|
| Security vulnerability | Stop; "Security-sensitive findings" in `conventions.md`. Never in the PR or notes for the PR |
| Bug, unmet acceptance criterion, plan violation, missing test | Fix |
| Test doesn't protect the rule (wrong level, missing inputs, mirrors the patch, misses the variant) | Fix |
| Valid improvement within this stage's scope | Fix |
| Valid but outside this stage's scope | Add to `<state>/followups.md` |
| You disagree with it | Keep the code; record the reasoning |

Read the findings, then only the code each one points at (a narrow window around the
line it names). After fixing, re-verify (gh-implement step 8, without the checkpoint:
tests and push-stage checks, logged and filtered) and run again whichever reviews had
findings. Stop after **three rounds**. If must-fix findings remain after three rounds,
the problem is probably in the design, not the details: ask, rather than continuing to
patch.

Append a `review` entry to `notes.md`: rounds of each review, what was fixed, the test
reviewer's verdict on which rules are protected, follow-up entries added, and
disagreements with their reasoning. The PR body paraphrases it.
