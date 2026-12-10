# Handing over to gh-hunt (gh-bug step 6)

Read when the search overflows and the user agrees to a hunt. Read "Hunts" in
`plans.md` and the `seed.md` part of `templates/hunt.md` (both in `<gh-workflow>`).

1. Agree a hunt slug with the user and validate it ("Local state" in `conventions.md`;
   it must not exist under `<state>/hunts/`).
2. Write `<state>/hunts/<hunt>/seed.md` from the template with the Write tool: rule,
   reproducer verbatim, root cause, consumers, probe result, baseline.
3. Copy the reproducer and probe into `<state>/hunts/<hunt>/repro/`.
4. Tell the user to run `/gh-hunt <hunt>` (after `/clear`), and go to step 11. Never
   start gh-hunt yourself.
