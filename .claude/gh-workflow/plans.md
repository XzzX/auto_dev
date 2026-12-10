# Plans, breaking changes and baseline health

Part of the gh-workflow conventions (`conventions.md`, same directory).

## Brief

A brief records a decision about what to build: the problem, the evidence, the chosen
approach, constraints, acceptance criteria, the rules to protect, and every approved
breaking change. Its structure is in `templates/brief.md`. Whichever entry skill wrote
it, gh-plan consumes it the same way and treats its decisions as settled: planning works
within them, and if a decision turns out to be unworkable, the planner asks rather than
quietly deciding otherwise.

The first lines of `brief.md` record its state:

```
Status: proposed | approved | planned | done
Approved: <UTC date>, by the user in an interactive session | no
```

**Only the user approves.** An agent writes `approved` only when the user says so in the
current interactive session. In autonomous mode, entry skills stop at `proposed`.

## Plan and stages

`plan.md` lists the stages, their dependencies, which can run in parallel and why, and
the breaking-change register entries each implements. Each stage has its own
`stages/<NN>/stage.md` with the stage template from `templates/plan.md`, written so that
an agent with no other context can implement it.

Every stage file has this section with these exact field names, because agents parse it:

```markdown
## Dependencies
Plan: rate-limit
Stage: 02
Blocked by: 01
Blocks: 04
```

Use `none` for empty fields. A stage always branches from the default branch, after
everything in `Blocked by` has merged. (Stacked branches are not used: they make one
agent rebase and force-push another's branch.)

## Amendments

Plans change. A change to a brief, plan, or stage file is made only in an interactive
session with the user, by appending to the end of that file:

```markdown
## Amendment <n>, <UTC date>
<What changed and why. Name the sections it overrides.>
```

Later amendments override earlier text. Don't rewrite the original sections, so an agent
already working from them can see what changed. Implementers check for amendments
newer than the last one they read before opening the PR, and read those.

## Hunts

A hunt ends in an inventory, not a plan. When the user picks a group, gh-bug takes it
(`gh-bug <hunt>/<group>`), chooses the level of the fix with the user, writes the
regression test and the plan, and records the plan slug in the inventory's group row.
Plans made this way say `Source: hunt <hunt>/<group>`. The hunt directory stays until
every group has a plan, was dismissed or went to gh-architect; then the user may delete
it, after gh-hunt archives it (see `archive.md`). Reproducers in `repro/` are evidence, not tests: the plan's stage carries what the
Test policy requires.

## Audits

An audit ends in a report and, with the user's approval, GitHub issues, never a plan.
Each issue goes through gh-bug (`gh-bug <issue number>`) like any bug report; its
reproducer is in the issue and in `<state>/audits/<audit>/repro/`; a group with many likely instances goes to gh-hunt as a seed. Groups the user
didn't file stay in the report. The audit directory stays until every group has an
issue, went to another skill, or was dismissed; then the user may delete it.
Reproducers are evidence, not tests, as for hunts.

## When a plan is done

When every stage is merged, gh-land checks that the living design doc reflects the
decision, reports, archives the brief (see `archive.md`), and deletes
`<state>/plans/<plan>/`. The PRs and the archived brief remain as the record.

## Breaking changes

A change is **breaking** if code, data, or people outside the changed module could stop
working or behave differently without changing anything themselves. That includes:

- signatures of public functions, classes, or types; exported names;
- HTTP/RPC endpoints, request and response shapes, status codes, error formats;
- CLI commands, flags, and output formats that scripts may parse;
- configuration keys and file formats; environment variables;
- database schemas, stored or serialized data formats, message and event formats;
- documented or relied-on behavior, even when the signature stays the same.

**Only approved breaking changes may be made.** A breaking change is approved when it's
listed in the brief's breaking-change register and in the `## Breaking changes` section
of the stage that makes it. Any other breaking change, however small and however much of
an improvement, means: stop and ask. Unapproved breaking changes from parallel agents
pull an API in several directions at once.

Each approved breaking change names its migration strategy:

- **Expand–contract**: add the new form alongside the old, migrate callers, then
  remove the old form. Each phase is its own stage.
- **Strangler**: route functionality to a new implementation piece by piece until the
  old one is gone.
- **Versioned**: ship the new form under a new version (endpoint, package major
  version); retire the old one on a stated schedule.
- **Big-bang**: change everything at once. Acceptable only when every consumer is in
  this repository and changes in the same PR. In an early project this is usually the
  right choice.

## Baseline health

Agents verify their work with hooks, tests, and CI. If those already fail on the default
branch, every agent stops at its first commit. Entry skills check the baseline and
record it in the brief:

```bash
gh run list --branch <default-branch> --limit 5 --json conclusion,name,createdAt
```

Also build and run the test suite and hooks on a clean worktree of the default branch
(following `running-code.md`) if CI doesn't cover them, or if it's red and you need
to know what exactly fails.

If the baseline is red, gh-plan's first stage is **get to green**: fix what can be fixed
quickly and quarantine the rest (skip or mark expected-failure, each with a one-line
reason in the code and an entry in `<state>/followups.md`). Quarantining is a planned,
visible decision made in that stage only; outside it, agents never disable tests or
checks.
