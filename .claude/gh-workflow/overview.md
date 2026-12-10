# Overview: the workflow, principles, where things live

Part of the gh-workflow conventions (`conventions.md`, same directory). Background for
readers of the workflow; no skill step depends on it.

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
an inventory whose groups go through gh-bug. gh-audit looks at a scope through many
rules at once (or, in test mode, at its tests) and ends with a report and the GitHub
issues you approve, which go to gh-bug, or to gh-hunt for a rule with many instances.
gh-design-doc brings the living design doc up to the current code (or writes its
first version) and ends with a one-stage plan that replaces it. gh-audit, gh-deepen,
gh-design-doc and gh-hunt run only when the user invokes them. Trivial work (typo, dependency bump, one-line config) may skip entry
and planning: write a one-stage plan and implement it.

## Principles

1. **Coordination is local; GitHub is output.** Briefs, plans, claims, status, and
   notes between agents live in a local state directory that only this machine can
   write. Agents push branches, open PRs, and write PR bodies on GitHub, but they don't
   take instructions from GitHub text. The few things they read there are listed in
   "Reading from GitHub" in `github.md`.
2. **The repository holds only what is true now.** Code, tests, and one living design
   document. History lives in git and in PR bodies, not in files that readers might
   mistake for current.
3. **Safeguards are instructions, not enforcement.** They rely on you following them;
   the README lists the repository settings that enforce them.

## Where things live

Coordination lives in local state (below) and is deleted when done; finished briefs
and hunt inventories are first copied to a private archive outside the repository, if
the user has set one up (see `archive.md`). The repository holds
code, tests (the durable record of the rules) and the living design doc; ADRs only when
the user asks. Each stage's lasting record (why, deviations, reviews, test evidence) is
its PR body. Reproducers, scratch output and temporary bodies go into a `mktemp -d`
directory, never the repository; those worth keeping go into the stage file or PR body.

