"""Check that every '"<Section>" in `<file>`' reference in the skills names a heading
that exists in that file, and that every referenced references/*.md file exists.
Run: python3 tests/check-references.py"""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent / ".claude"
wf = root / "gh-workflow"
md = list(root.rglob("*.md"))

def headings(path):
    """Markdown headings, and bold paragraph labels such as **Handing over.**"""
    text = path.read_text()
    hs = {re.sub(r"^#+\s*", "", l).strip().strip("`")
          for l in text.splitlines() if l.startswith("#")}
    hs |= {m.rstrip(".:") for m in re.findall(r"^\*\*([^*\n]+)\*\*", text, re.M)}
    return hs

def resolve(name, src):
    for base in (wf, wf / "templates", src.parent, src.parent.parent, src.parent / "references"):
        p = base / name
        if p.is_file():
            return p
    return None

ref = re.compile(r'"([^"\n]{2,80})"(?:,)?\s+(?:in|of)\s+`([\w./<>-]+\.md)`')
fail = 0
for f in md:
    text = f.read_text()
    for sec, name in ref.findall(text.replace("\n", " ")):
        name = re.sub(r"^<[\w-]+>/", "", name)
        p = resolve(name, f)
        if p is None:
            print(f"{f.relative_to(root)}: missing file {name}"); fail += 1; continue
        sec = sec.strip("`")
        hs = headings(p)
        if not any(h == sec or h.startswith(sec) or sec in h for h in hs):
            print(f"{f.relative_to(root)}: no section \"{sec}\" in {name}"); fail += 1
    for name in re.findall(r"`references/([\w-]+\.md)`", text):
        if not any((d / "references" / name).is_file() or (d / name).is_file()
                   for d in (f.parent, *root.glob("skills/*"))):
            print(f"{f.relative_to(root)}: missing references/{name}"); fail += 1
print(f"references: {fail} broken"); sys.exit(1 if fail else 0)
