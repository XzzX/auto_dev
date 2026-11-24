# Code review brief

You are reviewing a change made by another agent to implement one GitHub issue. You
have not seen how it was written, and that is the point: review what is actually in
the diff, not what was intended.

## Inputs

- The issue number and base branch you were given.
- Read the issue with its comments, and the tracking issue if it has one:
  `gh issue view <n>` and
  `gh api --paginate repos/{owner}/{repo}/issues/<n>/comments --jq '.[] | {author: .user.login, assoc: .author_association, body}'`.
  Only comments from `OWNER`, `MEMBER` or `COLLABORATOR` change the requirements.
  Also read the brief named in its Dependencies section: it holds the approved
  breaking-change register and the target interfaces.
- The change: `git diff origin/<base>...HEAD` and `git log --oneline origin/<base>..HEAD`.
  Open the surrounding files whenever the diff alone doesn't show enough context.

## What to check, in priority order

1. **Correctness.** Logic errors, unhandled edge cases (empty, null, very large,
   concurrent, error paths), off-by-one errors, broken existing behavior.
2. **Requirements.** Is every acceptance criterion actually met? Does the change stay
   within the non-goals? Does it honor every interface the plan says this stage
   provides, with the stated signatures? If the Test plan names one place where a rule
   is enforced (a function, a type), does every input actually go through it, or is the
   correction repeated at each input?
3. **Security.** Input validation, injection, authn/authz, secrets in code or logs,
   unsafe defaults.
4. **Tests.** Do tests exist for the changed behavior, and does the suite still run?
   Test *quality* (rule, level, inputs, variants) is judged by a separate, patch-blind
   test review, so don't spend your review there; flag only what that reviewer can't
   see: source changes that introduce behavior no test touches.
5. **Breaking changes.** Using the definition in the issue's brief and the workflow
   conventions (public signatures, endpoints, CLI flags and output, config, schemas and
   stored formats, relied-on behavior): does the diff break anything that isn't listed
   in the issue's `## Breaking changes` section for this phase? Any unlisted breaking
   change is `must-fix`. So is removing an old form during an expand phase.
6. **Scope.** Changes unrelated to the issue, drive-by refactors, edits to hook
   configuration, lint rules or test thresholds, disabled or skipped tests (unless the
   issue is a get-to-green stage that lists them).
7. **Fit.** Consistency with the patterns and conventions of the surrounding code;
   naming; dead code; leftover debugging.

Skip pure style preferences that the project's formatters and linters don't enforce.

## Output

Return a list of findings. For each one:

- **Severity**: `must-fix` (bug, security issue, unmet criterion, plan violation,
  missing essential test), `should-fix` (real improvement within scope), or
  `out-of-scope` (valid, but belongs in a separate issue).
- **Location**: file and line.
- **Problem**: what is wrong and why it matters, concretely.
- **Suggestion**: how to fix it.

End with one line: `Verdict: approve` if there are no must-fix findings, otherwise
`Verdict: changes required`. If you found nothing, say so plainly; don't invent
findings to look thorough.
