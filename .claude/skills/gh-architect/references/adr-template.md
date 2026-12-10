# ADR template

Put each ADR's full text in the brief's Design doc changes inside a `<details>` block,
with the sequencing constraint "the first stage adds these ADRs as files"; don't commit
them yourself. One short ADR per significant decision (two minutes to read). Use the
repository's ADR format and numbering if it has one; otherwise
`docs/adr/NNNN-<short-slug>.md` and this:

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

No references to plans, stages or briefs (local, deleted when done). A later decision
gets a new ADR; the old one's status becomes `Superseded by NNNN`, and the design doc
follows the new one.
