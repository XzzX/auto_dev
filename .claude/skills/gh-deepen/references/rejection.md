# When the user rejects a candidate

Read when the user rejects the candidate explored in step 4 of gh-deepen.

## Ask why

Ask why. If the reason is **load-bearing**, one a future reviewer would need in order
not to propose the same thing again ("the CLI validates without parsing, so parsing and
validation stay separate"), offer to record it as a deliberate choice: "Shall I record
this in the design doc's Deliberate choices, so future reviews don't suggest it again?"
The rules for an entry are in "Deliberate choices" in `design-doc.md`.

If the user agrees, the entry lands like any other design doc change, through a reviewed
PR: write a one-stage plan (step 5b, below). Skip reasons that are temporary ("not
now") or self-evident. Otherwise go to step 6.

## 5b. Rejection: a deliberate choice

After agreeing and validating the slug (start of step 5), write with the Write tool a
short brief from `templates/brief.md` (`Type: architecture`, Problem: "record a
deliberate choice", the entry's exact text in Design doc changes, everything else
"None.") and a one-stage plan from `templates/plan.md` (`plan.md`,
`stages/01/stage.md`, an empty `stages/01/inbox/`; see "Plan and stages" in `plans.md`)
whose only change is adding the entry to the design doc's `## Deliberate choices`
section. Test plan: `No new test: E3, documentation only` (E3 is in "When not to add a
test" in `testing.md`). When the user approves, set the brief to `Status: planned` and
write `stages/01/status` as `ready`. The next step is `gh-implement <slug>/01`.
