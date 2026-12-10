# The archive

Before a finished plan or audit is deleted from the state, its brief or report
(evidence, alternatives, dismissed entries) is copied to a private archive outside every
repository. The archive never describes the current design, and may hold
security-sensitive details: no agent ever pushes or publishes it.

## Configuration

`<state>/archive` holds one line, the archive root's absolute path, set only by the user.
Without it, nothing is archived: before deleting, ask the user whether to set a path or
delete without archiving.

Check the path before every write:

```bash
root="$(head -n1 <state>/archive)"
[[ "$root" = /* && -d "$root" ]] || echo "invalid archive root"
root="$(realpath "$root")"
git worktree list --porcelain | sed -n 's/^worktree //p'   # none of these may contain $root
```

Not absolute, missing, or inside a worktree of the clone (where it could get
committed): stop and report; create or move nothing.

## Layout

```
<root>/
  <owner>-<repo>/                       # from nameWithOwner, "/" replaced by "-"
    INDEX.md                            # generated, never edited by hand
    plans/<done>-<plan>/
      brief.md                          # with the metadata header below
      plan.md                           # if the plan had one
      loose-ends.md                     # only if there were loose ends
    audits/<done>-<audit>/
      seed.md                           # if the audit had one
      report.md                         # with the metadata header below
      repro/
```

`<done>` is the UTC date of archiving, `YYYY-MM-DD`. Validate `<owner>-<repo>` with
`^[A-Za-z0-9._-]+$` and the slugs as in "Local state" in `conventions.md`.

Stage files, notes, inboxes, claims and status are not archived (the PR bodies hold
what they produced), nor is `followups.md`, which stays until the user triages it.

## Metadata header

Archived `brief.md` and `report.md` start with this header, then the original file
unchanged. One `key: value` per line; lists `[a, b]`; quote values with commas, colons
or brackets; `none` for empty.

For a plan:

```
---
kind: plan
repo: <owner>/<repo>
name: <plan>
title: <the brief's "# Brief:" line, without the prefix>
type: <the brief's Type>
breaking: <yes | no>
level: <the Decision's Level, the number only>
source: <the brief's Source>
approved: <the date from the brief's Approved line>
done: <done>
prs: [<every stage's PR number, in stage order>]
areas: [<directories changed by those PRs>]
rules: ["<each rule from Rules to protect, one sentence>"]
---
```

- `prs`: the numbers in `<state>/plans/<plan>/stages/*/pr`.
- `areas`: directories of the files the PRs changed
  (`gh pr view <pr> --json files --jq '.files[].path'`), deduplicated and sorted; over
  15, cut each to its first two components and deduplicate again.

For an audit:

```
---
kind: audit
repo: <owner>/<repo>
name: <audit>
title: <the report's "# Audit:" line, without the prefix>
mode: <the report's Mode>
commit: <the report's Commit>
done: <done>
counts: "<status> <n>, …"           # e.g. "confirmed 5, refuted 3, dismissed 2"
groups: ["<group> → <plan slug | issue #n | dismissed | gh-architect | gh-deepen>", …]
rules: ["<each group's rule>"]
---
```

## Archiving a plan

By gh-land when deleting a finished plan, after the user's yes, interactive only.

1. Check the root; `<repo-dir>` is `<root>/<owner>-<repo>`.
2. **Earlier copy**: a `<repo-dir>/plans/*-<plan>/brief.md` whose header has the same
   `approved` date is this plan: replace that folder's contents. Otherwise create
   `<repo-dir>/plans/<done>-<plan>/` (taken by another plan: add `-2`, `-3`, …).
3. Write `brief.md` (header, then the brief with `Status: done`); copy `plan.md` if any.
4. Loose ends gh-land collected (unanswered questions, unread inbox messages, this
   plan's follow-ups) go to `loose-ends.md`, one section each, with their stage.
5. Rebuild the index and commit (below).
6. Check the files exist and are non-empty before deleting the plan. If any step failed,
   don't delete; report.

## Archiving an audit

By gh-audit when the user agrees to delete an audit.

1. Check the root and `<repo-dir>`, as for a plan.
2. Use `<repo-dir>/audits/<done>-<audit>/`, or replace an earlier copy (an
   `audits/*-<audit>/report.md` with the same `commit`).
3. Write `report.md` with its header; copy `seed.md` and, in test mode, `evidence/`.
4. Copy `repro/` if at most 1 MiB (`du -s`); otherwise ask which reproducers to keep and
   list the rest in `repro/SKIPPED`.
5. Rebuild the index, commit, and check the files, as for a plan, before deleting.

## The index

Never edit `INDEX.md` by hand; after every change rebuild it from the headers with
`bash <gh-workflow>/scripts/archive-index.sh <repo-dir>`.

## Committing

If `<root>` is the top of a git repository (`git -C "$root" rev-parse --show-toplevel`
prints `$root`), commit:

```bash
git -C "$root" add -- "<owner>-<repo>"
git -C "$root" commit -m "Archive <plan | audit> <slug> from <owner>/<repo>"
```

Never push it, add a remote, or change its configuration. If the commit fails, leave
the files and report it.
