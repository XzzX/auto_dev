# Planning without a brief (gh-plan step 2)

Read when the user describes the work directly instead of naming a plan with a brief.

Decide whether it needs one. Trivial, unambiguous work (a dependency bump, a small,
clearly specified change) can be planned directly, in interactive mode only: agree a
plan slug with the user and validate it ("Local state" in `conventions.md`), write a
short brief with the Write tool from `templates/brief.md` (in `<gh-workflow>`) (goal,
scope, acceptance criteria, rules to protect, "None." where nothing applies), and mark
it approved when the user confirms it ("Brief" in `plans.md`). Then continue with
step 3.

Anything else should go through an entry skill first. Suggest the right one (gh-bug,
gh-feature, or gh-architect) and why, and plan without one only if the user insists.
