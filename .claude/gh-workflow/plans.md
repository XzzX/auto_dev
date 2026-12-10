# Plans, breaking changes and baseline health

## Brief

A brief (`templates/brief.md`) records a decision: problem, evidence, approach,
constraints, acceptance criteria, rules to protect, and every approved breaking change.
gh-plan treats its decisions as settled; if one proves unworkable, it asks rather than
deciding otherwise.

The first lines of `brief.md` record its state:

```
Status: proposed | approved | planned | done
Approved: <UTC date>, by the user in an interactive session | no
```

**Only the user approves**, in the current interactive session; autonomously, entry
skills stop at `proposed`.

## Plan and stages

`plan.md` lists the stages, dependencies, what runs in parallel and why, and the
register entries each implements. Each `stages/<NN>/stage.md` follows the stage template
in `templates/plan.md`, implementable with no other context, and has this section with
these exact field names, which agents parse:

```markdown
## Dependencies
Plan: rate-limit
Stage: 02
Blocked by: 01
Blocks: 04
```

`none` for empty fields. A stage branches from the default branch after everything in
`Blocked by` has merged; no stacked branches (one agent would force-push another's).

## Amendments

A brief, plan or stage file changes only in an interactive session with the user, by
appending:

```markdown
## Amendment <n>, <UTC date>
<What changed and why. Name the sections it overrides.>
```

Later amendments override earlier text; never rewrite the original sections, so agents
working from them see what changed. Implementers read new amendments before opening the
PR.

## Hunts

A hunt ends in an inventory, not a plan. gh-bug takes a group the user picks
(`gh-bug <hunt>/<group>`), writes the test and the plan (`Source: hunt <hunt>/<group>`),
and records the plan slug in the group row. The hunt stays until every group has a plan,
was dismissed or went to gh-architect; then the user may delete it, after gh-hunt
archives it. Reproducers in `repro/` are evidence, not tests.

## Audits

An audit ends in a report and the issues the user approves, never a plan. Each issue
goes through gh-bug like any report (its reproducer is in the issue and in
`<state>/audits/<audit>/repro/`); a group with many likely instances goes to gh-hunt as
a seed. Unfiled groups stay in the report. The directory stays until every group was
filed, handed on or dismissed; then the user may delete it. Reproducers are evidence.

## When a plan is done

gh-land checks the design doc reflects the decision, archives the brief (`archive.md`)
and deletes `<state>/plans/<plan>/`. The PRs and the archive are the record.

## Breaking changes

A change is **breaking** if code, data or people outside the changed module could stop
working or behave differently without changing anything themselves, including:

- signatures of public functions, classes, or types; exported names;
- HTTP/RPC endpoints, request and response shapes, status codes, error formats;
- CLI commands, flags, and output formats that scripts may parse;
- configuration keys and file formats; environment variables;
- database schemas, stored or serialized data formats, message and event formats;
- documented or relied-on behavior, even when the signature stays the same.

**Only approved breaking changes**: listed in the brief's register and in the
`## Breaking changes` section of the stage that makes it. Any other, however small or
beneficial: stop and ask. Parallel agents' unapproved changes pull an API several ways.

Each names its migration strategy:

- **Expand–contract**: add the new form, migrate callers, remove the old; a stage per
  phase.
- **Strangler**: move functionality to a new implementation piece by piece.
- **Versioned**: a new version (endpoint, major version); retire the old on a schedule.
- **Big-bang**: everything at once; only when every consumer is in this repository and
  changes in the same PR. Usually right in an early project.

## Baseline health

If hooks, tests or CI already fail on the default branch, every agent stops at its first
commit. Entry skills check the baseline and record it in the brief:

```bash
gh run list --branch <default-branch> --limit 5 --json conclusion,name,createdAt
```

Run the tests and hooks on a clean worktree of the default branch too if CI doesn't
cover them, or is red and you need to know what fails.

A red baseline makes gh-plan's first stage **get to green**: fix what's quick,
quarantine the rest (skip or expected-failure, each with a reason in the code and a
follow-up). Only that stage quarantines; elsewhere agents never disable tests or checks.
