# Extending a plan

Read when the brief is already `planned` or `done`, or its stages already have status
files, and the user wants to change the plan. Read "Amendments" in `plans.md`, and the
inbox message part of `templates/notes.md` (both in `<gh-workflow>`).

Plans change while they're carried out. A change to an existing plan is made only in an
interactive session with the user:

- **New stages** get the next free numbers. Write their stage files and status as in
  steps 5–8, and append an amendment to `plan.md` that adds them to the table.
- **Changed stages** get an amendment at the end of their `stage.md` (see "Amendments"
  in `plans.md`). If a changed stage is `in-progress`, also write an `impact`
  message into its `inbox/`, so its agent sees the change before opening its PR.
- **Changed decisions** go into an amendment of `brief.md` first; then plan from it.

Never edit a stage that is `in-review` or `merged`; add a new stage instead.

Write amendments and messages with the Edit and Write tools.
