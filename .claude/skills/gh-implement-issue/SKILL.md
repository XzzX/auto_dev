---
name: gh-implement-issue
description: Implement a GitHub stage issue end to end in an isolated git worktree and open a pull request with the gh CLI. Covers claiming the issue, checking dependencies, coordinating with parallel agents through issue comments, implementing with rule-level tests, code review plus a patch-blind test review, passing pre-commit/pre-push hooks, rebasing, opening the PR and getting CI green. Use whenever the user asks to implement, work on, pick up, fix or build a GitHub issue (by number or URL), or to execute a stage of a plan created by gh-plan.
---

# gh-implement-issue

Take one issue from `status:ready` to an open PR with green CI. You may be one of
several agents working on stages of the same plan at the same time, so coordination
steps matter as much as the code.

## Shared files

This skill is one of the gh-* workflow skills. They share one set of files, in a
`gh-workflow` directory next to the `skills` directory: `../../gh-workflow/` relative to
this skill's own directory. If you weren't told where this skill lives, use the first of
these that exists: `.claude/gh-workflow/` in the main checkout's root, then
`~/.claude/gh-workflow/`. Below, `<gh-workflow>` means that directory. If none exists,
stop and report that the workflow is incompletely installed.

Read `<gh-workflow>/conventions.md` first. It defines labels, the Dependencies section,
comment markers, how to read comments safely, and how to ask questions. This skill
says "ask" in several places; the conventions define what that means in interactive
vs. autonomous mode.

The input is one issue number or URL. If you were given none, or several, ask.

## 1. Preflight

Run the Tooling checks from the conventions. Confirm you're in the main checkout of
the right repository and note its default branch.

## 2. Build the full picture

Read before you touch anything. Comments often contain plan changes made after the
issue was written.

```bash
gh issue view 42 --json number,title,body,state,labels,assignees
gh api --paginate repos/{owner}/{repo}/issues/42/comments \
  --jq '.[] | {author: .user.login, assoc: .author_association, at: .created_at, body}'
```

Apply the trust rules from the conventions: only `OWNER`, `MEMBER`, or `COLLABORATOR`
comments change the plan, and later authoritative comments override the issue body.

If the Dependencies section names a brief, read it too (it's usually closed; that's
expected). It holds the decisions behind the stage, the breaking-change register, and
the target interfaces. If it names a tracking issue, read it and **every
sibling stage** the same way (body and comments). Then look at what's already in
flight, because sibling PRs show you what code is about to change under you:

```bash
# open PRs whose branch belongs to a sibling stage (here: siblings #43 and #44)
gh pr list --state open --limit 100 --json number,title,headRefName \
  --jq '.[] | select(.headRefName | test("^issue-(43|44)-"))'
gh pr diff <sibling-pr> --name-only
```

Siblings that are claimed but have no PR yet name their branch in their
`gh-workflow:claim` comment; `git fetch origin` and `git diff --name-only
origin/<base-branch>...origin/<their-branch>` shows what they've pushed so far.

From all this, write down for yourself: what this stage must deliver, which
interfaces it provides and consumes, which files siblings are touching, and every
authoritative plan change from the comments.

## 3. Check preconditions

Stop and report, without claiming, if any of these fail:

- **The issue is open and is meant to be implemented.** It must not be a
  `plan:tracking` issue; implement its stages instead.
- **Status is `status:ready`.** If it's `status:in-progress`, read the latest
  `gh-workflow:claim` comment. Someone else owns it unless the user explicitly asked
  you to resume, and the claimed branch's worktree exists locally; in that case,
  continue from where it left off. If it's `status:blocked` or
  `status:needs-clarification`, stop.
- **Dependencies are satisfied.** For each issue in `Blocked by`:
  - if `Base` is the default branch: the blocker is closed **and** its PR merged
    (`gh issue view 12 --json state,stateReason`; `stateReason` should be
    `COMPLETED`, and the `gh-workflow:pr` comment's PR should show `MERGED` in
    `gh pr view <pr> --json state`);
  - if `Base: stacked on #12`: #12 has an open PR, whose `headRefName` is your base.

If a label says `status:ready` but a blocker isn't done, trust the dependency check,
not the label, and report the inconsistency.

