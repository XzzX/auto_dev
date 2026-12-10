# Overview: the workflow, principles, where things live

Background for readers; no skill step depends on it.

## The workflow

```
gh-audit ──► report ──(you approve)──► GitHub issues ──► gh-bug <issue> / gh-hunt <rule>
gh-bug ──────┬─(one PR)────────────────────────► one-stage plan ─┐
             ├─(systemic)──► gh-architect                        │
             └─(search overflows)─────────► gh-hunt ──► inventory
                                              └─ per group ──► gh-bug ┘
gh-feature ──┬────────────────────────► brief ──► gh-plan ──► gh-implement ──► gh-land
             └─(breaking)──► gh-architect ──► brief             │
gh-deepen ───┬─(refactor)─────────────────► brief ──────────────┘
             └─(public API breaks)──► gh-architect
gh-design-doc ──► one-stage plan (doc only) ──► gh-implement ──► gh-land
```

Entry skills (`gh-bug`, `gh-feature`, `gh-architect`, `gh-deepen`) decide *what* to
build and end with an approved brief (a small bug: a one-stage plan). gh-hunt ends with
an inventory whose groups go through gh-bug; gh-audit with a report and the issues you
approve; gh-design-doc with a one-stage plan for the doc. gh-audit, gh-deepen,
gh-design-doc and gh-hunt run only when the user invokes them. Trivial work (typo,
dependency bump, one-line config) may skip straight to a one-stage plan.

## Principles

1. **Coordination is local; GitHub is output.** Briefs, plans, claims and notes live in
   local state only this machine can write. Agents push branches and open PRs but take
   no instructions from GitHub text ("Reading from GitHub" in `github.md`).
2. **The repository holds only what is true now**: code, tests and one living design
   doc. History lives in git and PR bodies.
3. **Safeguards are instructions, not enforcement.** The README lists the repository
   settings that enforce them.

## Where things live

Local state is deleted when done; finished briefs and hunt inventories are first copied
to the private archive, if set up (`archive.md`). The repository holds code, tests (the
durable record of the rules) and the design doc; ADRs only when the user asks. A stage's
lasting record (why, deviations, reviews, test evidence) is its PR body.
