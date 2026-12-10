# Stage coordination

`<stage-dir>` is `<state>/plans/<plan>/stages/<NN>` (layout in `state.md`).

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

Write it atomically:

```bash
printf '%s\n' in-progress > "<stage-dir>/.status.tmp.<run-id>" \
  && mv "<stage-dir>/.status.tmp.<run-id>" "<stage-dir>/status"
```

Only the claim holder changes it, except that gh-plan creates it and gh-land sets
`merged` and unblocks dependents.

## Claiming

`mkdir` is atomic, so exactly one agent wins:

```bash
if mkdir "<stage-dir>/claim" 2>/dev/null; then
  printf 'run: %s\nbranch: %s\nworktree: %s\nat: %s\n' \
    "<run-id>" "<branch>" "<worktree>" "$(date -u +%FT%TZ)" > "<stage-dir>/claim/owner"
  echo claimed
else
  echo "already claimed:"; cat "<stage-dir>/claim/owner"
fi
```

An existing claim means someone else owns the stage: stop, unless the user asked you to
resume it and the worktree in `owner` exists. Release a claim (`rm -r
"<stage-dir>/claim"`) only when the stage is merged or the user asks.

**Handing over to gh-land.** An `in-review` stage's implementer is done. gh-land takes
over with `mkdir <stage-dir>/landing` (atomic, so two gh-land runs never share a stage),
then rewrites `claim/owner` with its run id; from then on it is the owner, pushes
included. It removes `landing/` when it finishes or stops.

**Recording pushes.** After every push, the owner writes the pushed SHA to
`<stage-dir>/pushed`; the next force-push leases on it ("Pushing" in `github.md`).

## Notes and messages

- `notes.md` is the stage's log; only its owner appends. Each entry starts with
  `## <kind>, <UTC time>, <run-id>`, kind one of `deviation`, `question`, `answer`,
  `review`, `impact-sent`, `unblocked`, `checkpoint`. Append with a quoted heredoc
  without reading the file; never rewrite earlier entries. Read it by entry
  (`grep -n '^## ' notes.md`).
- To tell another stage something, write a new file in **that** stage's `inbox/`, named
  `<UTC time>-from-<NN>-<kind>.md` (one file per message, so writers never collide), and
  record `impact-sent` in your own notes.
- Agents read their `inbox/` before starting, before opening the PR, and when resuming.

Notes are coordination, not record: anything a later reader needs also goes into the PR
body.
