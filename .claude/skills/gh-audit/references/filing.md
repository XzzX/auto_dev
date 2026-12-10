# Filing a group as a GitHub issue (only on request)

Only when the user asks, in an interactive session, and only the groups they name. Never
a security-sensitive entry. Body: "Issue body" in `<gh-workflow>/templates/audit.md`;
text rules: "Writing to GitHub" in `<gh-workflow>/github.md`.

1. **Still broken?** Fetch, check the scratch worktree out at the latest default branch
   (recreate it if needed) and rerun the group's reproducers. File only what still fails;
   permalinks use the new SHA.
2. **Duplicates**: if the issue history wasn't read in step 2, ask to read it now
   (`gh issue list --search '<terms>' --state all`), as data.
3. **Write** `<state>/audits/<audit>/issues/<group>.md`: prose by hand, each reproducer
   and its output inserted by a short script from `repro/` and your rerun, never
   retyped. Title in `<group>.title` (`printf '%s'`, no newline).
4. **Check** every claim that isn't reproducer output (`file:line`, "no caller", "the only
   place") at that SHA, and the text against "Writing to GitHub"; replace temp paths with
   `<tmp>`, grep for the home directory and username.
5. **Show** the user the titles (bodies on request), then file from the files:

   ```bash
   gh api repos/{owner}/{repo}/issues -F title=@<group>.title -F body=@<group>.md \
     --jq '.number'
   ```

   Add `-f 'labels[]=<label>'` only for existing labels the user chose.
6. Record the number in the group's `Issue` column of `report.md`.

A test-mode report is filed the same way, as one issue for the scope, or as a comment on
an open test-audit issue (`gh api repos/{owner}/{repo}/issues/<n>/comments -F
body=@<file>`), if the user asks.
