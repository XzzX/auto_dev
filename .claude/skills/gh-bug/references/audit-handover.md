# Handing over to a rule-mode audit (gh-bug step 6)

Read when the search overflows and the user agrees to an audit of the rule. Read
"Audits" in `plans.md` and "`seed.md`" in `templates/audit.md` (both in `<gh-workflow>`).

1. Agree an audit slug with the user and validate it ("Local state" in `conventions.md`;
   it must not exist under `<state>/audits/`).
2. Write `<state>/audits/<audit>/seed.md` from the template: rule, reproducer verbatim,
   root cause, consumers, probe result, baseline.
3. Copy the reproducer and probe into `<state>/audits/<audit>/repro/`.
4. Tell the user to run `/gh-audit <audit>` (after `/clear`), and go to step 11. Never
   start gh-audit yourself.
