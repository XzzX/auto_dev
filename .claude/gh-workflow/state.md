# Local state: layout, identifiers, branches and worktrees

Part of the gh-workflow conventions (`conventions.md`, same directory). Where the state
directory is, and how to validate slugs, is in "Local state" there.

## Layout

```
<state>/
  allowlist                     # GitHub logins whose PR reviews may be acted on, one per line
  archive                       # absolute path of the archive root, set by the user (archive.md)
  followups.md                  # follow-up ideas, appended by any agent
  audits/<audit>/
    report.md                   # scope, groups, entries; written by gh-audit
    repro/                      # one reproducer per entry; the evidence the issues refer to
    issues/                     # issue bodies and titles, kept after filing
    evidence/                   # test mode: coverage config, analysis, mutations
  hunts/<hunt>/
    seed.md                     # the rule and what is known; written by gh-bug or gh-hunt
    inventory.md                # verified bugs, grouped; written by gh-hunt
    repro/                      # one reproducer per entry; they outlive the scratch worktree
  plans/<plan>/
    brief.md                    # the decision; written by an entry skill
    plan.md                     # stages, dependencies, parallelism; written by gh-plan
    stages/<NN>/
      stage.md                  # the stage specification; read-only for implementers
      status                    # one word, see below
      claim/                    # exists only while claimed; created atomically
        owner                   # run id, branch, worktree path, time
      pr                        # the PR number, once opened
      pushed                    # SHA of the last push of the stage's branch
      landing/                  # exists only while gh-land works on the stage
      notes.md                  # append-only log, written only by the stage's owner
      inbox/                    # messages from other stages, one file per message
```

## Identifiers

- `<plan>` is a slug: lowercase letters, digits and hyphens, starting with a letter or
  digit, at most 40 characters, e.g. `rate-limit`. It must not exist yet under
  `<state>/plans/`. A `<hunt>` is a slug of the same form, and must not exist yet under
  `<state>/hunts/`. An `<audit>` is a slug of the same form (`<area>-<YYYYMMDD>`, or
`tests-<area>-<YYYYMMDD>` in test mode), and must not exist yet under `<state>/audits/`.
- A hunt's group is `g1`, `g2`, …, referred to as `<hunt>/<group>`, e.g.
  `null-handling/g2`; its entries are `E1`, `E2`, ….
- An audit's groups are `g1`, `g2`, …; its entries keep the lister's candidate id
  (`A1-3`: area 1, candidate 3); test-mode findings are `t1`, `t2`, ….
- `<NN>` is the stage number, two digits, `01`, `02`, ….
- A stage is referred to as `<plan>/<NN>`, e.g. `rate-limit/02`.
- A run id identifies one agent run: `<skill>-<UTC time>-<random>`, e.g.
  `implement-20261126T101500Z-4821`.

Validate every slug as described in "Local state" in `conventions.md`.

## Branches and worktrees

- Branch: `gw/<plan>/s<NN>`, e.g. `gw/rate-limit/s02`. The `gw/` prefix marks branches
  this workflow owns; nothing else is ever pushed, force-pushed, or deleted by it.
- Worktree path: `../<repo-name>-worktrees/<plan>-s<NN>`, relative to the main checkout.
- Scratch worktrees for investigation (reproducing a bug, checking the baseline):
  `../<repo-name>-worktrees/scratch-<slug>`, detached, removed when done.
- If a worktree path already exists, inspect it instead of deleting it: it may hold
  another agent's unpushed work.
- Never commit to, push to, or rewrite the default branch, and push only the branch
  named in your own claim (see `github.md` for pushing and force-pushing).

