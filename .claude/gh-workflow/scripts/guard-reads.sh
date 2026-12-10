#!/usr/bin/env bash
# PreToolUse hook for the Bash and Read tools: reject reads that would put a large
# part of a source file into the context, and say how to narrow them. See "Keeping the
# context small" in conventions.md; install as described in the README ("Guard hook").
#
# Rejected (exit 2, reason on stderr), when the output goes to the context (not to a
# file, and not piped into a filter such as grep, head or wc):
#   - cat of source files (.py .pyi .ts .tsx .js .jsx .mjs .cjs .md) over 300 lines
#     in total;
#   - sed -n with line ranges (a,bp  a,+Np  a,$p) over 120 lines in total;
#   - head/tail -n N over 120 lines of a source file;
#   - the Read tool on a source file: a limit over 120, or no limit and over 300
#     lines from the offset.
# Files under a .gh-workflow/ or .claude/ directory (workflow state, skills, shared
# files) are exempt. Everything else is allowed, and so is any command the script
# can't parse: the hook fails open. GW_GUARD_READS=off disables it.
#
# Input: the hook JSON on stdin (tool_name, tool_input.command or tool_input.file_path,
# offset, limit, cwd).
# Test: tests/test-guard-reads.sh.

[[ "${GW_GUARD_READS:-}" == off ]] && exit 0
command -v python3 >/dev/null 2>&1 || exit 0

# The script comes from the heredoc on stdin; the hook input moves to fd 3.
exec python3 - 3<&0 <<'PY'
import json, os, re, shlex, sys

CAT_LIMIT = 300
RANGE_LIMIT = 120
SOURCE_EXT = {".py", ".pyi", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".md"}
EXEMPT_DIRS = {".gh-workflow", ".claude"}
# Commands that pass their input through unchanged; anything else after a pipe is
# taken to be a filter.
PASSTHROUGH = {"cat", "tee", "nl", "less", "more", "bat"}
SEPARATORS = {";", "&&", "||", "&", "(", ")", "{", "}", ";;"}
REDIRECTS = {">", ">>", ">|", "<", "<<", "<<<", "<>", ">&", "&>"}

HOW = ("Find the spot with `grep -n` or `rg -n`, then read 30-60 lines around it "
       "(`sed -n 'a,bp' <file>`, or the Read tool with offset and limit). Don't "
       "re-read a region already in context. For a long log, filter it "
       "(`grep -n`, `tail -n 40`).")


def strip_heredocs(cmd):
    """Drop heredoc bodies: they are data, not commands."""
    lines = cmd.split("\n")
    out, pending = [], []
    for line in lines:
        if pending:
            if line.strip() == pending[0]:
                pending.pop(0)
            continue
        out.append(line)
        for m in re.finditer(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1", line):
            pending.append(m.group(2))
    return "\n".join(out)


def tokenize(cmd):
    lex = shlex.shlex(strip_heredocs(cmd).replace("\n", " ; "), posix=True,
                      punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def split_commands(tokens):
    """[[pipeline stage tokens, ...], ...] per command list item."""
    commands, pipeline, stage = [], [], []
    for tok in tokens:
        if tok in SEPARATORS:
            if stage:
                pipeline.append(stage)
            if pipeline:
                commands.append(pipeline)
            pipeline, stage = [], []
        elif tok in ("|", "|&"):
            pipeline.append(stage)
            stage = []
        else:
            stage.append(tok)
    if stage:
        pipeline.append(stage)
    if pipeline:
        commands.append(pipeline)
    return commands


def parse_stage(stage):
    """Return (name, args, input files, stdout redirected) with assignments,
    env wrappers and redirections removed."""
    words, inputs, redirected = [], [], False
    i = 0
    while i < len(stage):
        tok = stage[i]
        if tok in REDIRECTS:
            target = stage[i + 1] if i + 1 < len(stage) else ""
            if tok == "<":
                inputs.append(target)
            elif tok in (">", ">>", ">|", "&>"):
                # "2 >" is stderr only: shlex splits "2>" into "2" and ">".
                if not (words and words[-1] == "2"):
                    redirected = True
                elif words:
                    words.pop()
            i += 2
            continue
        words.append(tok)
        i += 1
    while words and (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0])
                     or words[0] in ("command", "time", "nice", "builtin")):
        words.pop(0)
    if words and os.path.basename(words[0]) == "env":
        words.pop(0)
        while words and (words[0].startswith("-") or "=" in words[0]):
            if words[0] in ("-u", "--unset", "-C", "--chdir") and len(words) > 1:
                words.pop(0)
            words.pop(0)
    if not words:
        return None, [], inputs, redirected
    return os.path.basename(words[0]), words[1:], inputs, redirected


def resolve(path, cwd):
    path = os.path.expanduser(path)
    return os.path.normpath(path if os.path.isabs(path) else os.path.join(cwd, path))


def exempt(path):
    return any(part in EXEMPT_DIRS for part in path.split(os.sep))


def is_source(path):
    return os.path.splitext(path)[1].lower() in SOURCE_EXT


def line_count(path):
    try:
        with open(path, "rb") as f:
            return sum(1 for _ in f)
    except OSError:
        return None


def file_args(args):
    files, opts_done = [], False
    for a in args:
        if not opts_done and a == "--":
            opts_done = True
        elif not opts_done and a.startswith("-") and a != "-":
            continue
        else:
            files.append(a)
    return files


