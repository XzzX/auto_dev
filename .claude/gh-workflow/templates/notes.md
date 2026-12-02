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
