# Filing the approved issues (step 8)

Interactive only, only the issues approved in this session. Body: "Issue body" in
`<gh-workflow>/templates/audit.md`; text: "Writing to GitHub" in `<gh-workflow>/github.md`.

## Before writing any body

Rerun the approved groups' reproducers at the latest default branch
(`git -C <scratch-worktree> checkout --detach origin/<default-branch>` after a fetch).
File only what still fails; then use the new SHA for permalinks and say "found at <audit
sha>; still reproduces at <new sha>". If the issue history wasn't read in step 2, ask
now: an unchecked duplicate costs maintainers more than the question. A group partly
matching an open issue references it and leaves those cases out.

## For each issue

1. Write the body to `<state>/audits/<audit>/issues/<g1|id>.md`: the prose by hand into a
   source file with a placeholder per reproducer, and a short script inserting each
   `<id>.py` and its `ok`/`BUG` lines from your rerun, so evidence is never retyped.
   Permalinks at `<sha>`. Several reproducers: each in a `<details><summary>` block
   (`<code>`, not backticks, in a summary). The title goes in a `<…>.title` file without
   a trailing newline (`printf '%s'`).
2. **Check every claim** that isn't reproducer output (`file:line`, "no caller", "no test
   covers this", "the only place", "also affects") by searching or reading at `<sha>`,
   now. Fix or remove what doesn't hold: a guessed claim costs the next reader more than
   a missing one.
3. Check against "Writing to GitHub": no secrets, local paths, usernames, environment
   dumps or vulnerability details. Replace temp directories in output with `<tmp>`, and
   grep the bodies for the home directory and username.
4. Show the user the final titles (a body on request), then file from files, never
   through the shell, with existing labels (`gh label list`) the user chose:

   ```bash
   gh api repos/{owner}/{repo}/issues -F title=@<file>.title -F body=@<file>.md \
     -f 'labels[]=<label>' --jq '.number'
   ```

5. Record the number in the group's `Issue` column of `report.md`.
