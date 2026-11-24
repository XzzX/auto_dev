# auto_dev

A GitHub-issue-based development workflow for Claude Code: skills that turn bugs,
features and architecture problems into planned, parallelizable GitHub issues, implement
them in isolated git worktrees, review them, and land them.

## The skills

| Skill | Does |
|---|---|
| `gh-bug` | Reproduces a bug, finds the root cause and the rule it breaks, writes a rule-level regression test, and files a stage issue or a brief |
| `gh-feature` | Turns a feature idea into an approved brief: behavior, non-goals, public API, rollout |
| `gh-architect` | Diagnoses a struggling codebase, traces symptoms to root causes, and decides a redesign (including approved breaking changes) with you |
| `gh-plan` | Splits an approved brief into stage issues with dependencies and parallelism |
| `gh-implement-issue` | Implements one stage in a worktree, with code review and a patch-blind test review, and opens the PR |
| `gh-land` | Handles review feedback, merges when authorized, unblocks dependent stages, cleans up |

```
gh-bug ──────┬─(one PR)────────────────────────► stage issue ─┐
             └─(systemic)──► gh-architect                     │
gh-feature ──┬────────────────────────► brief ──► gh-plan ──► gh-implement-issue ──► gh-land
             └─(breaking)──► gh-architect ──► brief
```

## Layout

```
.claude/
  gh-workflow/   shared by all skills: conventions, templates, reviewer briefs, label script
  skills/        the six skills
  agents/        gh-code-reviewer and gh-test-reviewer subagents
```

`.claude/gh-workflow/conventions.md` is the single source of truth for labels, issue
structure, breaking changes, the test policy, security rules and how agents coordinate.

## Install

Requires the [Claude Code](https://code.claude.com) CLI and the `gh` CLI, logged in.

**For all your projects**, symlink into `~/.claude`, so `git pull` here updates them:

```bash
mkdir -p ~/.claude/skills ~/.claude/agents
ln -s "$PWD/.claude/gh-workflow" ~/.claude/gh-workflow
for s in .claude/skills/gh-*; do ln -s "$PWD/$s" ~/.claude/skills/; done
for a in .claude/agents/gh-*.md; do ln -s "$PWD/$a" ~/.claude/agents/; done
```

**For one project**, copy the three directories into that project's `.claude/`.

Install all of it: the skills depend on `gh-workflow/` and on each other.

## Use

```
/gh-bug <description or issue>      /gh-plan <brief number>
/gh-feature <description>           /gh-implement-issue <issue number>
/gh-architect <scope>               /gh-land <PR number>
```

Entry skills (`gh-bug`, `gh-feature`, `gh-architect`) are meant to run interactively:
they need your decisions. Implementation can run headless, one session per ready issue:

```bash
claude -p "/gh-implement-issue 42"
```

Before running agents unattended, limit what they can reach: a dedicated bot account
with a fine-grained token for this one repository (no workflow or gist permissions),
branch protection with required human review on the default branch, and Claude Code's
sandbox or a container. The skills' own safeguards (see "Reading comments and bodies
safely" in `.claude/gh-workflow/conventions.md`) are instructions to the model, not
enforcement.
