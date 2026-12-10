# When the user rejects a candidate

Ask why. If the reason is **load-bearing** (a future reviewer would need it not to
propose the same thing again, e.g. "the CLI validates without parsing, so the two stay
separate"), offer to record it as a deliberate choice (rules: "Deliberate choices" in
`design-doc.md`). If the user agrees, it lands through a reviewed PR (5b). Temporary
("not now") or self-evident reasons aren't recorded; go to step 6.

## 5b. Rejection: a deliberate choice

After agreeing the slug (step 5), write a short brief from `templates/brief.md` (`Type: architecture`, Problem: "record a
deliberate choice", the entry's exact text in Design doc changes, everything else
"None.") and a one-stage plan from `templates/plan.md` (`plan.md`,
`stages/01/stage.md`, an empty `stages/01/inbox/`; see "Plan and stages" in `plans.md`)
whose only change is adding the entry to the design doc's `## Deliberate choices`
section. Test plan: `No new test: E3, documentation only` (E3 is in "When not to add a
test" in `testing.md`). When the user approves, set the brief to `Status: planned` and
write `stages/01/status` as `ready`. The next step is `gh-implement <slug>/01`.
