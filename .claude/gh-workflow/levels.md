# Deciding the level of a change

Every entry skill decides, before planning, at what level a bug is fixed or a feature
built, on this one scale, so the same situation gets the same answer in every skill.

## The scale

1. **Local**: change each place where needed (a bug: the same correction at every
   instance found; a feature: added where it's used, following existing patterns).
2. **One place**: a function, method or module owns the rule or behavior, and every
   input or caller goes through it. If the original value must be kept (stored, hashed,
   shown back), it applies where the value is used, not where it enters.
3. **By construction**: a validated type or field (only if the project already uses
   them), a schema, the type checker or a lint rule, so a mistake fails at assignment or
   in the build. Never add a framework for one rule.
4. **Restructure**: responsibilities move or an abstraction changes, because 2 and 3
   would bend the design. A design decision with its own options and migration: it
   belongs to gh-architect (gh-deepen makes it itself for one module whose interface is
   used only inside the repository).

Prefer 2 or 3 when a rule spans several inputs: a repeated correction leaves the rule to
discipline, and the next input added has the same bug.

## Weighing the options

For every level that could work, briefly:

- **What changes**: files, modules, roughly how many places.
- **Coverage now**: which instances or callers it reaches.
- **Coverage later**: whether a later input or caller gets it right without anyone
  remembering the rule.
- **Test target**: the one place's contract (levels 2–3, "Test the one place" in
  `testing.md`) or every entry point (level 1).
- **Size**: one PR or several.
- **Breaking changes** (as defined in `plans.md`): not by itself level 4; a register
  entry and a migration strategy.
- **Risks**: what could go wrong, what would be hard to undo.
- **Fit**: conflicts with the design doc or its Deliberate choices; contradicting an
  entry is valid only if its reason no longer holds (say so).

Skip a level that can't work, with a one-line reason.

## Recommending

Recommend the lowest level that also gets future inputs right; usually 2.

- **Level 1** only when the places are few, new ones are rare, and a miss would be
  visible and mild (as for completeness tests).
- **Level 3** when the project already has the mechanism.
- **Level 4** when 2 and 3 would bend the design: hand over to gh-architect with a
  draft brief (`Status: proposed`, `Type: architecture`, Decision "To be decided with
  gh-architect.").

## Asking and recording

- **Interactive**: show the options side by side with your recommendation and why; the
  user chooses.
- **Autonomous**: take the recommendation; record the others with their trade-offs for
  the user's approval.

The brief records `Level: <1–4>` and the approach in Decision, the other levels in
Alternatives considered; stages carry it on the Test plan's Enforcement line. gh-audit
only proposes a level per group; gh-bug decides when it takes the group.
