import re, sys
from pathlib import Path
TICK = chr(96)
ESC = re.compile("\\\\[|]")          # 反斜杠加竖线
def gfm_cells(line):
    text = ESC.sub("\x00", line.strip())
    if text.startswith("|"): text = text[1:]
    if text.endswith("|"): text = text[:-1]
    return [c.strip() for c in text.split("|")]
def tables(lines):
    rows, start, fenced = [], 0, False
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith(TICK * 3):
            fenced = not fenced; continue
        if not fenced and line.startswith("|"):
            if not rows: start = n
            rows.append((n, line)); continue
        if rows:
            yield start, rows; rows = []
    if rows: yield start, rows
root = Path(sys.argv[1])
docs = sorted((root / "docs" / "product").glob("*.md")) + [root / "work/p10-product-polish/PLAN.md", root / "docs-public/RELEASE-NOTES.md"]
tot = 0
for d in docs:
    bad = []
    for start, rows in tables(d.read_text(encoding="utf-8").splitlines()):
        w = len(gfm_cells(rows[0][1]))
        for n, line in rows[1:]:
            g = len(gfm_cells(line))
            if g != w: bad.append((n, g, w, [c[:12] for c in gfm_cells(line)]))
    tot += len(bad)
    print(d.name, len(bad))
    for b in bad: print("   ", b)
print("total", tot)
