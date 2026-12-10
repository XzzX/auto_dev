# Single fix: a one-stage plan (gh-bug step 10a)

Read "Brief" and "Plan and stages" in `plans.md`, then `templates/brief.md` and
`templates/plan.md` (all in `<gh-workflow>`). Write the files with the Write tool.

Write `<state>/plans/<slug>/brief.md` from the template with `Type: bug`: Problem
(observed vs. expected), Evidence (reproducer, bisect result, search, probe rows, the
`Hunt:` line), the rule, Decision (level, where the rule is enforced), Alternatives
considered (the other levels), `Breaking-change register: None.`, Design doc changes
(step 9), and `Source`.

Then `plan.md` with one stage `01`, an empty `stages/01/inbox/`, and
`stages/01/stage.md` whose Test plan carries steps 6 and 8: the rule and its inputs, the
enforcement, the existing test and why it missed, the triage test, reproducer and probe
verbatim, and the variant check; its `## Design doc` section carries the brief's Design
doc changes. Every broken instance with the same fix is fixed in this stage; any other
gets a follow-up entry (in group mode, a note in the inventory), and the triage test
marks it expected-failure with a reason naming the rule.

- **Interactive**: show the brief and stage. On approval, set `Status: planned` with the
  `Approved:` date, then write `stages/01/status` as `ready`. Next: `gh-implement
  <slug>/01`.
- **Autonomous**: set `Status: proposed` and write no `status` file. Once the user
  approves, `gh-plan <slug>` activates it.