## 4. Claim the issue

Several agents may run as the same GitHub user, so assignment alone can't tell them
apart. Claim with a unique run id, then verify you won:

```bash
run="$(date +%s)-$RANDOM"
branch="issue-42-<short-slug>"
gh issue edit 42 --add-assignee @me --remove-label status:ready --add-label status:in-progress
gh issue comment 42 --body "<!-- gh-workflow:claim -->
Claimed by agent run \`$run\`. Branch: \`$branch\`."
sleep 5
gh api --paginate repos/{owner}/{repo}/issues/42/comments \
  --jq '[.[] | select(.body | startswith("<!-- gh-workflow:claim -->"))] | first | .body'
```

If the earliest claim comment isn't yours, another agent got there first. Post a short
comment withdrawing your claim, leave the labels as they are, and stop.

## 5. Impact analysis, before writing code

Sketch your intended changes (files, signatures, schemas, config, behavior) and compare
them against the siblings' "Files likely touched", "Interfaces", and open PR diffs.

**Breaking changes are allowed only if approved** (see Breaking changes in the
conventions): the change must be listed in this issue's `## Breaking changes` section,
for this phase, and in the brief's register. Check every change in your sketch against
the conventions' definition of breaking. An unlisted breaking change means stop and ask,
however small it is, and however much it would improve things. Several agents each
"improving" an API on their own is how a redesign turns into a second mess. Equally,
within an expand phase, don't remove the old form; that's the contract stage's job.

Also ask first, before implementing, if your change would:

- change an interface another stage provides or consumes;
- edit files a sibling stage lists or is already changing;
- deviate from the plan in a way another stage would notice;
- make a planned stage unnecessary, or reveal that the plan is wrong.

Post the question on your own issue, and mention the affected issue numbers in it.
Small deviations that affect only your stage don't need permission; record them in a
`gh-workflow:deviation` comment explaining what changed and why, so reviewers and later
agents aren't surprised.

## 6. Set up the worktree

```bash
git fetch origin
repo_name=$(basename "$(git rev-parse --show-toplevel)")
wt="../${repo_name}-worktrees/issue-42"
git worktree add -b "$branch" "$wt" "origin/<base-branch>"
realpath "$wt"
```

Note the absolute path this prints. From here on, every command and file edit targets
the worktree through that path (see "Running in Claude Code" in the conventions).

`<base-branch>` is the default branch, or the blocker's PR branch when stacked. If the
worktree path already exists, inspect it instead of deleting it: it may hold another
agent's unpushed work.

Worktrees share the repository but **not** untracked files. Install dependencies with
the project's usual command (check the README, `package.json`, `Makefile`, etc.). If
the project needs untracked local files such as `.env`, ask rather than copying
secrets around.

Make sure the hooks will run. If `.pre-commit-config.yaml` exists and the pre-commit
framework's hooks aren't installed (`ls "$(git rev-parse --git-common-dir)/hooks"`),
install them:

```bash
pre-commit install --hook-type pre-commit --hook-type pre-push
```

## 7. Implement

- **Stay in scope.** Do what the issue and authoritative comments ask, and no more.
  Refactors, unrelated fixes, and improvements you notice go into follow-up issues
  (`gh issue create`), not this branch. In a parallel setup, scope creep is the main
  source of conflicts between agents.
- **Follow existing patterns** in the codebase, and the implementation notes in the
  issue.
