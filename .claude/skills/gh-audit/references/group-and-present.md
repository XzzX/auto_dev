# Rank, group, present (steps 6 and 7)

`<lenses>` is `references/lenses.md` next to this file; `<hunting>` is
`../../gh-hunt/references/hunting.md` from here.

## Step 6: rank, group and check against what is known

- Rate each confirmed entry: severity, fix risk, size, category ("Severity, fix risk,
  size, confidence" and "Categories" in `<lenses>`). Severity is about the consequence
  for a user, not the look of the code.
- Group by "Grouping" in `<hunting>` (same rule, same place or kind of fix, same
  consumers). A group with only a few instances found but many likely is routed to
  **gh-hunt**; a group whose fix needs a design decision to **gh-architect**; duplicated
  code that doesn't diverge yet to **gh-deepen**; the rest to **gh-bug**.
- Match against the known findings from step 2: an entry already reported in an open
  issue is `duplicate` (note the number, and whether the audit adds a reproducer or a
  new instance worth a comment, which the user decides); one reported in a closed issue
  is a regression and keeps its status, with the old issue linked.
- For each group, find the existing test that should have caught it, and say why it
  didn't: missing input, wrong level, weak assertion, or no test of the rule. Read the
  tests yourself (a search for the entry point and the rule's words); it goes into the
  group's "Test that should have caught it" and into the issue's "Tests to add".
- Order groups by severity, then by how many users the broken rule reaches.

Write `<state>/audits/<audit>/report.md` with the Write tool, from "`report.md`" in
`<gh-workflow>/templates/audit.md`.

## Step 7: present

Present as text: the scope, the lenses and what wasn't covered; a table of groups
(rule, entries, severity, route, size); counts by status; the security-sensitive count
(details only in the session, not in anything that will be posted); the
non-confirmed entries in one line each. Then propose the issues: one issue per group
by default, or one per entry when the entries of a group would be fixed separately,
each with its title.

If several groups (as a rule of thumb, half of them or three or more) had a weak test or
none, say so and propose a test audit of the scope's tests as a next step
(`/gh-audit tests <test-dir>`, see "Test mode" in SKILL.md), with the groups' tests as
its starting list.

Ask: "Which of these should become issues, grouped how, and with which labels? What
should be dismissed?" Apply the answer. A dismissed entry keeps its reason in the
report. A load-bearing reason can become a Deliberate choices entry through gh-deepen's
rejection path, not from here.
