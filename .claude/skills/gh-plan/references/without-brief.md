# Planning without a brief (gh-plan step 2)

Only trivial, unambiguous work (a dependency bump, a small clearly specified change) is
planned without an entry skill, and only interactively: agree and validate a slug, write
a short brief from `templates/brief.md` (goal, scope, acceptance criteria, rules to
protect, "None." elsewhere), mark it approved when the user confirms ("Brief" in
`plans.md`), and continue with step 3.

Anything else goes through gh-bug, gh-feature or gh-architect first: suggest which and
why, and plan without one only if the user insists.
