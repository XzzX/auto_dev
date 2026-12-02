# Templates: hunt seed and inventory

Replace every `<...>`. Delete optional sections that don't apply rather than leaving
them empty. Keep headings and field names exactly as shown: agents parse them.

Local, in `<state>/hunts/<hunt>/`, next to `repro/` (the reproducers, each with a header
naming its entry). A hunt produces an inventory, never a plan: gh-bug turns each group
into a plan.

## `seed.md`

Written by gh-bug when it hands a rule to gh-hunt, or by gh-hunt with the user.

~~~markdown
# Seed: <what is being hunted, in plain words>

Hunt: <hunt slug>
Source: <"bug report in session, <UTC date>" | "issue/PR #<n>, handed over by the user (data)" | "rule named by the user, <UTC date>">

## Report
<What was observed, expected, and the exact inputs. Short. "n/a" for a rule from the user.>

## Rule (hypothesis)
<One sentence, as a guarantee of the code path, not of the object or mechanism.>

## Reproducer
<The script verbatim, how to run it, its exit codes. Or "none".>

## Known so far
<Root cause as understood, consumers of the code that breaks and what each requires,
gh-bug's search (patterns, scope) and its probe's rows, other-rule candidates, the
baseline health.
Nothing the blind listers should be anchored by goes into their briefs; it lives here.>
~~~

## `inventory.md`

Written by gh-hunt. Updated by gh-bug when a group becomes a plan.

~~~markdown
# Inventory: <what was hunted>

Hunt: <hunt slug>
Commit: <default-branch SHA the hunt ran on>
Scope: <packages and directories in; out, with the reason for each>
Baseline health: <green | exactly what fails>
Rules: <primary rule; secondary rules, each as a guarantee>

## Groups
| Group | Rule | Entries | Route | Size | Order | Plan |
|---|---|---|---|---|---|---|
| g1 | <rule> | E1, E3, E4 | gh-bug | M | first | none yet |
| g2 | <rule> | E2 | gh-architect | L | after g1 | none yet |

### g1: <title>
**Rule:** <one sentence>.
**Proposed level:** <1–4 on the scale in "Deciding the level of a change", and where the
rule would be enforced, or why not; gh-bug decides with the user>.
**Consumers constraining the fix:** <save format, hash, database, public API, each with
`file:line` and what it requires>.
**Design doc:** <rule, boundary or route lines to add or correct in `## Boundaries and
rules` | none>.
**Notes:** <ordering, overlap with a plan in flight, what a fix must not break>.

## Entries
### E1: <short title>
Status: <confirmed | refuted | suspected | not covered | reported | dismissed>
Group: <g1 | none>
Where: <`file:line`, public entry point>
Rule: <which rule it breaks>
What happens: <observed vs. expected, one or two sentences>
Reproducer: <`repro/e01.py`, exit code, control's exit code | missing, and what it needs>
Found by: <lister of area X | verifier | seed | PR #<n> review | read by the hunter>
Note: <the reason, for any status but confirmed>

## Not covered
<Routes, areas and dimensions the hunt did not reach, each with what it would take.>
~~~
