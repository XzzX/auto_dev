# ADR template

Read at step 8 of gh-architect, only when the user wants ADRs.

**Where it goes.** Put each ADR's full text in the brief's Design doc changes section
inside a `<details>` block, and add a sequencing constraint: "the first stage adds these
ADRs as files." Don't commit them yourself.

One ADR per significant decision. Keep each one short: a reader should understand the
decision and its reasons in two minutes. Follow the repository's existing ADR format and
numbering if it has one; otherwise use this.

File name: `docs/adr/NNNN-<short-slug>.md`, numbered after the highest existing ADR.

~~~markdown
# NNNN. <Decision as a short statement, e.g. "Centralize retries in an HTTP client wrapper">

Date: <YYYY-MM-DD>
Status: Accepted

## Context
<The forces at play: the problem, the evidence, the constraints. Neutral in tone;
someone who disagrees with the decision should agree this section is fair.>

## Decision
<What we will do, in active voice: "We will ...".>

## Alternatives considered
- <Option>: <why it was rejected>

## Consequences
<What becomes easier, what becomes harder, what breaks and how it's migrated, and
what we're accepting as a cost.>
~~~

Don't reference plans, stages or briefs: they're local and deleted when done. The ADR
must stand on its own.

If a later decision replaces this one, don't edit it: write a new ADR and change this
one's status to `Superseded by NNNN`, and make sure the living design doc follows the
new decision.
