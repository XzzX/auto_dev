# Deciding the level of a change

Part of the gh-workflow conventions (`conventions.md`, same directory).

Every entry skill has to decide, before anything is planned, at what level a bug is
fixed or a feature is built: a small change where it's needed, or a larger change to
the structure. They all use this one scale, so the same situation gets the same answer
whichever skill meets it.

## The scale

1. **Local**: change each place where it's needed. For a bug, the same correction at
   every instance the search found; for a feature, the behavior added where it's used,
   following existing patterns.
2. **One place**: a function, method or module owns the rule or the behavior, and every
   input or caller goes through it. If the original value must be kept (stored,
   hashed, shown back), the one place applies where the value is used, not where it
   enters.
3. **By construction**: a validated type or field (only if the project already uses
   them), a schema, the type checker, or a lint rule, so that getting it wrong fails at
   assignment or in the build. Never add a framework for one rule.
4. **Restructure**: responsibilities move or an abstraction changes, because 2 and 3
   would only work by bending the design. That is a design decision with its own options
   and migration, and it belongs to gh-architect. (gh-deepen makes that decision itself
   for one module whose interface is used only inside the repository; see that skill.)

Levels 2 and 3 are preferred when a rule spans several inputs: a correction repeated at
each input leaves the rule to discipline, and the next input added has the same bug.

## Weighing the options

For every level that could work, write down briefly:

- **What changes**: files and modules, roughly how many places.
- **Coverage now**: which instances or callers it reaches.
- **Coverage later**: whether an input or caller added later gets it right without
  anyone remembering the rule.
- **Test target**: the contract of the one place (levels 2 and 3, see "Test the one
  place" in `testing.md`) or every entry point (level 1).
- **Size**: one PR or several.
- **Breaking changes**: anything in the definition in `plans.md`. A breaking change
  doesn't by itself mean level 4; it means a register entry and a migration strategy.
- **Risks**: what could go wrong, and what would be hard to undo.
- **Fit**: conflicts with the living design doc or its Deliberate choices. An option
  that contradicts an entry is only valid if that entry's reason no longer holds; say
  so.

Skip a level that can't work, with a one-line reason.

## Recommending

Recommend the lowest level that also gets future inputs and callers right; usually that
is 2.

- **Level 1** only when the places are few, new ones of that kind are rarely added, and
  a miss would be visible and mild (the same criteria as for completeness tests).
- **Level 3** when the project already has the mechanism.
- **Level 4** when 2 and 3 would only work by bending the design. Then the entry skill
  stops deciding and hands over to gh-architect with a draft brief (`Status: proposed`,
  `Type: architecture`, Decision "To be decided with gh-architect.").

## Asking and recording

- **Interactive**: show the user the options side by side (a short list or table), with
  your recommendation and why, and let them choose.
- **Autonomous**: take the recommendation, and record the other options with their
  trade-offs, so the user sees them when approving the brief.

The brief records the outcome: `Level: <1–4>` and the approach in its Decision section,
the other levels with their trade-offs in Alternatives considered. Stages carry it on
their Test plan's Enforcement line.

gh-hunt only proposes a level per group, in the inventory; the choice is made when
gh-bug takes the group.
