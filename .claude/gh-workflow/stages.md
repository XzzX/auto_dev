# Stage coordination

Part of the gh-workflow conventions (`conventions.md`, same directory). Paths are in
the layout in `state.md`; `<stage-dir>` is `<state>/plans/<plan>/stages/<NN>`.

## Status

A stage's `status` file holds exactly one of:

| Status | Meaning | Set by |
|---|---|---|
| `blocked` | Waiting on other stages | gh-plan |
| `ready` | All dependencies merged; may be claimed | gh-plan, gh-land |
| `in-progress` | Claimed; work underway | gh-implement |
| `needs-clarification` | Stopped pending an answer from the user | any |
| `in-review` | PR open, CI green, implementer finished; gh-land may take over | gh-implement |
| `merged` | PR merged into the default branch | gh-land |

Write it atomically, so a reader never sees a half-written file:

```bash
printf '%s\n' in-progress > "<stage-dir>/.status.tmp.<run-id>" \
  && mv "<stage-dir>/.status.tmp.<run-id>" "<stage-dir>/status"
```

Only the stage's owner (the claim holder) changes its status, except where a skill
explicitly says otherwise (gh-plan creates it, gh-land sets `merged` and unblocks
dependents).

## Claiming

`mkdir` either creates the directory or fails, atomically, so exactly one agent wins:

```bash
if mkdir "<stage-dir>/claim" 2>/dev/null; then
  printf 'run: %s\nbranch: %s\nworktree: %s\nat: %s\n' \
    "<run-id>" "<branch>" "<worktree>" "$(date -u +%FT%TZ)" > "<stage-dir>/claim/owner"
  echo claimed
else
  echo "already claimed:"; cat "<stage-dir>/claim/owner"
fi
```

If the claim exists, someone else owns the stage: stop, unless the user explicitly asked
you to resume it and the worktree named in `owner` exists. Release a claim only when
the stage is merged or the user asks; `rm -r "<stage-dir>/claim"`.

**Handing over to gh-land.** Once a stage is `in-review`, its implementer is done.
gh-land takes it over by creating `<stage-dir>/landing` with `mkdir` (the same atomic
test, so two gh-land runs never work on one stage), then rewriting `claim/owner` with
its own run id. From then on gh-land is the owner, including for pushes. It removes
`landing/` when it finishes or stops.

**Recording pushes.** After every push of the stage's branch, the owner writes the
pushed SHA to `<stage-dir>/pushed`. The next force-push leases on that SHA (see
"Pushing" in `github.md`).

## Notes and messages

- `notes.md` is the stage's own log. Only its owner appends to it. Each entry starts
  with a heading `## <kind>, <UTC time>, <run-id>`, where kind is one of `deviation`,
  `question`, `answer`, `review`, `impact-sent`, `unblocked`, `checkpoint`.
- Append an entry with `cat >> notes.md <<'GW_ENTRY'` as shown in "Running in Claude
  Code" in `conventions.md`, without reading the file first. Never rewrite earlier
  entries.
- Read it by entry, not whole: `grep -n '^## ' notes.md` lists the entries with their
  line numbers; read only the ones the step needs, from a heading to the next.
- To tell another stage something (a changed interface, a shared file, a plan
  deviation), write a new file in **that** stage's `inbox/` with the Write tool, named
  `<UTC time>-from-<NN>-<kind>.md`. One file per message means agents never write to
  the same file at once. Record that you sent it as `impact-sent` in your own notes.
- Agents read their stage's `inbox/` before starting, before opening the PR, and when
  resuming.

Notes are coordination, not record. Anything a later reader needs (a deviation, a review
disagreement) also goes into the PR body.
