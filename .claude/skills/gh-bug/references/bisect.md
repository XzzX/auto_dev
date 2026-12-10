# Find when it broke (gh-bug step 4)

Only if it used to work. With a known-good commit, bisect with the reproducer
(credentials hidden; bisect runs old code, see `running-code.md`). It can take a while:
run it as one background Bash task and wait for it to finish, don't poll.

```bash
cd <scratch-worktree> && git bisect start origin/<default-branch> <last-known-good> \
  && env -u GH_TOKEN -u GITHUB_TOKEN -u GH_ENTERPRISE_TOKEN -u GITHUB_ENTERPRISE_TOKEN \
     GH_CONFIG_DIR="$(mktemp -d)" GIT_TERMINAL_PROMPT=0 \
     git bisect run <repro-dir>/repro.sh ; git bisect reset
```

Exit 125 makes bisect skip unbuildable commits. Without a known-good point,
`git log -L` or `git log -S '<identifier>'` is usually enough. The breaking commit and
its PR show the intent the fix must preserve. Note for step 6:

- **what else the breaking commit changed** (`git show --stat <commit>`): those files
  often got the same bug;
- **earlier fixes of the same code** (`git log --oneline -L :<function>:<file>`): a rule
  fixed before and broken again is usually broken elsewhere too.
