# Sync with the default branch and push

Used by gh-implement step 11 and whenever gh-land rebases or pushes a stage's branch.
The lease rule is "Pushing" in `github.md`.

```bash
git -C <worktree> fetch origin
git -C <worktree> rebase origin/<default-branch>
```

If a conflict is in code another stage owns and you aren't sure how the intents
combine, `git rebase --abort` and ask. If the rebase changed anything, rerun the tests
and the push-stage checks (step 8), credentials hidden: the pre-push hook itself runs
with your credentials.

```bash
git -C <worktree> push -u origin gw/<plan>/s<NN>                       # first push
git -C <worktree> push --force-with-lease=gw/<plan>/s<NN>:<sha-from-pushed-file> \
  origin gw/<plan>/s<NN>                                               # after a rebase
git -C <worktree> rev-parse HEAD > <stage-dir>/pushed                  # always
```

If the hook fails, fix and push again. If the lease is rejected, someone else pushed to
your branch: stop and report.