def check_cat(args, inputs, cwd):
    paths = [resolve(p, cwd) for p in file_args(args) + inputs]
    paths = [p for p in paths if is_source(p) and not exempt(p)]
    counts = [(p, line_count(p)) for p in paths]
    counts = [(p, n) for p, n in counts if n is not None]
    total = sum(n for _, n in counts)
    if total > CAT_LIMIT:
        names = ", ".join(f"{os.path.relpath(p, cwd)} ({n} lines)" for p, n in counts)
        return f"`cat` of {names}: whole source files over {CAT_LIMIT} lines."
    return None


SED_RANGE = re.compile(r"^\s*(\d+)\s*(?:,\s*(\d+|\$|\+\d+)\s*)?p\s*$")


def check_sed(args, inputs, cwd):
    quiet, scripts, rest = False, [], []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-e", "--expression") and i + 1 < len(args):
            scripts.append(args[i + 1])
            i += 2
            continue
        if a.startswith("--expression="):
            scripts.append(a.split("=", 1)[1])
        elif a in ("--quiet", "--silent"):
            quiet = True
        elif a.startswith("-") and not a.startswith("--") and len(a) > 1:
            if "n" in a[1:]:
                quiet = True
            if "i" in a[1:]:
                return None  # in-place edit: no output
        else:
            rest.append(a)
        i += 1
    if not quiet:
        return None
    if not scripts and rest:
        scripts.append(rest.pop(0))
    paths = [resolve(p, cwd) for p in rest + inputs]
    if paths and all(exempt(p) for p in paths):
        return None
    total = 0
    for script in scripts:
        for part in re.split(r"[;\n]", script):
            if not part.strip():
                continue
            m = SED_RANGE.match(part)
            if not m:
                return None  # a pattern address or another command: allow
            start, end = int(m.group(1)), m.group(2)
            if end is None:
                total += 1
            elif end.startswith("+"):
                total += int(end[1:]) + 1
            elif end == "$":
                n = line_count(paths[0]) if paths else None
                if n is None:
                    return None
                total += max(n - start + 1, 0)
            else:
                total += max(int(end) - start + 1, 0)
    if total > RANGE_LIMIT:
        return f"`sed -n` range of {total} lines: more than {RANGE_LIMIT} at once."
    return None


def check_head_tail(name, args, inputs, cwd):
    count, files = None, []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-n", "--lines") and i + 1 < len(args):
            count = args[i + 1]
            i += 2
            continue
        if a.startswith("--lines="):
            count = a.split("=", 1)[1]
        elif re.match(r"^-n.+", a):
            count = a[2:]
        elif re.match(r"^-\d+$", a):
            count = a[1:]
        elif a.startswith("-"):
            pass
        else:
            files.append(a)
        i += 1
    if count is None:
        return None
    m = re.match(r"^\+?(\d+)$", count)
    if not m:
        return None
    n = int(m.group(1))
    if count.startswith("+"):  # tail -n +K: from line K to the end
        return None if name == "head" else _tail_from(n, files + inputs, cwd)
    paths = [resolve(p, cwd) for p in files + inputs]
    if n > RANGE_LIMIT and any(is_source(p) and not exempt(p) for p in paths):
        return f"`{name} -n {n}` of a source file: more than {RANGE_LIMIT} lines."
    return None


def _tail_from(start, files, cwd):
    for p in (resolve(f, cwd) for f in files):
        if is_source(p) and not exempt(p):
            total = line_count(p)
            if total is not None and total - start + 1 > RANGE_LIMIT:
                return (f"`tail -n +{start}` of {os.path.relpath(p, cwd)}: "
                        f"{total - start + 1} lines, more than {RANGE_LIMIT}.")
    return None


def check(command, cwd):
    for pipeline in split_commands(tokenize(command)):
        parsed = [parse_stage(s) for s in pipeline]
        for idx, (name, args, inputs, redirected) in enumerate(parsed):
            if name in ("cd", "pushd"):
                target = args[0] if args else "~"
                if not target.startswith("-") and os.path.isdir(resolve(target, cwd)):
                    cwd = resolve(target, cwd)  # a failed cd leaves cwd as it was
                continue
            downstream = [p[0] for p in parsed[idx + 1:]]
            if redirected or any(d not in PASSTHROUGH for d in downstream):
                continue  # output goes to a file or through a filter
            if name == "cat":
                why = check_cat(args, inputs, cwd)
            elif name == "sed":
                why = check_sed(args, inputs, cwd)
            elif name in ("head", "tail"):
                why = check_head_tail(name, args, inputs, cwd)
            else:
                why = None
            if why:
                return why
    return None


def check_read(tool_input, cwd):
    """The Read tool: a source file read without a limit counts like cat, with a
    limit like a sed range."""
    path = tool_input.get("file_path")
    if not isinstance(path, str):
        return None
    path = resolve(path, cwd)
    if exempt(path) or not is_source(path):
        return None
    limit, offset = tool_input.get("limit"), tool_input.get("offset") or 1
    if isinstance(limit, int) and limit > 0:
        if limit > RANGE_LIMIT:
            return f"Read with limit {limit} of {path} is over {RANGE_LIMIT} lines."
        return None
    total = line_count(path)
    if total is not None and total - max(int(offset), 1) + 1 > CAT_LIMIT:
        return (f"Read of {path} without a limit would return {total} lines "
                f"(over {CAT_LIMIT}).")
    return None


def main():
    try:
        data = json.load(os.fdopen(3))
        tool_input = data.get("tool_input", {})
        cwd = data.get("cwd") or os.getcwd()
        if data.get("tool_name") == "Read":
            why = check_read(tool_input, cwd)
        else:
            command = tool_input.get("command")
            if not isinstance(command, str):
                return 0
            why = check(command, cwd)
    except Exception:
        return 0  # fail open
    if why:
        print(f"Blocked by guard-reads: {why} {HOW}", file=sys.stderr)
        return 2
    return 0


sys.exit(main())
PY
