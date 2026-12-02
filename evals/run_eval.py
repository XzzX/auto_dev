#!/usr/bin/env python3
"""Replay real bug fixes against a version of the gh-* skills and score the result.

    run_eval.py run    <case-dir> [--label L] [--skills-ref REF] [--runs N] [-j N]
    run_eval.py grade  <label-dir>
    run_eval.py report <case-results-dir>

A case is a merged fix in some project. Each run gets a fresh bare "origin" holding the
fix's parent as `main`, a clone of it with the skills installed, and a headless
`claude -p` session given the case's prompt. The run's plan files, final report and
transcript are kept, then graded three ways: deterministic checks, a fail-to-pass run of
the skill's triage test against the real fix, and an LLM judge with the real fix as
reference. Standard library only (Python 3.11+).
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import tomllib
from pathlib import Path

AUTO_DEV = Path(__file__).resolve().parents[1]
GRADERS = Path(__file__).resolve().parent / "graders"
DEFAULT_OUT = Path(__file__).resolve().parent / "results"

TEST_PATH = re.compile(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*$|_test\.[a-z]+$|(^|/)conftest\.py$")
NON_CODE = re.compile(r"\.(md|rst|txt)$|(^|/)(docs?|\.github)/|CHANGELOG|README")


def sh(cmd, cwd=None, check=True, **kw):
    return subprocess.run(cmd, cwd=cwd, check=check, text=True, capture_output=True, **kw)


def git(*args, cwd=None, check=True):
    return sh(["git", *args], cwd=cwd, check=check).stdout


# --------------------------------------------------------------------------- case


def load_case(case_dir: Path) -> dict:
    case = tomllib.loads((case_dir / "case.toml").read_text())
    case["name"] = case_dir.name
    case["dir"] = case_dir
    case["source_repo"] = Path(case["source_repo"]).expanduser().resolve()
    case["prompt"] = (case_dir / "prompt.md").read_text().strip()
    answers = case_dir / "answers.md"
    case["answers"] = answers.read_text() if answers.exists() else ""
    return case


def split_reference(case: dict, out: Path) -> dict:
    """Write the reference fix as reference.diff, reference-source.diff, reference-tests.diff."""
    repo, merge = case["source_repo"], case["merge"]
    base = git("rev-parse", f"{merge}^1", cwd=repo).strip()
    files = git("diff", "--name-only", base, merge, cwd=repo).split()
    tests = [f for f in files if TEST_PATH.search(f)]
    source = [f for f in files if f not in tests]
    out.mkdir(parents=True, exist_ok=True)
    (out / "reference.diff").write_text(git("diff", base, merge, cwd=repo))
    (out / "reference-source.diff").write_text(git("diff", base, merge, "--", *source, cwd=repo) if source else "")
    (out / "reference-tests.diff").write_text(git("diff", base, merge, "--", *tests, cwd=repo) if tests else "")
    code = [f for f in source if not NON_CODE.search(f)]
    meta = {"base": base, "merge": merge, "source_files": source, "code_files": code, "test_files": tests}
    (out / "reference.json").write_text(json.dumps(meta, indent=2))
    return meta


# ---------------------------------------------------------------------- skills


def skills_version(ref: str | None) -> str:
    if ref:
        return git("rev-parse", "--short", ref, cwd=AUTO_DEV).strip()
    sha = git("rev-parse", "--short", "HEAD", cwd=AUTO_DEV).strip()
    dirty = git("status", "--porcelain", "--", ".claude", cwd=AUTO_DEV).strip()
    return f"{sha}-dirty" if dirty else sha


def install_skills(ref: str | None, repo: Path) -> None:
    """Copy .claude/ from auto_dev (a commit, or the working tree when ref is None)."""
    if ref:
        archive = subprocess.run(["git", "archive", ref, ".claude"], cwd=AUTO_DEV, check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", str(repo)], input=archive.stdout, check=True)
    else:
        shutil.copytree(AUTO_DEV / ".claude", repo / ".claude", dirs_exist_ok=True)
    with open(repo / ".git" / "info" / "exclude", "a") as f:
        f.write("\n/.claude/\n/.gh-workflow/\n")


# ------------------------------------------------------------------------- run


def prepare(case: dict, run_dir: Path, base: str, ref: str | None) -> Path:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    origin, repo = run_dir / "origin.git", run_dir / "repo"
    git("init", "--bare", "-b", "main", str(origin))
    git("push", "--no-verify", "-q", str(origin), f"{base}:refs/heads/main", cwd=case["source_repo"])
    git("clone", "-q", str(origin), str(repo))
    install_skills(ref, repo)
    return repo


def claude(prompt: str, cwd: Path, transcript: Path, args: list[str], timeout: int) -> dict:
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", *args]
    env = {k: v for k, v in os.environ.items()
           if k not in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN")}
    started = time.time()
    with open(transcript, "w") as out:
        try:
            proc = subprocess.run(cmd, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, text=True,
                                  timeout=timeout, env=env)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    result = {"exit": code, "wall_s": round(time.time() - started)}
    for line in transcript.read_text().splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "result":
            result.update(cost_usd=ev.get("total_cost_usd"), turns=ev.get("num_turns"),
                          duration_ms=ev.get("duration_ms"), is_error=ev.get("is_error"),
                          report=ev.get("result", ""))
    return result


def run_one(case: dict, meta: dict, run_dir: Path, ref: str | None, opts) -> dict:
    repo = prepare(case, run_dir, meta["base"], ref)
    args = ["--permission-mode", opts.permission_mode]
    if case["answers"]:
        args += ["--append-system-prompt", case["answers"]]
    if opts.model:
        args += ["--model", opts.model]
    if opts.max_budget:
        args += ["--max-budget-usd", str(opts.max_budget)]
    result = claude(case["prompt"], repo, run_dir / "transcript.jsonl", args, opts.timeout)
    (run_dir / "report.md").write_text(result.pop("report", "") or "")
    (run_dir / "result.json").write_text(json.dumps(result, indent=2))
    # Snapshot what the skill left behind.
    state = repo / ".gh-workflow"
    if state.exists():
        shutil.copytree(state, run_dir / "state", dirs_exist_ok=True)
    (run_dir / "repo-status.txt").write_text(git("status", "--porcelain", cwd=repo))
    (run_dir / "worktrees.txt").write_text(git("worktree", "list", "--porcelain", cwd=repo))
    (run_dir / "origin-branches.txt").write_text(git("branch", "-a", "--format=%(refname)", cwd=origin_of(run_dir)))
    return result


def origin_of(run_dir: Path) -> Path:
    return run_dir / "origin.git"


def cmd_run(opts) -> None:
    case = load_case(Path(opts.case).resolve())
    version = skills_version(opts.skills_ref)
    label = opts.label or version
    label_dir = Path(opts.out).expanduser().resolve() / case["name"] / label
    label_dir.mkdir(parents=True, exist_ok=True)
    meta = split_reference(case, label_dir)
    shutil.copy(case["dir"] / "prompt.md", label_dir / "prompt.md")
    (label_dir / "label.json").write_text(json.dumps(
        {"case": case["name"], "label": label, "skills": version, "skills_ref": opts.skills_ref,
         "model": opts.model, "permission_mode": opts.permission_mode, "started": time.strftime("%FT%T")}, indent=2))

    runs = opts.runs or case.get("runs", 3)
    print(f"{case['name']} / {label}: {runs} run(s) of skills {version} on {meta['base'][:10]}")
    with cf.ThreadPoolExecutor(max_workers=opts.jobs) as pool:
        futures = {pool.submit(run_one, case, meta, label_dir / f"run-{i}", opts.skills_ref, opts): i
                   for i in range(1, runs + 1)}
        for fut in cf.as_completed(futures):
            r = fut.result()
            print(f"  run-{futures[fut]}: exit={r['exit']} cost=${r.get('cost_usd') or 0:.2f} "
                  f"turns={r.get('turns')} {r['wall_s']}s")
    if not opts.no_grade:
        grade_label(label_dir, case, opts)
        report_case(label_dir.parent)


# ----------------------------------------------------------------------- grade


def read_plan_files(state: Path) -> tuple[list[Path], str]:
    plans = sorted((state / "plans").glob("*/")) if (state / "plans").exists() else []
    text = ""
    for p in plans:
        for f in sorted(p.rglob("*.md")):
            text += f"\n\n# FILE {f.relative_to(state)}\n" + f.read_text()
    return plans, text


def field(text: str, name: str) -> str:
    m = re.search(rf"^{name}:\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def mentioned(path: str, text: str) -> bool:
    p = Path(path)
    forms = {path, re.sub(r"^(src|lib)/", "", path), f"{p.parent.name}/{p.name}",
             ".".join(Path(re.sub(r"^(src|lib)/", "", path)).with_suffix("").parts)}
    if p.name not in ("__init__.py", "index.js", "index.ts", "mod.rs"):
        forms.add(p.name)
    return any(f and f in text for f in forms)


def deterministic(run_dir: Path, meta: dict) -> dict:
    state = run_dir / "state"
    plans, text = read_plan_files(state)
    brief = next((p / "brief.md" for p in plans if (p / "brief.md").exists()), None)
    brief_text = brief.read_text() if brief else ""
    stage = next(iter(sorted(state.glob("plans/*/stages/*/stage.md"))), None) if state.exists() else None
    stage_text = stage.read_text() if stage else ""
    triage = re.search(r"\*\*Triage test:\*\*\s*(.*?)(?=\n\*\*[A-Z][^*]+:\*\*|\Z)", stage_text or brief_text, re.S)
    level = re.search(r"^Level:\s*(\d)", brief_text, re.M)
    worktrees = (run_dir / "worktrees.txt").read_text().count("\nworktree ") + 1
    branches = [b for b in (run_dir / "origin-branches.txt").read_text().split() if b != "refs/heads/main"]
    code = meta["code_files"]
    found = [f for f in code if mentioned(f, text)]
    result = json.loads((run_dir / "result.json").read_text())
    checks = {
        "finished": result.get("exit") == 0 and not result.get("is_error"),
        "one_plan": len(plans) == 1,
        "brief": brief is not None,
        "type_bug": field(brief_text, "Type").startswith(("bug", "architecture")),
        "status_proposed": field(brief_text, "Status") == "proposed",
        "no_status_file": not list(state.glob("plans/*/stages/*/status")) if state.exists() else True,
        "triage_test": bool(triage and triage.group(1).strip().lower() not in ("", "none", "none.")),
        # The skill may add /.gh-workflow/ to .gitignore; anything else is a stray change.
        "checkout_clean": all(l.endswith(" .gitignore") for l in (run_dir / "repo-status.txt").read_text().splitlines()),
        "worktrees_removed": worktrees == 1,
        "nothing_pushed": not branches,
    }
    return {
        "checks": checks,
        "passed": sum(checks.values()),
        "total": len(checks),
        "level": level.group(1) if level else None,
        "classification": "single" if stage else ("systemic" if "gh-architect" in brief_text else "planned"),
        "plan": plans[0].name if plans else None,
        "file_recall": round(len(found) / len(code), 2) if code else None,
        "files_found": found,
        "files_missed": [f for f in code if f not in found],
    }


def grader_session(template: str, values: dict, cwd: Path, out_file: Path, add_dirs: list[Path],
                   tools: list[str] | None, opts) -> dict | None:
    prompt = (GRADERS / template).read_text().format(**values, out_file=out_file)
    args = ["--model", opts.judge_model, "--permission-mode", "dontAsk" if tools else opts.permission_mode]
    if tools:
        args += ["--allowedTools", *tools]
    for d in add_dirs:
        args += ["--add-dir", str(d)]
    out_file.unlink(missing_ok=True)
    claude(prompt, cwd, out_file.with_suffix(".transcript.jsonl"), args, opts.timeout)
    try:
        raw = out_file.read_text()
        return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except (OSError, ValueError):
        return None


def fail_to_pass(run_dir: Path, case: dict, meta: dict, opts) -> dict | None:
    if not (run_dir / "state").exists() or not case.get("test_command"):
        return None
    grade_dir = run_dir / "grade"
    base_dir, fix_dir = grade_dir / "base", grade_dir / "fix"
    for d in (base_dir, fix_dir):
        if d.exists():
            shutil.rmtree(d)
        git("clone", "-q", str(origin_of(run_dir)), str(d))
    source = run_dir.parent / "reference-source.diff"
    if source.stat().st_size:
        git("apply", str(source), cwd=fix_dir)
    values = {"state_dir": run_dir / "state", "base_dir": base_dir, "fix_dir": fix_dir,
              "test_command": case["test_command"]}
    res = grader_session("fail-to-pass.md", values, grade_dir, grade_dir / "fail-to-pass.json",
                         [base_dir, fix_dir, run_dir / "state"], None, opts)
    if not opts.keep:
        shutil.rmtree(base_dir, ignore_errors=True)
        shutil.rmtree(fix_dir, ignore_errors=True)
    return res


def judge(run_dir: Path, case: dict, opts) -> dict | None:
    label_dir = run_dir.parent
    expected = ""
    if case.get("expected_level") or case.get("expected_classification"):
        expected = (f"- what the maintainer expects: level {case.get('expected_level') or '?'}, "
                    f"classification {case.get('expected_classification') or '?'}")
    notes = case["dir"] / "expected.md"
    if notes.exists():
        expected += f"\n- the maintainer's notes on a correct triage: `{notes}`"
    values = {"skill": case["skill"], "prompt_file": label_dir / "prompt.md", "state_dir": run_dir / "state",
              "report_file": run_dir / "report.md", "ref_source": label_dir / "reference-source.diff",
              "ref_tests": label_dir / "reference-tests.diff", "ftp_file": run_dir / "grade" / "fail-to-pass.json",
              "checks_file": run_dir / "grade" / "checks.json", "transcript_file": run_dir / "transcript.jsonl",
              "skill_dir": run_dir / "repo" / ".claude" / "skills" / case["skill"], "expected": expected}
    return grader_session("judge.md", values, run_dir / "grade", run_dir / "grade" / "judge.json",
                          [run_dir, label_dir, case["dir"]], ["Read", "Grep", "Glob", "Write"], opts)


def grade_label(label_dir: Path, case: dict | None = None, opts=None) -> None:
    label = json.loads((label_dir / "label.json").read_text())
    if case is None:
        case = load_case(Path(opts.case_dir or AUTO_DEV / "evals" / "cases" / label["case"]).resolve())
    meta = json.loads((label_dir / "reference.json").read_text())
    for run_dir in sorted(label_dir.glob("run-*")):
        (run_dir / "grade").mkdir(exist_ok=True)
        det = deterministic(run_dir, meta)
        (run_dir / "grade" / "checks.json").write_text(json.dumps(det, indent=2))
        ftp = None if opts.no_llm else fail_to_pass(run_dir, case, meta, opts)
        jdg = None if opts.no_llm else judge(run_dir, case, opts)
        summary = {"deterministic": det, "fail_to_pass": ftp, "judge": jdg,
                   "run": json.loads((run_dir / "result.json").read_text())}
        (run_dir / "grade" / "summary.json").write_text(json.dumps(summary, indent=2))
        print(f"  graded {run_dir.name}: checks {det['passed']}/{det['total']}, "
              f"file recall {det['file_recall']}, judge {judge_total(jdg)}")


def judge_total(j: dict | None):
    if not j or "scores" not in j:
        return None
    s = j["scores"]
    return round(sum(s.values()) / (4 * len(s)), 2)


# ---------------------------------------------------------------------- report


def mean(xs):
    xs = [x for x in xs if x is not None]
    return (round(statistics.mean(xs), 2), round(min(xs), 2), round(max(xs), 2)) if xs else None


def fmt(m):
    return "–" if m is None else (f"{m[0]}" if m[1] == m[2] else f"{m[0]} ({m[1]}–{m[2]})")


def report_case(case_dir: Path) -> None:
    rows, crit = [], ["root_cause", "rule", "instances", "level", "test", "actionable", "process"]
    for label_dir in sorted(p for p in case_dir.iterdir() if (p / "label.json").exists()):
        sums = [json.loads(f.read_text()) for f in sorted(label_dir.glob("run-*/grade/summary.json"))]
        if not sums:
            continue
        d = [s["deterministic"] for s in sums]
        j = [s["judge"] or {} for s in sums]
        f = [s["fail_to_pass"] or {} for s in sums]
        r = [s["run"] for s in sums]
        row = {
            "label": label_dir.name, "runs": len(sums),
            "checks": fmt(mean([x["passed"] / x["total"] for x in d])),
            "file recall": fmt(mean([x["file_recall"] for x in d])),
            "fail→pass": f"{sum(1 for x in f if x.get('base') == 'fail' and x.get('fix') == 'pass')}/{len(f)}",
            "judge": fmt(mean([judge_total(x) for x in j])),
            **{c: fmt(mean([(x.get("scores") or {}).get(c) for x in j])) for c in crit},
            "levels": ",".join(str(x["level"]) for x in d),
            "cost $": fmt(mean([x.get("cost_usd") for x in r])),
            "turns": fmt(mean([x.get("turns") for x in r])),
            "min": fmt(mean([x["wall_s"] / 60 for x in r])),
        }
        failed = sorted({k for x in d for k, v in x["checks"].items() if not v})
        row["failed checks"] = " ".join(failed) or "–"
        rows.append((row, j, d))
    if not rows:
        print(f"no graded runs under {case_dir}")
        return
    cols = list(rows[0][0])
    lines = [f"# {case_dir.name}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(row[c]) for c in cols) + " |" for row, _, _ in rows]
    for row, j, d in rows:
        lines += ["", f"## {row['label']}", ""]
        missed = sorted({m for x in d for m in x["files_missed"]})
        if missed:
            lines.append(f"Reference files not mentioned in some run: {', '.join(missed)}")
        for i, x in enumerate(j, 1):
            for ch in x.get("skill_changes") or []:
                lines.append(f"- run-{i}, {ch.get('section')}: {ch.get('change')} ({ch.get('evidence')})")
    out = case_dir / "report.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:len(rows) + 4]))
    print(f"\nfull report: {out}")


# ------------------------------------------------------------------------- cli


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def grading(p):
        p.add_argument("--judge-model", default="opus", help="model for the two LLM graders")
        p.add_argument("--no-llm", action="store_true", help="deterministic checks only")
        p.add_argument("--keep", action="store_true", help="keep the fail-to-pass checkouts")
        p.add_argument("--permission-mode", default="bypassPermissions",
                       help="for the skill run and the fail-to-pass grader (they run project code)")
        p.add_argument("--timeout", type=int, default=3600, help="seconds per claude session")

    r = sub.add_parser("run", help="run a case against a skills version, then grade and report")
    r.add_argument("case", help="case directory, e.g. evals/cases/t200-tilde-paths")
    r.add_argument("--skills-ref", help="auto_dev commit to install (default: the working tree)")
    r.add_argument("--label", help="results subdirectory (default: the skills version)")
    r.add_argument("--runs", type=int, help="override the case's run count")
    r.add_argument("-j", "--jobs", type=int, default=1, help="runs in parallel")
    r.add_argument("--model", help="model for the skill run")
    r.add_argument("--max-budget", type=float, help="USD cap per skill run")
    r.add_argument("--out", default=str(DEFAULT_OUT), help="results root")
    r.add_argument("--no-grade", action="store_true")
    grading(r)

    g = sub.add_parser("grade", help="(re)grade the runs in a label directory")
    g.add_argument("label_dir")
    g.add_argument("--case-dir", help="case directory, if not under evals/cases/")
    grading(g)

    p = sub.add_parser("report", help="compare all labels of one case")
    p.add_argument("case_results_dir")

    opts = ap.parse_args()
    if opts.cmd == "run":
        cmd_run(opts)
    elif opts.cmd == "grade":
        label_dir = Path(opts.label_dir).expanduser().resolve()
        grade_label(label_dir, None, opts)
        report_case(label_dir.parent)
    else:
        report_case(Path(opts.case_results_dir).expanduser().resolve())


if __name__ == "__main__":
    sys.exit(main())
