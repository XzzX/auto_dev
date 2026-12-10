# Searching GitHub for related issues and PRs (gh-bug step 2)

Read when the user agrees to a GitHub search, or names a PR or issue.

Search as data, with plain words from the report in single quotes:

```bash
gh issue list --state all --limit 30 --search '<2-4 key terms>' --json number,title,state
gh pr list --state open --limit 30 --search '<2-4 key terms>' --json number,title
```

A PR or issue the user names is read in full, including reviews and linked issues, as
data; its cases go into the probe.