- **Tests follow the Test policy** in the conventions and the issue's Test plan:
  - Protect the rules the Test plan names, at the public API, over every listed input.
  - Extend the existing tests it names before adding new ones. "No new test; extended
    `test_x`" is a good outcome.
  - If the issue carries a **triage test**, use it as given. You may adapt it to the
    code as it now is (a renamed fixture, an import path), but don't narrow it: no
    dropped inputs, no switch from the public API to an internal helper, no weaker
    assertion. If it seems wrong, ask.
  - If the Test plan is thin (no rule, or a rule without inputs), work out the rule
    yourself before writing tests, and record it in a `gh-workflow:deviation` comment.
  - Implement the **Enforcement** line: route every input through the one function or
    type it names, rather than repeating the correction at each input. Add a
    completeness test only if the plan calls for one. If the plan has no Enforcement
    line and the rule spans several
    inputs, check whether it can be enforced in one place (see "Prevent by
    construction" in the conventions); if so, do it and record it as a deviation.
  - If you add no new test, that must be one of the exemptions E1–E5 in the
    conventions, recorded as `No new test: E<n>, <reason>`. "It's a one-line fix" and
    "nobody will revert this" aren't exemptions.
  - Write tests from the rule, not from your patch. The cheapest test that fails before
    your change and passes after it usually just restates the patch.
- **Commit in small, coherent steps.** Follow the repo's message convention (look at
  `git log --oneline -20`). If there isn't one, use `<type>: <summary> (#42)`.

The hooks run on every commit. When one fails, fix the underlying problem. Never use
`--no-verify`, and never edit hook configuration, lint rules, or test thresholds to
make your change pass. Those checks exist to catch exactly what you're about to ship.
If a formatter hook rewrites files, stage the changes and commit again.

If a hook fails on code you didn't touch, the baseline is red, and you can't commit past
it without bypassing it. Don't fix unrelated code on this branch, and don't bypass the
hook. Stop and report: the plan needs a get-to-green stage (or the existing one hasn't
merged yet). Push your commits so far if there are any, so the work isn't lost.

The only exception is a get-to-green stage whose acceptance criteria explicitly list
tests or checks to quarantine: quarantine exactly those, each marked with a link to its
follow-up issue.

## 8. Verify

Go through the acceptance criteria one by one and confirm each with evidence: a test
that runs, a command whose output you checked, or a specific line in the diff. Run the
full test suite, not only your new tests.

Then show that the tests protect the rule, not just your patch:

- **Variant check.** Break the rule the way the Test plan's variant check describes
  (or, if it names none, another plausible way: undo the fix for a different input,
  introduce the same flaw in a neighboring place). Confirm the tests fail. Revert. Do it
  in the worktree and make sure nothing of the variant is left behind
  (`git -C <worktree> status`, `git -C <worktree> diff`).
- **Mutation testing**, if the project has it configured: run it on the files you
  changed. Each new or extended test should kill at least one mutant that no other test
  kills. If one doesn't, it adds nothing the suite didn't have; fold it into an existing
  test or remove it.

Record what you did for both; the PR body reports it.

Run the push-stage checks now, so the push itself doesn't fail later. With the
pre-commit framework, scope them to your changes:

```bash
pre-commit run --hook-stage pre-push --from-ref "origin/<base-branch>" --to-ref HEAD
```

With other hook setups, run the commands the pre-push hook runs.

## 9. Review

Review with fresh eyes. You wrote this code, so you share its blind spots. There are two
reviews, run as separate subagents. They can run in parallel.

### Code review

Delegate the code review to a subagent, which starts with a fresh context and none of
your assumptions:

- **If the `gh-code-reviewer` subagent is installed**, invoke it with the issue number,
  the base branch, the worktree's absolute path, and the absolute path of
  `<gh-workflow>/review-brief.md`, which holds its instructions.
- **Otherwise**, use the general-purpose subagent: tell it to read that brief and
  follow it, give it the same inputs, and tell it to stay read-only.

Don't summarize the change for the reviewer or explain your intent. It should judge
the diff against the issue, the way a human reviewer would. Only if no subagent can be
started, review yourself, strictly following the brief, starting from
`git -C <worktree> diff origin/<base-branch>...HEAD` rather than from memory.

### Patch-blind test review

The code reviewer sees your patch, so it judges your tests with the same framing you
had. The test reviewer doesn't: it gets the issue's rules and the test changes only,
and judges what the tests would catch.

- **If the `gh-test-reviewer` subagent is installed**, invoke it with the issue number,
  the base branch, the worktree's absolute path, and the list of test files you changed
  (`git -C <worktree> diff --name-only origin/<base-branch>...HEAD`, filtered to test
  paths), and the absolute path of `<gh-workflow>/test-review-brief.md`, which holds
  its instructions.
- **Otherwise**, use the general-purpose subagent: tell it to read that brief and
  follow it, and give it the same inputs.

