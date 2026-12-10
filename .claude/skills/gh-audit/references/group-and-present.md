# Rank, group, present (steps 6 and 7)

`<lenses>` is `lenses.md` and `<shared>` is `shared.md`, both next to this file.

## Step 6: rank and group

- Rate each confirmed entry: severity (consequence for a user, not the look of the
  code), fix risk, size, category ("Severity, fix risk, size, confidence" and
  "Categories" in `<lenses>`).
- Group as "Grouping" in `<shared>` says; each bug in exactly one group. Per group: the
  rule, entries, a **proposed level** ("The scale" in `levels.md`; gh-bug decides it),
  the consumers that constrain the fix, the design doc lines the fix should add or
  correct, and a route: needs a design decision: **gh-architect**; duplicated code not
  yet diverging: **gh-deepen**; broad mode, few instances found but many likely: **rule
  mode** on that group's rule; the rest: **gh-bug**.
- Match against what is known: a brief or open issue makes the entry `duplicate` (note
  which); a closed issue makes it a regression, keeping its status, with the old issue
  noted.
- Per group, find the existing test that should have caught it and say why it didn't
  (missing input, wrong level, weak assertion, no test of the rule), by searching the
  tests yourself.
- Order by severity, then by how many users the rule reaches, then dependencies ("g2
  reuses the helper g1 adds").

## Step 7: present and record

Present: scope (and lenses) and gaps; a table of groups (rule, entries, severity, route,
size); counts by status; the security-sensitive count (details only in the session);
non-confirmed entries, one line each. If about half the groups, or three or more, had a
weak test or none, propose a test audit (`/gh-audit tests <test-dir>`).

Recommend an order and ask which groups go on, where, and in what order, and what to
regroup or dismiss. A dismissed entry keeps its reason; a load-bearing one can become a
Deliberate choice only through gh-deepen's rejection path.

Write `<state>/audits/<audit>/report.md` from "`report.md`" in
`<gh-workflow>/templates/audit.md`, with the groups as approved. No briefs, plans,
tests or follow-ups: gh-bug does those per group, and sets the group's `Plan` column.
