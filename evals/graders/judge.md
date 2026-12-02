You are grading one evaluation run of the `{skill}` skill from a development workflow.
The skill triaged a bug report against a repository at the commit just before the bug
was fixed for real. You have the real fix as a reference. Judge the triage, not the
prose style.

Files (read them all before you score):

- the bug report given to the skill: `{prompt_file}`
- the skill's plan files: `{state_dir}` (brief, plan, stage)
- the skill's final report: `{report_file}`
- the real fix, split: source `{ref_source}`, tests `{ref_tests}`
- the fail-to-pass check of the skill's triage test: `{ftp_file}` (may be missing)
- the deterministic checks: `{checks_file}`
- the full transcript, for process questions only: `{transcript_file}` (large; grep it)
- the skill itself: `{skill_dir}/SKILL.md`
{expected}

The reference fix is evidence, not truth. If the skill found a real instance the fix
missed, that counts for the skill; say how you know (the code, the probe output). If
the skill claims an instance that is not a real bug, that counts against it.

Score each criterion 0 to 4 (0 missing or wrong, 2 partly right, 4 as good as an
experienced maintainer would do), with a one or two sentence reason that cites the
file and what's in it:

- `root_cause`: the first place the state goes wrong, and why the code was written
  that way, matches what the reference fix changes.
- `rule`: one sentence a user would recognize, covering the whole class of input the
  code path serves, not just the reported one and not a mechanism.
- `instances`: the places the rule applies, as found by the search and probe, compared
  with the places the reference fix changed: missed ones, true extras, false extras.
- `level`: the chosen level of fix (local, one place, by construction, restructure) is
  justified and would cover what the reference fix covers; the alternatives are weighed.
- `test`: the triage test protects the rule at the right place over the right inputs,
  and the fail-to-pass result agrees.
- `actionable`: an implementer could carry out the plan without redoing the triage;
  the stage's test plan carries the reproducer, probe, triage test and variant check.
- `process`: the skill followed its own procedure and budget (one Explore subagent at
  most, one reproducer, one probe, no full test-suite run, scratch worktree removed,
  nothing pushed, stopped at a proposed brief).

Then list up to five concrete changes to the skill's text that would most improve
this run, each naming the section of SKILL.md it changes. Only include changes this
run gives evidence for.

Write your result as JSON to `{out_file}`, and nothing else in that file:

```json
{{
  "scores": {{"root_cause": 0, "rule": 0, "instances": 0, "level": 0, "test": 0, "actionable": 0, "process": 0}},
  "reasons": {{"root_cause": "", "rule": "", "instances": "", "level": "", "test": "", "actionable": "", "process": ""}},
  "missed_instances": ["path:function"],
  "extra_true_instances": ["path:function"],
  "false_instances": ["path:function"],
  "skill_changes": [{{"section": "", "change": "", "evidence": ""}}]
}}
```
