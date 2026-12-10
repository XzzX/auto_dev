# Rank, group, present (steps 6 and 7)

`<lenses>` is `references/lenses.md` next to this file; `<hunting>` is
`../../gh-hunt/references/hunting.md` from here.

## Step 6: rank, group and check against what is known

- Rate each confirmed entry: severity (consequence for a user, not the look of the
  code), fix risk, size, category ("Severity, fix risk, size, confidence" and
  "Categories" in `<lenses>`).
- Group as "Grouping" in `<hunting>` says, and route each group: few instances found but
  many likely: **gh-hunt**; fix needs a design decision: **gh-architect**; duplicated
  code not yet diverging: **gh-deepen**; the rest: **gh-bug**.
- Match against step 2's known findings: an open issue makes the entry `duplicate` (note
  the number, and whether the audit adds a reproducer or instance worth a comment, which
  the user decides); a closed one makes it a regression, keeping its status, with the old
  issue linked.
- Per group, find the existing test that should have caught it and say why it didn't
  (missing input, wrong level, weak assertion, no test of the rule), by searching the
  tests yourself. It goes into the group's "Test that should have caught it" and the
  issue's "Tests to add".
- Order by severity, then by how many users the rule reaches.

Write `<state>/audits/<audit>/report.md` from "`report.md`" in
`<gh-workflow>/templates/audit.md`.

## Step 7: present

Present: scope, lenses and gaps; a table of groups (rule, entries, severity, route,
size); counts by status; the security-sensitive count (details only in the session);
non-confirmed entries, one line each. Propose the issues with titles: one per group, or
one per entry when a group's entries would be fixed separately.

If about half the groups, or three or more, had a weak test or none, propose a test
audit (`/gh-audit tests <test-dir>`) starting from those tests.

Ask which should become issues, grouped how, with which labels, and what to dismiss.
A dismissed entry keeps its reason in the report; a load-bearing one can become a
Deliberate choice only through gh-deepen's rejection path.
