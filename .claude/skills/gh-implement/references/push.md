# Sync with the default branch and push

Read when gh-implement reaches step 11, and whenever gh-land rebases or pushes a stage's
branch. The lease rule is "Pushing" in `github.md`.

Other agents have probably merged things while you worked.

```bash
git -C <worktree> fetch origin
git -C <worktree> rebase origin/<default-branch>
```

Resolve conflicts carefully. If a conflict is in code another stage owns and you aren't
sure how its intent and yours combine, abort the rebase (`git rebase --abort`) and ask.
After a rebase that changed anything, rerun the tests and the push-stage checks, both
with credentials hidden (`running-code.md`). With the pre-commit framework:

```bash
pre-commit run --hook-stage pre-push --from-ref "origin/<default-branch>" --to-ref HEAD
```

With other hook setups, run the commands the pre-push hook runs.

Push, then record what you pushed:

```bash
# first push
git -C <worktree> push -u origin gw/<plan>/s<NN>
# after rebasing an already-pushed branch: lease on the SHA from <stage-dir>/pushed
git -C <worktree> push --force-with-lease=gw/<plan>/s<NN>:<sha-from-pushed-file> origin gw/<plan>/s<NN>
# either way, afterwards
git -C <worktree> rev-parse HEAD > <stage-dir>/pushed
```

The pre-push hook runs with your credentials, which is why its checks ran beforehand
with credentials hidden. If it fails, fix and push again. If the lease is rejected,
someone else pushed to your branch: stop and report.
