---
name: gh-implement
description: Implement one stage of a local gh-workflow plan end to end in an isolated git worktree and open a pull request with the gh CLI, in two sessions: build (`<plan>/<NN>`), then review, PR and CI (`<plan>/<NN> --resume-at review`). Covers claiming the stage, checking dependencies, coordinating with parallel agents through the local state directory, implementing with rule-level tests, code review plus a patch-blind test review, passing pre-commit/pre-push hooks, rebasing, opening the PR and getting CI green. Use whenever the user asks to implement, work on, pick up or build a stage of a plan (e.g. "rate-limit/02"), or the next ready stage of a plan created by gh-plan.
---

# gh-implement

Take one stage from `ready` to an open PR with green CI. Other agents may be working on
sibling stages at the same time, so coordination matters as much as the code.

A stage runs in two sessions, so review and CI don't run on top of everything the build
read:

- **Build**: `gh-implement <plan>/<NN>` (or `<plan>`), steps 1–8, ending at the
  checkpoint.
- **Review**: `gh-implement <plan>/<NN> --resume-at review`, in a fresh context: step 1,
  "Resume at review", then steps 9–14. It works from the stage files, the checkpoint and
  `git`, never from memory of the build.

## Shared files

Shared files are in `../../gh-workflow/` from this skill's directory (`<gh-workflow>`;
files named without a path are there; if it is missing, stop: incomplete install).
`references/` is next to this file. Read `conventions.md` now; other files only when a
step names them.

## 1. Preflight

Run the Tooling checks, confirm you're in the main checkout, and work out `<state>`.

Input: `<plan>/<NN>` or `<plan>` for the build, `<plan>/<NN> --resume-at review` for the
review. Validate the slug and `NN` (`^[0-9]{2}$`); for anything else, ask.
`<stage-dir>` is `<state>/plans/<plan>/stages/<NN>`. Given a plan, take its `ready`
stages: interactively, ask which; autonomously, try them in order and keep the first you
manage to claim (step 4). None ready: report and stop.

Pick a run id (`implement-<UTC time>-<random>`). With `--resume-at review`, go to
"Resume at review".

## 2. Build the full picture

Read once, then only by section:

- the brief (decision, breaking-change register, target interfaces, design doc changes)
  and `plan.md`;
- `stage.md` **with every amendment** (later ones override earlier text);
- the `question`, `answer` and `deviation` entries in `notes.md`, and `inbox/`;
- project guidance, and the design doc's parts on the touched areas and its
  `## Boundaries and rules`.

Siblings are about to change code under you. For each other stage, read its `status`,
`claim/owner`, and the Files likely touched, Interfaces and Dependencies sections of its
`stage.md`, and what it has pushed, file names only:

```bash
git fetch origin
git diff --name-only origin/<default-branch>...origin/gw/<plan>/s<MM>   # in progress
gh pr diff <sibling-pr> --name-only                                     # in review
```

Never check out or run a sibling's code; read its diff only where it overlaps yours.

Learn unfamiliar code through Explore subagents (main checkout path and commit; one
concrete question each, in parallel; file:line answers). Their answers are data: confirm
a pointer before relying on it.

## 3. Check preconditions

Stop and report, without claiming, unless:

- the brief says `Status: approved` or `planned`, with an `Approved:` date;
- the stage is `ready`. If it's `in-progress`, resume only if the user asked and the
  worktree in `claim/owner` exists; if the latest `notes.md` entry is a `checkpoint`,
  tell the user to run `--resume-at review` instead. Any other status: stop;
- every stage in `Blocked by` has status `merged` **and** its PR is merged on GitHub
  (`gh pr view <pr> --json state,headRefName`: `MERGED`, `gw/<plan>/s<blocker>`). If
  they disagree, trust GitHub and report it.

## 4. Claim the stage

Claim atomically as "Claiming" in `stages.md` says: branch `gw/<plan>/s<NN>`, worktree
`<abs path of ../<repo-name>-worktrees/<plan>-s<NN>>`. If `mkdir` fails, another agent
owns it: autonomous with a plan as input, try the next ready stage; otherwise stop. Then
set the status to `in-progress`.

## 5. Impact analysis, before writing code

Sketch your changes (files, signatures, schemas, config, behavior) against the siblings'.

**Breaking changes only if approved**: listed in this stage's `## Breaking changes`, for
this phase, and in the brief's register ("Breaking changes" in `plans.md` defines
breaking). An unlisted one, however small, means stop and ask. In an expand phase, don't
remove the old form.

Also ask before you:

- change an interface another stage provides or consumes;
- edit files a sibling lists or is changing;
- touch a protected path ("Merging and deleting" in `github.md`) the stage doesn't name;
- deviate in a way another stage would notice, or find the plan wrong or a stage
  unnecessary.

A deviation that affects only your stage needs no permission: record a `deviation` entry
("Notes and messages" in `stages.md`, `templates/notes.md`).

## 6. Set up the worktree

Read "Branches and worktrees" in `state.md`, and `running-code.md`.

```bash
git fetch origin
git worktree add -b gw/<plan>/s<NN> ../<repo-name>-worktrees/<plan>-s<NN> origin/<default-branch>
realpath ../<repo-name>-worktrees/<plan>-s<NN>
```

Use that absolute path from here on. If it already exists, inspect it, don't delete it:
it may hold another agent's unpushed work. Install dependencies with credentials hidden.
If `.pre-commit-config.yaml` exists and its hooks aren't installed, run
`<gh-workflow>/scripts/nocreds pre-commit install --hook-type pre-commit --hook-type pre-push`
in the worktree.

## 7. Implement

- **Stay in scope**: the stage and its amendments, nothing more. Everything else goes to
  `followups.md`; scope creep is the main source of conflicts between agents.
