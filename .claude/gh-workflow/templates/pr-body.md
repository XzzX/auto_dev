# Template: PR body

Replace every `<...>`. Delete optional sections that don't apply rather than leaving
them empty. Keep headings and field names exactly as shown: agents parse them.

Public. Check it against "Writing to GitHub" in `github.md` before posting. Since
the plan is deleted when it's done, the PR body is the lasting record of the stage:
it carries the reason for the change, not only the change. Paraphrase the review
summary; don't paste the full review.

~~~markdown
<!-- gh-workflow -->
Plan: <plan slug>, stage <NN>/<total>
<"Closes #<n>" only on the last stage, and only if the brief's Source is an issue the user handed over>

## Summary
<What this PR changes and why, in 2-4 sentences, for a reviewer who hasn't seen the
plan.>

## Context
<The decision behind this stage, from the brief, in a few sentences: the problem, the
approach chosen, and the main alternative rejected. On the first stage of a plan, the
fuller version; later stages may refer to the first stage's PR.>

## Changes
- <Notable change, with the file or area>

## Breaking changes and migration
<"None." or, for each approved register entry: what breaks, who is affected, and what
they need to do. Reference the entry, e.g. "B1 (expand phase).">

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
<Rounds of code review and patch-blind test review, what was fixed, disagreements with
reasoning.>

## Dependencies and protected paths
**Dependencies added or changed:** <package and version, and why | none>
**Protected paths touched:** <`.github/…`, hook or lint config, `CLAUDE.md`, …, and why | none>
~~~
