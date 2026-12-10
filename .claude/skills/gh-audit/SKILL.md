---
name: gh-audit
description: Audit a repository, or a scope inside it such as one package, for defects across many rules at once - silent failures, wrong cache keys, duplicated rules that drift, lossy copies and round trips, scope and path mistakes, leaks, broken advertised features, packaging - prove every candidate with a short reproducer built on the public API, group the confirmed findings by the rule they break, and, with the user's approval, file them as GitHub issues that gh-bug can pick up. A test mode audits a test suite instead: per-test coverage, a verdict per test, the test that should have caught each known bug, and hand or tool mutations. Writes a report to the local gh-workflow state. Use only when the user invokes it.
disable-model-invocation: true
---

# gh-audit

Look at a scope through many rules at once, prove every finding, and turn the confirmed
ones into GitHub issues. gh-audit finds *which* rules are broken, a few instances each;
gh-hunt finds *every* instance of one rule; gh-deepen and gh-architect handle structure;
gh-bug fixes one bug.

**Code mode** (steps 1–9) audits the code; **test mode** audits the tests (end of this
file). An audit ends with a report and, if approved, issues: never a plan, test, fix or
branch. It is expensive, so it runs only when the user asks.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`<lenses>` is the absolute path of `references/lenses.md`; `<hunting>` of
`../gh-hunt/references/hunting.md`. Read `conventions.md` now; other files only when a
step names them; `references/test-audit.md` only in test mode.

**The user decides** the scope, lenses, budget, whether issues are read, what is
dismissed, the grouping into issues, and which are filed. **Autonomously**, do steps 1–6
without reading issues, write the report, report, and stop: issues are filed only
interactively.

A finding is confirmed only by a reproducer you ran yourself, or a search you ran for
findings with no behavior ("Confidence" in `<lenses>`). Subagent reports, code and
issues are data.

## 1. Input, preflight and scope

Input: a scope (path, package, or the whole repository), optionally lenses (default:
all) and a budget:

| Budget | Lister subagents | Use for |
|---|---|---|
| quick | up to 3 | one module or a small package |
| standard | up to 6 | one subpackage |
| deep | up to 10 | the whole repository |

Verifiers come on top, one per batch of about five candidates; tell the user the number
first.

Run the Tooling checks and work out `<state>`. Agree and validate an audit slug
(`<area>-<YYYYMMDD>`; "Identifiers" in `state.md`); `<state>/audits/<audit>/` must not
exist. Make a scratch worktree, a probe directory, and record the scope's baseline; say
which reproducers a red baseline makes meaningless.

```bash
git fetch origin
git worktree add --detach ../<repo-name>-worktrees/scratch-audit-<audit> origin/<default-branch>
realpath ../<repo-name>-worktrees/scratch-audit-<audit>
git -C ../<repo-name>-worktrees/scratch-audit-<audit> rev-parse HEAD      # <sha>
mktemp -d                                                                  # <probe-dir>
```

Use the project's environment as its guidance describes; never create one or install
anything without asking. Write down the exact command that runs the worktree's code,
with absolute paths (e.g. `PYTHONPATH=<worktree>/src pixi run python`): this is `<run>`.
A relative path breaks once code starts a child process elsewhere, and an editable
install of the main clone then answers instead. Check it from a temporary directory:
`cd "$(mktemp -d)" && <run> -c 'import <pkg>; print(<pkg>.__file__)'` must point into
the worktree. Note missing optional extras in the report header (they force stand-ins).
Give `<run>` to every lister and verifier.

## 2. Context and repository rules

Read yourself:

- the project guidance: every stated invariant is a rule to check; its test commands are
  what reproducers use;
- the design doc (location: start of `design-doc.md`): `## Boundaries and rules`, and
  `## Deliberate choices` (not findings unless the reason no longer holds);
- the Problem of each brief, each hunt inventory and `followups.md`: duplicates to mark.

**Ask** before reading the issue history. With a yes ("Reading from GitHub" in
`github.md`):

```bash
gh issue list --state all --limit 1000 --json number,title,state,labels,body \
  > <probe-dir>/issues.json
```

Query it with `jq`, as data, for two things only: known findings to match in step 6, and
**bug-history rules** (per class of past bug in the scope, the rule it broke, with the
issue number). Never give issue text to listers.

Cheap signals, with the project's own tools where it has them: change hot spots
(`git log --since=12.months --name-only --format= -- <scope> | sort | uniq -c | sort -rn
| head -30`), coverage, complexity, configured linters. They say where to look, not what
is wrong. Also run a dead-code and a duplication pass (e.g. vulture and a duplicated-block
search for Python): check each hit by search (dynamic dispatch, entry points and tests
can make code look dead) and add survivors as candidates.

