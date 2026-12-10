# gh-land step 8: finish the plan

Read when every stage of the plan is `merged`. Background: "When a plan is done" in
`plans.md`.

1. **Check the design doc.** Compare the brief's `## Design doc changes` with the living
   design doc on `origin/<default-branch>` (`git show
   origin/<default-branch>:ARCHITECTURE.md`, or the project's equivalent). If something
   the brief says the doc must state is missing or contradicted, don't fix it on the
   default branch: report it, and add a follow-up entry.
2. **Collect loose ends.** Every `question` entry in the stages' `notes.md` without a
   later `answer`, every unread inbox message, and every entry in `followups.md` from
   this plan. These go into the report, because deleting the plan deletes the notes.
3. **Archive and delete the plan.**
   - **Interactive**: show the user the loose ends and the list of merged PRs, and say
     where the plan will be archived (the path in `<state>/archive`, or that none is
     set; see "Configuration" in `archive.md`). On their yes, set the brief to
     `Status: done`, archive the plan as in "Archiving a plan" in `archive.md`, and
     only once that succeeded (or the user chose to delete without archiving) delete
     `<state>/plans/<plan>/`.
   - **Autonomous**: set the brief to `Status: done`, but don't archive or delete
     anything. Report that the plan is complete and that `gh-land <plan>` in an
     interactive session will archive and clean it up.

The PRs and the archived brief remain the record; the follow-up entries stay in
`<state>/followups.md` until the user triages them.
