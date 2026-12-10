# Template: PR body

Public: check it against "Writing to GitHub" in `github.md`. The plan is deleted when
done, so this is the stage's lasting record: it carries the why. Paraphrase the review.
Replace every `<...>`; delete optional sections that don't apply; keep headings and
field names exactly.

~~~markdown
<!-- gh-workflow -->
Plan: <plan slug>, stage <NN>/<total>
<"Closes #<n>" only on the last stage, and only if the brief's Source is an issue the user handed over>

## Summary
<What changes and why, in 2-4 sentences, for a reviewer who hasn't seen the plan.>

## Context
<From the brief: the problem, the approach, the main alternative rejected. Fuller on
the first stage; later stages may refer to its PR.>

## Changes
- <Notable change, with the file or area>

## Breaking changes and migration
<"None." or per register entry (e.g. "B1 (expand phase)"): what breaks, who is
affected, what they must do.>

## Design doc
<What changed in the living design doc, or "No change.">

## Acceptance criteria
- [x] <criterion from the stage>: <how it was verified, e.g. the test name>

## Testing
**Rules protected:** <rule: inputs covered, test name>
**Tests extended:** <`test_x`: what was added> | none
**Tests added:** <`test_y`, and why no existing test could be extended> | none
**Enforcement:** <the one place the rule is enforced; completeness test yes/no and why> | n/a
**No new test:** <`E<n>`, reason> | n/a
**Variant check:** <how the tests were shown to catch a different break of the rule;
mutation results if run>
**Commands:** <commands run and results>

## Deviations from the plan
<What differs from the stage file and why, or "None.">

## Review
<Rounds of both reviews, fixes, disagreements and why.>

## Dependencies and protected paths
**Dependencies added or changed:** <package and version, and why | none>
**Protected paths touched:** <`.github/…`, hook or lint config, `CLAUDE.md`, …, and why | none>
~~~
