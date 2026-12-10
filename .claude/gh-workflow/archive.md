# The archive

Plans and hunts are deleted from the local state when they are done. Before that,
their decision record is copied to a private archive outside every repository, so
the reasoning that doesn't fit in a PR body survives: the full brief (evidence,
alternatives, constraints, rules) and the hunt inventory (including the dismissed
entries and their reasons).

The archive is not part of the repository and never describes the current design; only
`ARCHITECTURE.md` and the code do. It may hold security-sensitive details from briefs,
so it is never pushed or published by any agent.

## Configuration

`<state>/archive` holds one line: the absolute path of the archive root. The user sets
it; agents never create or change it. Without the file, nothing is archived: before
deleting a plan or hunt, tell the user, and ask whether to set a path now or delete
without archiving.

Check the path every time before writing:

```bash
root="$(head -n1 <state>/archive)"
[[ "$root" = /* && -d "$root" ]] || echo "invalid archive root"
root="$(realpath "$root")"
git worktree list --porcelain | sed -n 's/^worktree //p'   # none of these may contain $root
```

If the path is not absolute, doesn't exist, or lies inside a worktree of the clone
(where it could end up committed), stop and report; don't create or move anything.

## Layout

```
<root>/
  <owner>-<repo>/                       # from nameWithOwner, "/" replaced by "-"
    INDEX.md                            # generated, never edited by hand
    plans/<done>-<plan>/
      brief.md                          # with the metadata header below
      plan.md                           # if the plan had one
      loose-ends.md                     # only if there were loose ends
    hunts/<done>-<hunt>/
      seed.md                           # if the hunt had one
      inventory.md                      # with the metadata header below
      repro/
```

`<done>` is the UTC date of archiving, `YYYY-MM-DD`. Validate `<owner>-<repo>` with
`^[A-Za-z0-9._-]+$` and the slugs as in "Local state" in `conventions.md`.

Stage files, notes, inboxes, claims and status files are not archived: the PR bodies
hold what they produced. `followups.md` is not archived either; it stays in the state
until the user triages it.

## Metadata header

The archived `brief.md` and `inventory.md` start with a header, followed by the
original file unchanged. One `key: value` per line; lists in `[a, b]`; quote values
that contain commas, colons or brackets. Use `none` for an empty field.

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
- `areas`: the directories of the files the merged PRs changed
  (`gh pr view <pr> --json files --jq '.files[].path'`), deduplicated and sorted. If
  there are more than 15, cut each to its first two path components and deduplicate
  again.

For a hunt:

```
---
kind: hunt
repo: <owner>/<repo>
name: <hunt>
title: <the inventory's "# Inventory:" line, without the prefix>
commit: <the inventory's Commit>
done: <done>
counts: "<status> <n>, …"           # e.g. "confirmed 5, refuted 3, dismissed 2"
groups: ["<group> → <plan slug | dismissed | gh-architect>", …]
rules: ["<the primary rule>", "<each secondary rule>"]
---
```

## Archiving a plan

Done by gh-land as part of deleting a finished plan, after the user's yes, and only
in interactive mode (autonomous runs don't delete plans, so they don't archive them).

1. Check the root (above) and work out `<repo-dir>` = `<root>/<owner>-<repo>`.
2. **Find an earlier copy.** If a folder `<repo-dir>/plans/*-<plan>/` has a `brief.md`
   whose header has the same `approved` date, it is this plan, archived by an earlier
   run: replace that folder's contents instead of making a new one. Otherwise create
   `<repo-dir>/plans/<done>-<plan>/`; if that exists and belongs to another plan, add
   `-2`, `-3`, … to the folder name.
3. Write `brief.md`: the header, then the brief as it is in the state (with
   `Status: done`). Copy `plan.md` if it exists.
4. If gh-land collected loose ends (unanswered questions, unread inbox messages,
   follow-up entries from this plan), write them to `loose-ends.md`, one section each,
   with the stage they came from.
5. Rebuild the index (below), and commit if the archive is a git repository (below).
6. Check that the files are there and non-empty before deleting the plan from the
   state. If any step failed, don't delete; report.

## Archiving a hunt

Done by gh-hunt when the user agrees to delete a hunt directory.

1. Check the root and work out `<repo-dir>`, as for a plan.
2. Use `<repo-dir>/hunts/<done>-<hunt>/`, or replace an earlier copy of the same hunt
   (a `hunts/*-<hunt>/inventory.md` whose header has the same `commit`).
3. Write `inventory.md` with its header, and copy `seed.md` if it exists.
4. Copy `repro/` if it is at most 1 MiB in total (`du -s`). If it is larger, ask the
   user which reproducers to keep, and list the rest by name in a `repro/SKIPPED`
   file.
5. Rebuild the index, commit if a git repository, and check the files, as for a plan,
   before deleting the hunt directory.

## The index

Never edit `INDEX.md` by hand. Rebuild it from the headers after every change:

```bash
bash <gh-workflow>/scripts/archive-index.sh <repo-dir>
```

It lists every plan and hunt, newest first, with links to their folders.

## Committing

If `<root>` is the top of a git repository (`git -C "$root" rev-parse --show-toplevel`
prints `$root`), commit what you wrote:

```bash
git -C "$root" add -- "<owner>-<repo>"
git -C "$root" commit -m "Archive <plan | hunt> <slug> from <owner>/<repo>"
```

Never push it, add a remote to it, or change its configuration. If the commit fails,
leave the files in place and report it; the archive is still usable.
