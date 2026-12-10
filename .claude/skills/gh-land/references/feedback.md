# gh-land step 2: acting on allowlisted feedback

Read when gh-land step 2 found allowlisted feedback that hasn't been answered yet.
`<gh-implement>` below is the gh-implement skill directory, `../gh-implement/` relative
to this skill's directory.

## The worktree

Work in the stage's worktree (`../<repo-name>-worktrees/<plan>-s<NN>`, absolute path).
If it's gone, recreate it from the pushed branch:

```bash
git fetch origin
git worktree add ../<repo-name>-worktrees/<plan>-s<NN> gw/<plan>/s<NN>     # local branch exists
git worktree add -b gw/<plan>/s<NN> ../<repo-name>-worktrees/<plan>-s<NN> origin/gw/<plan>/s<NN>   # it doesn't
```

Check that the worktree's `HEAD` equals the SHA in `<stage-dir>/pushed`. If not, there
are unpushed local commits or someone else pushed: stop and report.

## Each piece of feedback

- **Agree**: fix it with the same discipline as gh-implement steps 7–8 (without the
  checkpoint): read narrowly, stay in scope,
  tests to the Test policy (`testing.md`) including the variant check, hooks never
  bypassed, project code run with credentials hidden (`running-code.md`). If the fix
  changes tests substantially, run the patch-blind test review again
  (`<gh-implement>/references/review.md`).
- **Out of scope**: add it to `<state>/followups.md`, and say so in the reply.
- **Disagree**: don't change the code; explain why in the reply.
- **Conflicts with the plan or another stage**: ask before changing anything. Only the
  user can amend the plan.
- **Points at a vulnerability**: stop and follow "Security-sensitive findings" in
  `conventions.md`. Don't reply with details on the PR.

## Push, reply, record

Push as in `<gh-implement>/references/push.md` (with the lease on `<stage-dir>/pushed`,
then update it). Then reply to each inline comment so the reviewer can see what
happened. Write the reply with the Write tool to a file in a `mktemp -d` directory,
starting with `<!-- gh-workflow -->`, and check it against "Writing to GitHub" in
`github.md`:

```bash
gh api -X POST repos/{owner}/{repo}/pulls/<pr>/comments/<comment-id>/replies \
  -F body=@<tmpdir>/reply.md
```

For feedback in reviews or conversation comments (no thread to reply to), cover it in
one PR comment posted the same way with `gh pr comment <pr> --body-file`. Leave
resolving threads to the reviewer.

Update the PR body's Review and Deviations sections as gh-implement step 12 describes
(fetch the body to a file, edit only those sections, `gh pr edit <pr> --body-file ...`),
and append a `review` entry to `notes.md`. Watch CI again with
`gh pr checks <pr> --watch --fail-fast`, run as one background Bash task (don't poll);
if a check fails, follow `<gh-implement>/references/ci.md`, with the same three-attempt
limit and the same handling of logs.