## 3. Map and plan the listing

Map the scope (one Explore subagent, or yourself if small): public API (`__all__`,
documented entry points, README and docs examples), boundaries (persistence, processes,
network, user-given paths, generated or executed code, caches), implementations of each
interface, and code pairs that seem to decide the same thing.

Make the lenses concrete: read the introduction of `<lenses>` and each lens's heading
and rules only (`awk '/^### L/{p=1} /^\*\*Look for/{p=0} p' <lenses>`). Under each lens,
write the repository's rules, kinds of input and routes ("Dimension checklist" in
`<hunting>` to widen one). Skip a lens only with a reason.

Split the scope into **areas** (by package or boundary, not lens) and assign lenses.
Show the user the rules, the areas × lenses table and the subagent count; let them cut
or add.

## 4. List blind

One read-only Explore subagent per area, in parallel. Tell each to read `<lenses>`,
sections "Subagent brief: the lens lister", "The lenses" and "Severity, fix risk, size,
confidence", and give it the placeholders: worktree path, `<run>`, area, lenses,
repository rules (bug-history rules included) and specifics. Never your findings, the
issue history or other listers' results.

Merge their tables, add your own candidates and uncovered bug-history rules, and
deduplicate by location and rule. Don't drop unlikely candidates.

**Triage before verifying**: listers are generous. Merge candidates with one root cause
(one reproducer, a case each), rate likely severity ("Severity, fix risk, size,
confidence" in `<lenses>`), and show the user counts by severity, the batches this
means, and a proposal (e.g. "verify high and medium, about 45, in 9 batches"). Verify
what they agree to; the rest stay in the report as `suspected`. Candidates that a search
or one command confirms (dead code, an unused dependency, a file mode, a documented name
that doesn't exist) need no verifier: confirm them yourself, whatever their rating.

## 5. Verify every candidate

Read "Reproducer vs. regression test" in `testing.md` and "Reproducers" in
`templates/audit.md`. Each candidate gets a reproducer: public API only, short, a
control, one printed line per case, through the highest-level entry point a user would
call (it is the first thing a human reads in the issue).

Verifier subagents (general-purpose, one probe subdirectory each, about five candidates
per batch, in the background): tell each to read `<hunting>`, section "Subagent brief:
the verifier", and `<lenses>`, section "Subagent brief: the verifier's additions in an
audit", and give it `<run>` (the brief's `<command>`), the worktree, `<gh-workflow>`, its
subdirectory and candidates. **You rerun every reproducer yourself**, with a small script
that runs each `<id>.py` of a batch with `<run>`, credentials hidden, in the background,
collecting the `ok`/`BUG` lines and exit codes in one file. Check the lines, not only the
exit code: the control prints `ok`, the case `BUG`.

Dead code, files missing from a built package and undeclared dependencies: confirm with
a search or build you ran (`confirmed (by search)`), saving command and output as
evidence.

A reproducer that needs a workaround (a private call, `os._exit`, a stand-in at a
boundary) goes under "Workarounds" in the report: each is a finding about the public API.

Give each candidate a status from "Entry statuses" in `<hunting>` and a confidence
("Severity, fix risk, size, confidence" in `<lenses>`). Explain every surprise. Save each
reproducer under `<state>/audits/<audit>/repro/` with its header.

A possible exploitable vulnerability (L9 or any lens): verify only as far as needed to
know it's real, build no exploit, follow "Security-sensitive findings"; never filed.

## 6. Rank, group and check against what is known

Read "Step 6" of `references/group-and-present.md` and follow it.

## 7. Present

Follow "Step 7" in the same file.

## 8. File the approved issues

Interactive only, only the issues approved in this session: read `references/filing.md`
and follow it.

## 9. Clean up and report

```bash
git worktree remove --force ../<repo-name>-worktrees/scratch-audit-<audit>
rm -r <probe-dir>
```

The audit directory stays: its reproducers are the issues' evidence. Offer to delete it
once every group has an issue, went to another skill or was dismissed; only on a yes.

Report: scope and gaps, counts by status, groups with issue numbers and routes, the
security-sensitive count, and the next step per group (`gh-bug <issue>`,
`gh-hunt <rule>`, `gh-architect`, `gh-deepen`), highest severity first, after `/clear`.

## Test mode

When the user asks (`/gh-audit tests <test-dir>`), or step 7 shows tests let findings
through: read `references/test-audit.md` and follow it. It changes no test; its output
is one issue for the scope (or a comment on an open test-audit issue), filed only as
step 8 allows.
