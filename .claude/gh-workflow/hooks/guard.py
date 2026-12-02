#!/usr/bin/env python3
"""PreToolUse guard for the gh-* workflow.

Reads the hook input on stdin and denies Bash commands that the workflow's
conventions forbid: bypassing hooks, force-pushing without an explicit lease,
pushing to or deleting protected branches, unpinned merges, and forced removal
of non-scratch worktrees. It matches command text, so it is a guardrail against
mistakes, not a security boundary.

It acts only in repositories that use the workflow (whose git directory holds a
gh-workflow state directory). Set GH_WORKFLOW_GUARD=off in the environment Claude
Code starts in to disable it.
"""
import json
import os
import re
import shlex
import subprocess
import sys

PROTECTED = {"main", "master", "trunk", "develop"}


def uses_workflow(cwd):
    try:
        common = subprocess.run(
            ["git", "-C", cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
        return bool(common) and os.path.isdir(os.path.join(common, "gh-workflow"))
    except Exception:
        return False


def default_branch(cwd):
    try:
        out = subprocess.run(
            ["git", "-C", cwd, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
        return out.split("/", 1)[1] if "/" in out else None
    except Exception:
        return None


def segments(command):
    """Split a shell command into simple commands (approximate)."""
    for part in re.split(r"\|\||&&|[;|&\n]|\$\(|`|\(|\)", command):
        part = part.strip()
        if not part:
            continue
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        # drop leading VAR=value assignments and wrappers
        env = {}
        while words and (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]) or words[0] in ("env", "command", "exec", "sudo", "nohup", "time")):
            w = words.pop(0)
            if "=" in w:
                k, v = w.split("=", 1)
                env[k] = v
            elif w == "env":
                while words and words[0].startswith("-"):
                    flag = words.pop(0)
                    if flag in ("-u", "--unset") and words:
                        words.pop(0)
        if words:
            yield words, env


def git_args(words):
    """Return (subcommand, args, config) for a git invocation, else None."""
    if not words or os.path.basename(words[0]) != "git":
        return None
    i, config = 1, []
    while i < len(words) and words[i].startswith("-"):
        if words[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") and i + 1 < len(words):
            if words[i] == "-c":
                config.append(words[i + 1])
            i += 2
        else:
            i += 1
    if i >= len(words):
        return None
    return words[i], words[i + 1:], config


def check_git(sub, args, config, env, protected):
    if any(c.split("=", 1)[0].lower() == "core.hookspath" for c in config):
        return "Changing core.hooksPath disables the hooks; fix the failure instead."
    if env.get("HUSKY") == "0" or env.get("SKIP") or env.get("PRE_COMMIT_ALLOW_NO_CONFIG"):
        return "Skipping hooks through the environment is not allowed; fix the failure instead."
    if "--no-verify" in args:
        return "--no-verify bypasses the hooks; fix the failure instead."
    if sub == "commit" and any(re.match(r"^-[a-zA-Z]*n", a) and not a.startswith("--") for a in args):
        return "git commit -n bypasses the hooks; fix the failure instead."
    if sub == "push":
        for a in args:
            if a in ("--force", "-f") or (re.match(r"^-[a-zA-Z]*f", a) and not a.startswith("--")):
                return "Use --force-with-lease=<branch>:<last-pushed-sha>, never --force."
            if a == "--force-with-lease" or a == "--force-with-lease=" or re.match(r"^--force-with-lease=[^:]+$", a):
                return "Lease on the SHA you last pushed: --force-with-lease=<branch>:<sha>."
            if a == "--mirror" or a == "--all":
                return "Push only your own branch."
        positional = [a for a in args if not a.startswith("-")]
        deleting = "--delete" in args or "-d" in args
        for ref in positional[1:]:
            forced = ref.startswith("+")
            ref = ref.lstrip("+")
            if forced:
                return "A +refspec is a force-push; use --force-with-lease=<branch>:<sha>."
            src, _, dst = ref.partition(":")
            target = dst if ":" in ref else src
            target = re.sub(r"^refs/heads/", "", target)
            if ":" in ref and src == "":
                deleting = True
            if target in protected:
                return f"Never push to or delete the default branch ({target})."
            if deleting and not re.match(r"^gw/[a-z0-9][a-z0-9-]{0,39}/s[0-9]{2}$", target):
                return "Only merged gw/<plan>/s<NN> branches may be deleted."
    if sub == "worktree" and args[:1] == ["remove"]:
        if "--force" in args or "-f" in args:
            paths = [a for a in args[1:] if not a.startswith("-")]
            if not paths or not all("/scratch-" in p or os.path.basename(p.rstrip("/")).startswith("scratch-") for p in paths):
                return "Only scratch worktrees may be removed with --force; report what's left instead."
    return None


def check_gh(words):
    if not words or os.path.basename(words[0]) != "gh":
        return None
    if words[1:3] == ["pr", "merge"]:
        args = words[3:]
        if "--delete-branch" in args or "-d" in args:
            return "Don't use --delete-branch; gh-land deletes branches under its own checks."
        if "--admin" in args:
            return "--admin bypasses branch protection."
        if not any(a.startswith("--match-head-commit") for a in args):
            return "Pin the merge to the approved commit: --match-head-commit <headRefOid>."
    if words[1:2] == ["api"]:
        text = " ".join(words[2:])
        if re.search(r"pulls/\d+/merge\b|/merges\b", text):
            return "Merge with gh pr merge --match-head-commit, not through the API."
        if re.search(r"git/refs", text) and re.search(r"-X\s*(DELETE|PATCH)|--method[ =](DELETE|PATCH)", text):
            return "Don't change or delete refs through the API."
    return None


def decide(command, cwd):
    protected = set(PROTECTED)
    branch = default_branch(cwd) if cwd else None
    if branch:
        protected.add(branch)
    for words, env in segments(command):
        g = git_args(words)
        reason = check_git(*g, env, protected) if g else check_gh(words)
        if reason:
            return reason
    return None


def main():
    if os.environ.get("GH_WORKFLOW_GUARD", "").lower() == "off":
        return 0
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get("tool_name") != "Bash":
        return 0
    command = (data.get("tool_input") or {}).get("command") or ""
    cwd = data.get("cwd") or os.getcwd()
    if not uses_workflow(cwd):
        return 0
    reason = decide(command, cwd)
    if reason:
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "gh-workflow guard: " + reason,
        }}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
