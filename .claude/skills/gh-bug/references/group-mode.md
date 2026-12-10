# Group mode: an audit group as input

Read when gh-bug is given `<audit>/<group>` instead of a bug report. Read "Audits" in
`plans.md` (in `<gh-workflow>`) too.

The facts come from `<state>/audits/<audit>/report.md` and its `repro/`:

- step 2 reads the group (rule, entries, proposed level, consumers, design doc, notes)
  instead of questioning the user;
- step 3 reruns the group's reproducers on the latest default branch and reports any
  that no longer fail;
- step 4 is skipped unless the user wants it;
- step 5 confirms the root cause and the rule; step 6 does no new search: the group's
  entries are the instances, and the probe runs them plus a control;
- steps 7–11 are unchanged; the proposed level is a starting point, not a decision. In
  step 8 the level-1 test covers the group's entries; in step 10a, an instance with a
  different fix gets a note in the report instead of a follow-up entry.

The brief says `Source: audit <audit>/<group>` and `Audit: <audit>/<group>`. When the
plan exists, set the group's `Plan` column to its slug. Note interactions with the
audit's other groups (ordering, a shared helper) in the brief.