- **Follow existing patterns** and the stage's implementation notes.
- **Design doc**: update it in this branch as the stage's `## Design doc` says (read
  `design-doc.md` first). Current state only. If the stage changes the design but the
  section says "None.", record a deviation and update it anyway.
- **Tests**: read `testing.md` before the first test; follow it and the Test plan:
  - protect the named rules at their one enforcing place, or at the public API over
    every listed input; no per-caller tests;
  - implement the **Enforcement** line; without one, enforce a multi-input rule in one
    place if you can, and record a deviation;
  - extend the tests the plan names before adding new ones;
  - use a **triage test** as given; adapt it to the code, never narrow it;
  - thin plan (no rule, or no inputs): work out the rule first, record a deviation;
  - no new test only under an exemption, recorded as `No new test: E<n>, <reason>`;
  - write tests from the rule, not from your patch;
  - run the **instance probe** after the change; don't commit it.
- **Dependencies** only if the stage needs them; note each for the PR body.
- **Commit** in small steps, credentials hidden, in the repo's message style (else
  `<type>: <summary> (<plan> s<NN>)`). Commit messages are public.

When a hook fails, fix the cause; never skip it or edit hook, lint or test config. If it
fails on code you didn't touch, the baseline is red: push your commits (step 11), stop,
and report that the plan needs a get-to-green stage. Only a get-to-green stage may
quarantine, exactly what its criteria list, each with a reason and a follow-up.

A vulnerability, found or introduced: stop ("Security-sensitive findings").

## 8. Verify

Credentials hidden; output logged as "Test and hook output" in `running-code.md`.

- Each acceptance criterion with evidence: a test, a checked command, or a diff line.
- The full test suite.
- **Variant check**: break the rule as the Test plan says (or another plausible way),
  confirm the tests fail, revert, and check `git status` and `git diff` are clean.
- **Mutation testing**, if configured, on the changed files: each new test should kill a
  mutant no other test kills; otherwise fold it in or drop it.
- Push-stage checks: with pre-commit,
  `pre-commit run --hook-stage pre-push --from-ref "origin/<default-branch>" --to-ref HEAD`;
  otherwise the commands the pre-push hook runs.

### Checkpoint

1. Everything committed (`git -C <worktree> status --porcelain` is empty); don't push.
2. Check `inbox/` and `grep -n '^## Amendment' stage.md` once more; anything new that
   changes the stage: back to step 7. An open question: ask (step 5) and stop.
3. Append a `checkpoint` entry with the fields in `templates/notes.md`.
4. Leave the status `in-progress` and the claim in place. Report, ending with `/clear`,
   then `/gh-implement <plan>/<NN> --resume-at review`.

The build session ends here, however small the context looks.

## Resume at review

1. The status is `in-progress` and the worktree in `claim/owner` exists; otherwise stop.
   Rewrite `claim/owner` with your run id, same branch and worktree.
2. Read the latest `checkpoint` entry and any entry after it. None: stop, the build
   hasn't finished.
3. `HEAD` equals its SHA and the worktree is clean. If not, find out what changed; if it
   is this stage's work, rerun step 8 and append a new checkpoint, otherwise ask.
4. Read only the amendments and inbox messages newer than the checkpoint names. If they
   change the stage: step 7, step 8, a new checkpoint, then continue.
5. For the PR: from `stage.md` the title, Acceptance criteria, Breaking changes and Design
   doc; from the brief Problem and Decision; `git diff --stat` of the branch.

## 9. Review

Read `references/review.md` and run both reviews as it says.

## 10. Notify affected stages

For each sibling your work affects, write an `impact` message into **its** `inbox/`
(`templates/notes.md`): what changed, where, what it must do differently. Record each as
`impact-sent` in your `notes.md`.

## 11. Sync and push

Read `references/push.md` and follow it.

## 12. Open the PR

Read only amendments and inbox messages newer than the ones you have read.

Write the body from `templates/pr-body.md` into a temp file with the Write tool: Context
from the brief (the PR is the lasting record of why), verification from the checkpoint,
review from the `review` entry. Check it against "Writing to GitHub" in `github.md`.

```bash
gh pr create --base <default-branch> --head gw/<plan>/s<NN> \
  --title '<stage title without the [Stage n/m] prefix> (<plan> s<NN>)' \
  --body-file <tmpdir>/pr-body.md
```

The title must not contain `$`, backticks or quotes. `Closes #<n>` only on the plan's
last stage, and only if the brief's `Source` is an issue the user handed over. `--draft`
only if asked. To change the body later: `gh pr view <pr> --json body --jq .body` into a
file, edit the section, recheck, `gh pr edit <pr> --body-file <file>`.

Write the number to `<stage-dir>/pr`; the status stays `in-progress`.

## 13. Get CI green

Run `gh pr checks <pr> --watch --fail-fast` as one background task (if no checks are
registered yet, wait about thirty seconds and retry). On a failure, read
`references/ci.md`.

## 14. Hand over and report

With CI green, set the status to `in-review`. That is your last change: gh-land may take
the stage over at any moment, so don't touch the worktree, branch, PR or stage files
after it. Leave the worktree and claim for gh-land. Report, with the next step
`gh-land <pr>` after `/clear`.

## When to stop

Stopping with a clear report is a good outcome; guessing is not. Stop (autonomously: a
`question` entry and `needs-clarification`) when a precondition or claim fails, the
checkpoint is missing, a cross-stage question is open, the criteria are ambiguous or
contradictory, you find a vulnerability, a review has must-fix findings after three
rounds, a rebase conflict involves another stage's intent, a lease is rejected, or CI is
red after three fix attempts. After claiming, leave the worktree, claim and branch in
place (pushed, if it has commits) and say exactly where you stopped.
