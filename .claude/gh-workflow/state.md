# Local state: layout, identifiers, branches and worktrees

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

- `<plan>`, `<hunt>` and `<audit>` are slugs (validated as in "Local state" in
  `conventions.md`) that must not exist yet under `plans/`, `hunts/` or `audits/`. An
  audit slug is `<area>-<YYYYMMDD>`, or `tests-<area>-<YYYYMMDD>` in test mode.
- A hunt's groups are `g1`, `g2`, … (`<hunt>/<group>`, e.g. `null-handling/g2`); its
  entries `E1`, `E2`, ….
- An audit's groups are `g1`, `g2`, …; its entries keep the lister's candidate id
  (`A1-3`: area 1, candidate 3); test-mode findings are `t1`, `t2`, ….
- `<NN>` is the two-digit stage number; a stage is `<plan>/<NN>`, e.g. `rate-limit/02`.
- A run id is `<skill>-<UTC time>-<random>`, e.g. `implement-20261126T101500Z-4821`.

## Branches and worktrees

- Branch: `gw/<plan>/s<NN>`. The `gw/` prefix marks branches this workflow owns; it
  never pushes, force-pushes or deletes anything else.
- Worktree: `../<repo-name>-worktrees/<plan>-s<NN>`, relative to the main checkout.
- Scratch worktrees (reproducing, baseline): `../<repo-name>-worktrees/scratch-<slug>`,
  detached, removed when done.
- An existing worktree path: inspect it, don't delete it: it may hold another agent's
  unpushed work.
- Never commit to, push to or rewrite the default branch; push only the branch in your
  own claim (`github.md`).
