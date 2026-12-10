# auto_dev

A development workflow for Claude Code: skills that turn bugs, features and architecture
problems into planned, parallelizable stages, implement them in isolated git worktrees,
review them, and land them as pull requests.

Coordination happens on your machine. GitHub only sees the result: branches and pull
requests. Agents don't take instructions from issue or comment text, which closes the
main way an outsider could steer them.

## The skills

| Skill | Does |
|---|---|
| `gh-bug` | Reproduces a bug, finds the root cause and the rule it breaks, searches the repository for other instances of the rule and probes them, writes a rule-level regression test, and writes a one-stage plan or a brief |
| `gh-audit` | Finds and proves defects with blind subagents and a public-API reproducer per candidate, and groups the confirmed bugs by rule in a local report; each group goes to `gh-bug`. Three modes: broad (many rules at once: silent failures, wrong cache keys, rules implemented twice, lossy round trips, leaks, broken advertised features, packaging), rule (every instance of one rule, e.g. when gh-bug's search overflows), and tests (how well a test suite protects its rules). Files GitHub issues only when you ask. Only runs when you invoke it |
| `gh-feature` | Turns a feature idea into an approved brief: behavior, non-goals, public API, rollout |
| `gh-architect` | Diagnoses a struggling codebase, traces symptoms to root causes, and decides a redesign (including approved breaking changes) with you |
| `gh-deepen` | Scans for shallow modules worth deepening, presents ranked candidates, designs the one you pick twice, and writes a refactor brief, or records a rejection as a deliberate choice. Only runs when you invoke it |
| `gh-design-doc` | Brings the living design doc (`ARCHITECTURE.md`) up to the current code, or writes its first version: a blind subagent maps the code, every name, invariant, rule and deliberate choice in the doc is checked against it, and you approve a short draft that lands as a one-stage plan. Rules the code no longer keeps go to `gh-bug` or `gh-architect`, not into the doc. Only runs when you invoke it |
| `gh-plan` | Splits an approved brief into stages with dependencies and parallelism |
| `gh-implement` | Implements one stage in a worktree, then, in a second session (`--resume-at review`), runs a code review and a patch-blind test review and opens the PR |
| `gh-land` | Handles review feedback, merges when authorized, unblocks dependent stages, cleans up |

```
gh-audit ──► report ──(you pick a group)──► gh-bug <audit>/<group>
gh-bug ──────┬─(one PR)──► one-stage plan ──────────► gh-implement ──► gh-land
             ├─(several PRs)──► brief ──► gh-plan ──► gh-implement ──► gh-land
             ├─(systemic)──► gh-architect
             └─(search overflows)──► gh-audit (rule mode) ──► report
gh-feature ──┬──────────► brief ──► gh-plan ──► gh-implement ──► gh-land
             └─(breaking)──► gh-architect ──► brief ──► gh-plan
gh-deepen ───┬─(refactor)──► brief ──► gh-plan
             └─(public API breaks)──► gh-architect
gh-design-doc ──► one-stage plan (doc only) ──► gh-implement ──► gh-land
```

`gh-deepen` is inspired by Matt Pocock's
[improve-codebase-architecture](https://github.com/mattpocock/skills/blob/main/skills/engineering/improve-codebase-architecture/SKILL.md)
skill, adapted to this workflow: a text report instead of HTML, no separate glossary,
and rejected candidates recorded in the design doc's "Deliberate choices" section.

The design doc's shape (bird's eye view, code map with its invariants, cross-cutting
concerns) follows matklad's essay
[ARCHITECTURE.md](https://matklad.github.io/2021/02/06/ARCHITECTURE.md.html): short,
coarse, and revisited a couple of times a year with `gh-design-doc` rather than kept in
sync line by line.

## Where things live

| What | Where |
|---|---|
| Briefs, plans, stages, audits, claims, status, notes between agents | Local: `.gh-workflow/` at the root of your clone (git-ignored, shared by all its worktrees, never pushed) |
| Code, tests, and one living design doc (`ARCHITECTURE.md`) | The repository: only what is true now |
| Why each change was made, reviews, test evidence | The PR body |
| Finished briefs and audit reports | Optional private archive outside the repository (below) |

Plans are deleted when their last stage lands; the PRs are the record. Before deleting
a plan or audit, the skills copy its brief or report to your archive, if you set one
up: the full reasoning (evidence, alternatives, constraints, dismissed candidates) that
a PR body only summarizes.

The design doc describes the current design only and is updated in the same PR that
changes it. ADRs are written only when you ask for one.

**All agents working on one plan must run on the same machine, in the same clone.** A
fresh clone, another machine, or an ephemeral cloud session starts with empty state.

## Install

Requires the [Claude Code](https://code.claude.com) CLI and the `gh` CLI, logged in.

**For all your projects**, symlink into `~/.claude`. Pin a reviewed version rather than
following a branch, since these files steer agents in every project:

```bash
git checkout <tag>
mkdir -p ~/.claude/skills ~/.claude/agents
ln -s "$PWD/.claude/gh-workflow" ~/.claude/gh-workflow
for s in .claude/skills/gh-*; do ln -s "$PWD/$s" ~/.claude/skills/; done
for a in .claude/agents/gh-*.md; do ln -s "$PWD/$a" ~/.claude/agents/; done
```

If you installed an earlier version, remove links to skills that no longer exist
(gh-hunt is now gh-audit's rule mode), and move any open hunt into the audits folder:

```bash
rm -f ~/.claude/skills/gh-implement-issue ~/.claude/skills/gh-hunt
```

```bash
mkdir -p .gh-workflow/audits
for d in .gh-workflow/hunts/*/; do
  n="$(basename "$d")"; mv "$d" ".gh-workflow/audits/$n"
  mv ".gh-workflow/audits/$n/inventory.md" ".gh-workflow/audits/$n/report.md"
done
```

**For one project**, copy the three directories into that project's `.claude/`.

Install all of it: the skills depend on `gh-workflow/` and on each other.

### Guard hook

Reading code is the largest cost of a run. `gh-workflow/scripts/guard-reads.sh` is a
`PreToolUse` hook that rejects reads of source files (`.py`, `.ts`, `.js`, `.md` and
similar) that would fill the context, and tells the agent how to narrow them:

- Bash: `cat` over 300 lines; `sed -n` ranges, `head` or `tail -n` over 120 lines;
- Read: a `limit` over 120 lines, or no `limit` and over 300 lines.

Output into a file or a filter is allowed, and so are files under `.gh-workflow/` and
`.claude/`. It fails open (unparseable input, no `python3`). Install it in your own
`~/.claude/settings.json`; it then applies to all your sessions:

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash|Read",
        "hooks": [{ "type": "command", "command": "~/.claude/gh-workflow/scripts/guard-reads.sh" }] }
    ]
  }
}
```

`GW_GUARD_READS=off` in the environment switches it off. Tests:
`bash tests/test-guard-reads.sh`.

### Per repository

Git-ignore the workflow's state directory, and commit that line:

```bash
printf '/.gh-workflow/\n' >> .gitignore
```

Tell the agents whose PR reviews they may act on, one GitHub login per line. Without
this file, they act on no review feedback. Run this at the root of your clone:

```bash
mkdir -p .gh-workflow
printf '%s\n' <your-login> <teammate-login> > .gh-workflow/allowlist
```

`git clean -x` deletes the directory.

Optionally, choose a private archive directory outside every repository for finished
briefs and audit reports, and tell the agents where it is. One archive can serve all
your projects; making it a git repository gives it history (agents commit to it but
never push):

```bash
mkdir -p ~/gh-workflow-archive
printf '%s\n' ~/gh-workflow-archive > .gh-workflow/archive
```

Each repository gets a folder in it, with one folder per plan or audit
named `<date>-<slug>`, a metadata header on each brief and report (type, PRs, changed
areas, rules), and a generated `INDEX.md`. From code to its reasoning: `git blame` →
PR → the `Plan:` line in its body → `plans/*-<plan>/brief.md`. To search, grep the
headers, e.g. `grep -l 'breaking: yes' */plans/*/brief.md`. Details in
`.claude/gh-workflow/archive.md`.

If you used an earlier version, move the old state out of `.git`:

```bash
mv "$(git rev-parse --git-common-dir)/gh-workflow" .gh-workflow
```

Add this line to the project's `CLAUDE.md`, so readers don't mistake old material for
the current design:

```
Only ARCHITECTURE.md and the code describe the current design.
```

Knowledge about the repository belongs there too, not in the skills. To write a first
`ARCHITECTURE.md`, or to bring an existing one up to date, run `/gh-design-doc`. Its
`## Boundaries and rules` section (where input enters or state leaves, the routes across
each, the kinds of input, and each rule with the place that enforces it) is where
gh-bug and gh-audit start their search, and every bug fix adds what it learned. Seeding
it with what you already know makes the first investigations better. Coding pitfalls go
in `CLAUDE.md`.

## Use

```
/gh-bug <description, error, or issue number>     /gh-plan <plan>
/gh-bug <audit>/<group>                           /gh-audit <scope> | rule <rule> | <audit>
/gh-feature <description>                         /gh-implement <plan>/<stage> | <plan>
                                                  /gh-implement <plan>/<stage> --resume-at review
/gh-architect <scope>                             /gh-land <PR number> | <plan>/<stage> | <plan>
/gh-deepen [area]                                 /gh-audit tests <test-dir>
/gh-design-doc [section or area]
```

Entry skills (`gh-bug`, `gh-audit`, `gh-feature`, `gh-architect`, `gh-deepen`,
`gh-design-doc`) are meant
to run interactively: they need your decisions, and only you can approve a brief.
Implementation can run headless, one session per ready stage; each session claims the
next ready stage of the plan and builds it. Its report names the stage; the review, the
PR and CI then run in a second session:

```bash
claude -p "/gh-implement rate-limit"
```

```bash
claude -p "/gh-implement rate-limit/02 --resume-at review"
```

Merging needs an explicit go-ahead from you, and an approving review from an
allowlisted login on the exact commit being merged.

Run each skill in a fresh context: `/clear` between skills, and between the two
phases of gh-implement (`/gh-implement <stage>`, `/clear`,
`/gh-implement <stage> --resume-at review`, `/clear`, `/gh-land`). Everything a skill needs to resume is in `.gh-workflow/` and
on GitHub, and every earlier tool result left in the context is sent again on every
later call. Each skill's final report reminds you.

## Limits

The skills' safeguards (see "Trust model" in `.claude/gh-workflow/conventions.md`,
`.claude/gh-workflow/running-code.md` and `.claude/gh-workflow/github.md`) are
instructions to the model, not enforcement. Before running agents unattended, add what
enforces them:

- **A dedicated bot account** with a fine-grained token for this one repository:
  contents and pull requests read/write, no workflow, admin, or gist permissions.
- **Branch protection** on the default branch: pull requests required; at least one
  approval, with stale approvals dismissed on new commits and approval of the most
  recent push required; required status checks, including a job that runs the
  repository's hooks (e.g. `pre-commit run --all-files`), so skipped hooks turn CI red;
  force-pushes and deletion blocked; no bypass, administrators included; CODEOWNERS for
  `.github/`, `.claude/`, hook and lint configuration, `CLAUDE.md` and `AGENTS.md`.
  (On a private repository this needs a paid GitHub plan.)
- **A sandbox or container** with limited network egress, and the token stored where
  project code can't read it. Agents hide credentials from builds and tests, but that
  only stops accidents and the simplest theft: pre-push hooks still run with
  credentials, and malicious code can read any file the agent can.

## Changing the skills

Every word in the skills is read by agents on every run, and more rules are followed
less reliably. `tests/check-word-budget.sh` (run in CI) caps the total and each
`SKILL.md`; the limits only go down. A change that needs more words removes some
elsewhere. Enforce in a script or hook what can be enforced there, instead of in prose.
`tests/check-references.py` checks that every `"<section>" in <file>` reference names a
section that exists.