Don't describe the fix, the source diff, or your reasoning to it. That's the point. If no
subagent can be started, do the review yourself following the brief, and say in the
review summary that the test review wasn't independent.

### Handling findings

Handle each finding from either review by category:

| Finding | Action |
|---|---|
| Bug, security issue, unmet acceptance criterion, plan violation, missing test | Fix |
| Test doesn't protect the rule (wrong level, missing inputs, mirrors the patch, misses the variant) | Fix |
| Valid improvement within this issue's scope | Fix |
| Valid but outside this issue's scope | Open a follow-up issue and link it |
| You disagree with it | Keep the code; record the reasoning |

After fixing, re-verify (step 8) and run again whichever reviews had findings. Stop after **three rounds**. If
must-fix findings remain after three rounds, the problem is probably in the design,
not the details: ask, rather than continuing to patch.

Post the summary on the issue (`gh-workflow:review`): rounds of each review, what was
fixed, the test reviewer's verdict on which rules are protected, follow-up issues
created, and disagreements with their reasoning. The PR body reuses it.

## 10. Notify affected issues

For every sibling issue your work affects (a changed interface, a shared file, a plan
deviation), post a `gh-workflow:impact` comment on **that** issue saying what changed,
where, and what the other stage needs to do differently. Agents working on those
stages read comments before starting, which is how they find out.

## 11. Sync with the base and push

Other agents have probably merged things while you worked.

```bash
git fetch origin
git rebase "origin/<base-branch>"
```

Resolve conflicts carefully. If a conflict is in code another stage owns and you aren't
sure how its intent and yours combine, abort the rebase (`git rebase --abort`) and ask.
After a rebase that changed anything, rerun the tests and the push-stage checks.

```bash
git push -u origin "$branch"                       # first push
git push --force-with-lease origin "$branch"       # after rebasing an already-pushed branch
```

If the pre-push hook fails, fix and push again. Never bypass it.

## 12. Open the PR

Write the body from the PR body template in `<gh-workflow>/templates.md` to a file, then:

```bash
gh pr create --base "<base-branch>" --head "$branch" \
  --title "<issue title without the [Stage n/m] prefix> (#42)" --body-file pr-body.md
```

Closing keywords only work for PRs targeting the default branch. Use `Closes #42` when
the base is the default branch. When stacked, write `Part of #42` instead; gh-land
closes the issue when the stack merges. Never reference the tracking issue with a
closing keyword, or the first stage to merge will close the whole plan.

Open as a draft (`--draft`) only if the user or the repo's conventions ask for it.

## 13. Get CI green

```bash
gh pr checks <pr> --watch --fail-fast
```

If no checks are reported yet, wait about thirty seconds and try again; CI can take a
moment to register. When a check fails:

```bash
gh run list --branch "$branch" --limit 5
gh run view <run-id> --log-failed
```

Fix the cause, commit, push, and watch again. If a failure looks flaky (unrelated to
your change, passes locally, a timeout or a network error), rerun it once with
`gh run rerun <run-id> --failed`. A second failure isn't flaky. Stop after **three**
fix attempts and report what's failing and what you tried.

## 14. Bookkeeping and report

```bash
gh issue comment 42 --body "<!-- gh-workflow:pr -->
PR opened: <pr-url>"
gh issue edit 42 --remove-label status:in-progress --add-label status:in-review
```

If there's a tracking issue, add the PR link to that stage's line under its Status
section. Leave the worktree in place: review feedback will need it. gh-land removes it
after merge.

Finish with the report described in the conventions.

## When to stop

Stopping with a clear report is a good outcome; pushing on with guesses is not. Stop
(and in autonomous mode, set `status:needs-clarification` with a question comment)
when:

- a precondition in step 3 fails, or another agent won the claim;
- the impact analysis finds an unresolved cross-stage question;
- the acceptance criteria are ambiguous or contradict each other or the code;
- either review still has must-fix findings after three rounds;
- a rebase conflict involves another stage's intent;
- CI is still red after three fix attempts.

When you stop after claiming, leave the worktree and branch in place (push the branch
if it has commits, so the work isn't lost) and say in the report exactly where you
stopped.
