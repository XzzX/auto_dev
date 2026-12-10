# Planned fix and systemic bug: writing the brief (gh-bug steps 10b, 10c)

Read "Brief" in `plans.md` and `templates/brief.md` (both in `<gh-workflow>`); for 10b
also "Breaking changes" and "Baseline health" in `plans.md`. Write the brief with the
Write tool. Then go to step 11.

## 10b. Planned fix: a brief

Write `<state>/plans/<slug>/brief.md` with `Type: bug`: Problem, Evidence (reproducer,
bisect result, search, probe rows, the `Audit:` line), Baseline health, Rules to protect
(the rule, inputs, existing test, triage test, reproducer and probe verbatim), Decision,
Alternatives considered, Design doc changes (step 9), and every breaking change in the
register with a migration strategy. Interactive: walk the user through it and set
`Status: approved` on their yes. Autonomous: leave it `proposed`. Next: `gh-plan <slug>`.

## 10c. Systemic: escalate

Write a draft `<state>/plans/<slug>/brief.md` (`Status: proposed`, `Type:
architecture`): Problem and Evidence (root cause, rule, probe rows, bisect result, why
lower levels fall short), Rules to protect (triage test, reproducer and probe verbatim),
and Decision "To be decided with gh-architect." Suggest `gh-architect <slug>`
(interactive) or name it in the report (autonomous).
