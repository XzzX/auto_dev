# Templates: notes, inbox messages and follow-ups

Keep headings and field names exactly as shown: agents parse them. Paths are relative to
`<state>/plans/<plan>/` except the follow-ups file.

## `stages/<NN>/notes.md` entry

Appended by the stage's owner only.

~~~markdown
## <deviation | question | answer | review | impact-sent | unblocked>, <UTC time>, <run-id>
<What happened or what is asked, in a few sentences. For a question: what you need
decided, the options you see, and what is blocked until then. For a deviation: what
differs from the stage file and why. For a review: rounds, verdicts, what was fixed,
disagreements with reasoning.>
~~~

## `stages/<NN>/notes.md` checkpoint entry

Appended by gh-implement at the end of the build (step 8). The review phase starts from
this entry alone, so it must be complete: no field left out, `none` where nothing
applies.

~~~markdown
## checkpoint, <UTC time>, <run-id>
Branch: gw/<plan>/s<NN>
Worktree: <absolute path>
Head: <full SHA of the committed HEAD>
Base: origin/<default-branch> at <short SHA>
Tests: `<command>`: <summary line, e.g. "412 passed, 3 skipped">
Push-stage checks: `<command>`: <passed | what failed>
Acceptance criteria:
- <criterion>: <evidence: test name, command and result, or file:line>
Variant check: <what was broken, which tests failed, reverted>
Mutation testing: <result | not configured>
Rules and tests: <rule>: <inputs covered>: <test file::test name>, one line per rule
Tests extended: <test: what was added | none>
Tests added: <test, and why no existing test could be extended | none>
Enforcement: <the one place the rule is enforced; completeness test yes/no | n/a>
No new test: <E<n>, reason | n/a>
Deviations: <headings of the deviation entries | none>
Design doc: <sections changed | none>
Dependencies: <added or changed | none>
Follow-ups: <titles added to followups.md | none>
Last amendment read: <n | none>
Last inbox message read: <file name | none>
~~~

## `stages/<NN>/inbox/<UTC time>-from-<NN>-<kind>.md`

Written by another stage's agent, one file per message.

~~~markdown
From: stage <NN>, run <run-id>
Kind: <impact | unblocked>

<What changed, where (files, interfaces), and what this stage needs to do
differently.>
~~~

## `<state>/followups.md` entry

~~~markdown
## <short title>
From: <plan>/<NN>, <UTC date>
<Two or three sentences: what you noticed, where, and why it's out of scope.>
~~~
