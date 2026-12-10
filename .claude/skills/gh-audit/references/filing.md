# Filing the approved issues (step 8)

Interactive only, and only the issues the user approved in this session. The body
follows "Issue body" in `<gh-workflow>/templates/audit.md`; the text follows "Writing to
GitHub" in `<gh-workflow>/github.md`.

## Before writing any body

Rerun the reproducers of the approved groups at the latest default branch
(`git -C <scratch-worktree> checkout --detach origin/<default-branch>` after a fetch). An
entry that no longer fails is not filed; when all still fail, use the new SHA for the
permalinks and say "found at <audit sha>; still reproduces at <new sha>". If the issue
history wasn't read in step 2, ask now: filing without a duplicate check costs
maintainers more than the question. An approved group whose entries partly match an
open issue references that issue and leaves its cases out.

## For each issue

1. Write the body to `<state>/audits/<audit>/issues/<g1|id>.md` from the template,
   with the reproducer and its output verbatim and permalinks at `<sha>`. Write the
   prose by hand (Write tool) into a source file with a placeholder per reproducer, and
   let a short script insert each `<id>.py` and its `ok`/`BUG` lines from your rerun, so
   the evidence is never retyped. With several reproducers, put each in a
   `<details><summary>` block (inline code in a summary needs `<code>`, not
   backticks). Keep the title in a separate `<…>.title` file without a trailing
   newline (`printf '%s'`): `-F title=@file` keeps the newline in the title.
2. **Check every claim in the body** that isn't the reproducer's own output: each
   `file:line`, "no caller", "no test covers this", "the only place", "also affects".
   Run the search or read the line, now, at `<sha>`. Remove or correct what doesn't
   hold. A guessed claim in an issue costs the next reader more than a missing one.
3. Check the text against "Writing to GitHub" in `github.md` (no secrets, local paths,
   usernames, environment dumps or vulnerability details). Reproducers and their
   output must not contain absolute paths from this machine: replace temporary
   directories in the output with `<tmp>` and grep the bodies for the home directory and
   the username before filing.
4. Show the user the final titles (and a body on request), then file, passing title
   and body from files, never through the shell:

   ```bash
   gh api repos/{owner}/{repo}/issues -F title=@<file>.title -F body=@<file>.md \
     -f 'labels[]=<label>' --jq '.number'
   ```

   Use only labels that exist (`gh label list`) and that the user chose.
5. Record the number in the group's `Issue` column of `report.md`.
