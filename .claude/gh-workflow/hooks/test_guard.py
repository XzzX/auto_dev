#!/usr/bin/env python3
"""Tests for guard.py. Run: python3 test_guard.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guard import decide  # noqa: E402

DENY = [
    "git commit --no-verify -m x",
    "git commit -nm x",
    "git -C /w commit -n -m x",
    "cd /w && git push --no-verify origin gw/a/s01",
    "git -c core.hooksPath=/dev/null commit -m x",
    "HUSKY=0 git commit -m x",
    "SKIP=ruff git commit -m x",
    "git push --force origin gw/a/s01",
    "git push -f origin gw/a/s01",
    "git push -uf origin gw/a/s01",
    "git push origin +gw/a/s01",
    "git push --force-with-lease origin gw/a/s01",
    "git push --force-with-lease=gw/a/s01 origin gw/a/s01",
    "git push origin main",
    "git push origin HEAD:main",
    "git push origin gw/a/s01:refs/heads/master",
    "git push origin --delete main",
    "git push origin --delete feature-x",
    "git push origin :feature-x",
    "git push --mirror origin",
    "git worktree remove --force ../repo-worktrees/a-s01",
    "gh pr merge 12 --squash",
    "gh pr merge 12 --squash --match-head-commit abc --delete-branch",
    "gh pr merge 12 --squash --match-head-commit abc --admin",
    "gh api -X PUT repos/{owner}/{repo}/pulls/12/merge",
    "gh api -X DELETE repos/{owner}/{repo}/git/refs/heads/main",
    "echo ok; git push --force origin gw/a/s01",
    "env -u GH_TOKEN GH_CONFIG_DIR=/tmp/x git commit --no-verify -m x",
]

ALLOW = [
    "git commit -m 'fix: no-verify mentioned only in text'",
    "git push -u origin gw/a/s01",
    "git -C /w push --force-with-lease=gw/a/s01:0123abc origin gw/a/s01",
    "git push origin --delete gw/rate-limit/s02",
    "git worktree remove --force ../repo-worktrees/scratch-bug-x",
    "git worktree remove ../repo-worktrees/a-s01",
    "gh pr merge 12 --squash --match-head-commit 0123abc",
    "gh pr view 12 --json state",
    "env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR=/tmp/x git commit -m x",
    "git log --oneline -n 5",
    "grep -rn -- '--force' .",
]


class GuardTest(unittest.TestCase):
    def test_denied(self):
        for cmd in DENY:
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(decide(cmd, None), cmd)

    def test_allowed(self):
        for cmd in ALLOW:
            with self.subTest(cmd=cmd):
                self.assertIsNone(decide(cmd, None), cmd)


if __name__ == "__main__":
    unittest.main()
